"""
NovaOps Secrets Manager
Handles secure storage and retrieval of sensitive data
"""

import os
import json
import logging
import base64
from pathlib import Path
from typing import Dict, Any, Optional, List, Union
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from datetime import datetime, timedelta
import asyncio
import aiofiles
from dotenv import load_dotenv

# Configure logging
logger = logging.getLogger('novaops.secrets')

class SecretsError(Exception):
    """Base exception for secrets manager errors"""
    pass

class SecretNotFoundError(SecretsError):
    """Raised when a secret is not found"""
    pass

class SecretEncryptionError(SecretsError):
    """Raised when encryption/decryption fails"""
    pass

class SecretsManager:
    """Secure secrets management system"""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Initialize encryption
        self._init_encryption()
        
        # Set up storage
        self.secrets_dir = Path('data/secrets')
        self.secrets_file = self.secrets_dir / 'secrets.enc'
        self.secrets_dir.mkdir(parents=True, exist_ok=True)
        
        # Cache for decrypted secrets
        self._secrets_cache: Dict[str, Any] = {}
        self._cache_lock = asyncio.Lock()
        
        # Rotation settings
        self.rotation_interval = timedelta(days=int(os.getenv('SECRET_ROTATION_DAYS', '30')))
        self.last_rotation = None
        
        # Load secrets
        asyncio.create_task(self._load_secrets())
    
    def _init_encryption(self):
        """Initialize encryption key"""
        # Get or generate master key
        master_key = os.getenv('NOVAOPS_MASTER_KEY')
        if not master_key:
            master_key = base64.urlsafe_b64encode(os.urandom(32)).decode()
            logger.warning("No master key found, generated new one. Please set NOVAOPS_MASTER_KEY.")
        
        # Generate encryption key from master key
        salt = b'novaops_secrets'  # Constant salt is fine for this use
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(master_key.encode()))
        
        # Create Fernet cipher
        self._cipher = Fernet(key)
    
    async def _load_secrets(self):
        """Load encrypted secrets from file"""
        try:
            if not self.secrets_file.exists():
                self._secrets_cache = {}
                return
            
            async with aiofiles.open(self.secrets_file, 'rb') as f:
                encrypted_data = await f.read()
            
            # Decrypt data
            decrypted_data = self._cipher.decrypt(encrypted_data)
            secrets_data = json.loads(decrypted_data)
            
            async with self._cache_lock:
                self._secrets_cache = secrets_data.get('secrets', {})
                self.last_rotation = datetime.fromisoformat(
                    secrets_data.get('last_rotation', datetime.min.isoformat())
                )
            
            logger.info(f"Loaded {len(self._secrets_cache)} secrets")
            
            # Check if rotation is needed
            await self._check_rotation()
            
        except Exception as e:
            logger.error(f"Failed to load secrets: {e}")
            self._secrets_cache = {}
    
    async def _save_secrets(self):
        """Save encrypted secrets to file"""
        try:
            async with self._cache_lock:
                secrets_data = {
                    'secrets': self._secrets_cache,
                    'last_rotation': self.last_rotation.isoformat() if self.last_rotation else None
                }
            
            # Encrypt data
            encrypted_data = self._cipher.encrypt(json.dumps(secrets_data).encode())
            
            # Save with atomic write
            temp_file = self.secrets_file.with_suffix('.tmp')
            async with aiofiles.open(temp_file, 'wb') as f:
                await f.write(encrypted_data)
            
            # Atomic rename
            temp_file.replace(self.secrets_file)
            
        except Exception as e:
            logger.error(f"Failed to save secrets: {e}")
            raise SecretEncryptionError(f"Failed to save secrets: {e}")
    
    async def _check_rotation(self):
        """Check if secrets need rotation"""
        if not self.last_rotation:
            await self.rotate_secrets()
            return
        
        time_since_rotation = datetime.now() - self.last_rotation
        if time_since_rotation >= self.rotation_interval:
            await self.rotate_secrets()
    
    async def rotate_secrets(self):
        """Rotate encryption key and re-encrypt secrets"""
        try:
            # Generate new encryption key
            new_key = base64.urlsafe_b64encode(os.urandom(32))
            new_cipher = Fernet(new_key)
            
            async with self._cache_lock:
                # Re-encrypt all secrets with new key
                for key, value in self._secrets_cache.items():
                    if isinstance(value, str) and value.startswith('enc:'):
                        # Decrypt with old key and re-encrypt with new key
                        decrypted = self._cipher.decrypt(value[4:].encode()).decode()
                        self._secrets_cache[key] = f"enc:{new_cipher.encrypt(decrypted.encode()).decode()}"
                
                # Update cipher and rotation time
                self._cipher = new_cipher
                self.last_rotation = datetime.now()
            
            # Save rotated secrets
            await self._save_secrets()
            
            logger.info("Secrets rotated successfully")
            
        except Exception as e:
            logger.error(f"Failed to rotate secrets: {e}")
            raise SecretEncryptionError(f"Failed to rotate secrets: {e}")
    
    async def get_secret(self, key: str) -> str:
        """Get a secret value"""
        try:
            async with self._cache_lock:
                value = self._secrets_cache.get(key)
                if not value:
                    raise SecretNotFoundError(f"Secret not found: {key}")
                
                # Decrypt if encrypted
                if isinstance(value, str) and value.startswith('enc:'):
                    decrypted = self._cipher.decrypt(value[4:].encode()).decode()
                    return decrypted
                
                return value
                
        except Exception as e:
            logger.error(f"Failed to get secret {key}: {e}")
            raise SecretsError(f"Failed to get secret {key}: {e}")
    
    async def set_secret(self, key: str, value: str, encrypt: bool = True):
        """Set a secret value"""
        try:
            async with self._cache_lock:
                if encrypt:
                    # Encrypt value
                    encrypted = self._cipher.encrypt(value.encode()).decode()
                    self._secrets_cache[key] = f"enc:{encrypted}"
                else:
                    self._secrets_cache[key] = value
            
            # Save updated secrets
            await self._save_secrets()
            
        except Exception as e:
            logger.error(f"Failed to set secret {key}: {e}")
            raise SecretsError(f"Failed to set secret {key}: {e}")
    
    async def delete_secret(self, key: str):
        """Delete a secret"""
        try:
            async with self._cache_lock:
                if key not in self._secrets_cache:
                    raise SecretNotFoundError(f"Secret not found: {key}")
                
                del self._secrets_cache[key]
            
            # Save updated secrets
            await self._save_secrets()
            
        except Exception as e:
            logger.error(f"Failed to delete secret {key}: {e}")
            raise SecretsError(f"Failed to delete secret {key}: {e}")
    
    async def list_secrets(self) -> List[str]:
        """List all secret keys"""
        async with self._cache_lock:
            return list(self._secrets_cache.keys())
    
    def get_last_rotation(self) -> Optional[datetime]:
        """Get timestamp of last secret rotation"""
        return self.last_rotation

# Global secrets manager instance
_secrets_manager = None

async def get_secrets_manager() -> SecretsManager:
    """Get or create secrets manager instance"""
    global _secrets_manager
    if _secrets_manager is None:
        _secrets_manager = SecretsManager()
        await _secrets_manager._load_secrets()
    return _secrets_manager 