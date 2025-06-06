"""
NovaOps Enhanced Security System
Provides advanced security features including token rotation and audit trails
"""

import os
import json
import logging
import time
import uuid
import hashlib
import secrets
import base64
from typing import Dict, List, Optional, Any, Union, Tuple, Set
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum
import asyncio
import ipaddress
import re

# Add project root to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.security_enhanced')

class SecurityEventType(Enum):
    """Types of security events to track"""
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILURE = "login_failure"
    TOKEN_GENERATED = "token_generated"
    TOKEN_REVOKED = "token_revoked"
    TOKEN_ROTATION = "token_rotation"
    API_ACCESS = "api_access"
    ADMIN_ACTION = "admin_action"
    CONFIG_CHANGE = "config_change"
    FILE_ACCESS = "file_access"
    PERMISSION_CHANGE = "permission_change"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"

class SecurityRisk(Enum):
    """Security risk levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class SecurityLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ScanType(Enum):
    ACTIVE = "active"
    PASSIVE = "passive"
    SCHEDULED = "scheduled"

@dataclass
class SecurityScan:
    """Security scan result"""
    timestamp: datetime
    scan_type: ScanType
    level: SecurityLevel
    findings: List[Dict[str, Any]]
    source: str
    context: Optional[Dict[str, Any]] = None

class SecurityEvent:
    """Record of a security-related event"""
    
    def __init__(self,
                event_type: SecurityEventType,
                user_id: Optional[str] = None,
                description: str = "",
                metadata: Optional[Dict[str, Any]] = None,
                risk_level: SecurityRisk = SecurityRisk.INFO,
                source_ip: Optional[str] = None):
        
        self.id = str(uuid.uuid4())
        self.timestamp = datetime.now().isoformat()
        self.event_type = event_type
        self.user_id = user_id
        self.description = description
        self.metadata = metadata or {}
        self.risk_level = risk_level
        self.source_ip = source_ip
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "event_type": self.event_type.value,
            "user_id": self.user_id,
            "description": self.description,
            "metadata": self.metadata,
            "risk_level": self.risk_level.value,
            "source_ip": self.source_ip
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SecurityEvent':
        """Create from dictionary"""
        event = cls(
            event_type=SecurityEventType(data["event_type"]),
            user_id=data.get("user_id"),
            description=data.get("description", ""),
            metadata=data.get("metadata", {}),
            risk_level=SecurityRisk(data.get("risk_level", SecurityRisk.INFO.value)),
            source_ip=data.get("source_ip")
        )
        event.id = data.get("id", event.id)
        event.timestamp = data.get("timestamp", event.timestamp)
        return event

class Token:
    """API token with expiration and rotation capabilities"""
    
    def __init__(self, 
                user_id: str, 
                scope: List[str],
                name: str = "",
                expiration_days: int = 30,
                token_value: Optional[str] = None):
        
        self.id = str(uuid.uuid4())
        self.user_id = user_id
        self.name = name or f"Token for {user_id}"
        self.scope = scope
        self.created_at = datetime.now().isoformat()
        self.expires_at = (datetime.now() + timedelta(days=expiration_days)).isoformat()
        self.last_used_at = None
        self.last_rotated_at = None
        self.revoked = False
        self.revoked_reason = None
        
        # Generate token value if not provided
        if token_value:
            self.token_hash = self._hash_token(token_value)
            self.prefix = token_value[:8]
        else:
            token_value, token_hash, prefix = self._generate_token()
            self.token_hash = token_hash
            self.prefix = prefix
            self._raw_token = token_value  # Only available on creation
    
    def _generate_token(self) -> Tuple[str, str, str]:
        """Generate a new secure token with format nova_xxxxxxxxxxxxxxxxxxxxxxxxxxxx"""
        raw = f"nova_{secrets.token_urlsafe(32)}"
        hashed = self._hash_token(raw)
        prefix = raw[:8]
        return raw, hashed, prefix
    
    def _hash_token(self, token: str) -> str:
        """Hash a token for secure storage"""
        return hashlib.sha256(token.encode()).hexdigest()
    
    def get_raw_token(self) -> Optional[str]:
        """Get the raw token value (only available immediately after creation)"""
        return getattr(self, '_raw_token', None)
    
    def verify_token(self, token_value: str) -> bool:
        """Verify if a token value matches this token"""
        return self._hash_token(token_value) == self.token_hash
    
    def is_valid(self) -> bool:
        """Check if token is still valid (not expired or revoked)"""
        if self.revoked:
            return False
        
        expires_at = datetime.fromisoformat(self.expires_at)
        return expires_at > datetime.now()
    
    def revoke(self, reason: str = "Manually revoked") -> None:
        """Revoke this token"""
        self.revoked = True
        self.revoked_reason = reason
    
    def rotate(self, expiration_days: Optional[int] = None) -> Optional[str]:
        """Rotate this token with a new value"""
        if self.revoked:
            return None
        
        # Generate new token value
        raw_token, token_hash, prefix = self._generate_token()
        
        # Update token properties
        self.token_hash = token_hash
        self.prefix = prefix
        self.last_rotated_at = datetime.now().isoformat()
        
        # Update expiration if specified
        if expiration_days:
            self.expires_at = (datetime.now() + timedelta(days=expiration_days)).isoformat()
        
        # Return new raw token
        return raw_token
    
    def record_usage(self) -> None:
        """Record this token was used"""
        self.last_used_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "scope": self.scope,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
            "last_used_at": self.last_used_at,
            "last_rotated_at": self.last_rotated_at,
            "token_hash": self.token_hash,
            "prefix": self.prefix,
            "revoked": self.revoked,
            "revoked_reason": self.revoked_reason
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Token':
        """Create from dictionary"""
        token = cls(
            user_id=data["user_id"],
            scope=data["scope"],
            name=data.get("name", ""),
            expiration_days=0  # Don't adjust expiration for loaded tokens
        )
        token.id = data.get("id", token.id)
        token.created_at = data.get("created_at", token.created_at)
        token.expires_at = data.get("expires_at", token.expires_at)
        token.last_used_at = data.get("last_used_at")
        token.last_rotated_at = data.get("last_rotated_at")
        token.token_hash = data.get("token_hash", "")
        token.prefix = data.get("prefix", "")
        token.revoked = data.get("revoked", False)
        token.revoked_reason = data.get("revoked_reason")
        return token

class EnhancedSecurity:
    """Enhanced security system with token rotation and audit trails"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize security system"""
        self.config = config or self._default_config()
        
        # Storage for security data
        self.storage_path = Path("data/security")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Tokens and events storage
        self.tokens: Dict[str, Token] = {}  # token_id -> Token
        self.token_by_user: Dict[str, List[str]] = {}  # user_id -> [token_ids]
        self.security_events: List[SecurityEvent] = []
        
        # Scan state
        self._passive_scan_task = None
        self._scan_interval = 300  # 5 minutes
        self._last_scan = datetime.now()
        self._scan_lock = asyncio.Lock()
        self._recent_findings: Set[str] = set()
        
        # Scan history
        self.scan_history: List[SecurityScan] = []
        self.max_history = 1000
        
        # Load tokens and events
        self._load_tokens()
        self._load_events()
        
        # If auto-rotation is enabled, schedule the rotation check
        if self.config["auto_rotation"]["enabled"]:
            if asyncio.get_event_loop().is_running():
                # Schedule rotation check
                self._schedule_rotation_check()
        
        # Initialize
        self._load_scan_history()
        
        logger.info("Enhanced security system initialized")
    
    def _default_config(self) -> Dict[str, Any]:
        """Default security configuration"""
        return {
            "token_expiration_days": 30,
            "max_tokens_per_user": 5,
            "auto_rotation": {
                "enabled": True,
                "check_interval_minutes": int(os.environ.get("SECURITY_CHECK_INTERVAL_MINUTES", "1440")),  # Default 24h
                "rotation_age_days": 7,
                "high_risk_rotation_hours": 48
            },
            "login_attempts": {
                "max_failures": 5,
                "lockout_minutes": 15
            },
            "audit_trail": {
                "enabled": True,
                "retention_days": 90,
                "backup_enabled": True
            },
            "ip_restrictions": {
                "enabled": False,
                "whitelist": [],
                "blacklist": []
            }
        }
    
    def _load_tokens(self) -> None:
        """Load tokens from storage"""
        token_file = self.storage_path / "tokens.json"
        if token_file.exists():
            try:
                data = json.loads(token_file.read_text())
                
                # Load tokens
                for token_data in data.get("tokens", []):
                    try:
                        token = Token.from_dict(token_data)
                        self.tokens[token.id] = token
                        
                        # Index by user
                        if token.user_id not in self.token_by_user:
                            self.token_by_user[token.user_id] = []
                        self.token_by_user[token.user_id].append(token.id)
                    except Exception as e:
                        logger.error(f"Error loading token: {e}")
                
                logger.info(f"Loaded {len(self.tokens)} tokens")
            except Exception as e:
                logger.error(f"Failed to load tokens: {e}")
    
    def _save_tokens(self) -> None:
        """Save tokens to storage"""
        token_file = self.storage_path / "tokens.json"
        try:
            data = {
                "tokens": [token.to_dict() for token in self.tokens.values()],
                "updated_at": datetime.now().isoformat()
            }
            token_file.write_text(json.dumps(data, indent=2))
            logger.debug(f"Saved {len(self.tokens)} tokens")
        except Exception as e:
            logger.error(f"Failed to save tokens: {e}")
    
    def _load_events(self) -> None:
        """Load security events from storage"""
        events_file = self.storage_path / "security_events.json"
        if events_file.exists():
            try:
                data = json.loads(events_file.read_text())
                
                # Load events
                for event_data in data.get("events", []):
                    try:
                        event = SecurityEvent.from_dict(event_data)
                        self.security_events.append(event)
                    except Exception as e:
                        logger.error(f"Error loading security event: {e}")
                
                logger.info(f"Loaded {len(self.security_events)} security events")
                
                # Prune old events based on retention policy
                self._prune_old_events()
            except Exception as e:
                logger.error(f"Failed to load security events: {e}")
    
    def _save_events(self) -> None:
        """Save security events to storage"""
        events_file = self.storage_path / "security_events.json"
        try:
            data = {
                "events": [event.to_dict() for event in self.security_events],
                "updated_at": datetime.now().isoformat()
            }
            events_file.write_text(json.dumps(data, indent=2))
            logger.debug(f"Saved {len(self.security_events)} security events")
            
            # Backup if enabled
            if self.config["audit_trail"]["backup_enabled"]:
                # Create backup once per day
                today = datetime.now().strftime("%Y%m%d")
                backup_file = self.storage_path / f"security_events_backup_{today}.json"
                if not backup_file.exists():
                    backup_file.write_text(json.dumps(data, indent=2))
                    logger.info(f"Created security events backup: {backup_file}")
        except Exception as e:
            logger.error(f"Failed to save security events: {e}")
    
    def _prune_old_events(self) -> None:
        """Prune events older than retention period"""
        if not self.config["audit_trail"]["enabled"]:
            return
        
        retention_days = self.config["audit_trail"]["retention_days"]
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        # Filter events newer than cutoff
        old_count = len(self.security_events)
        self.security_events = [
            event for event in self.security_events
            if datetime.fromisoformat(event.timestamp) > cutoff_date
        ]
        
        if old_count > len(self.security_events):
            logger.info(f"Pruned {old_count - len(self.security_events)} old security events")
    
    def _schedule_rotation_check(self) -> None:
        """Schedule periodic token rotation checks"""
        try:
            asyncio.create_task(self._rotation_check_loop())
        except Exception as e:
            logger.error(f"Failed to schedule rotation check: {e}")
    
    async def _rotation_check_loop(self) -> None:
        """Loop to check for tokens needing rotation"""
        interval_minutes = self.config["auto_rotation"]["check_interval_minutes"]
        interval_seconds = interval_minutes * 60
        
        while True:
            try:
                # Check for tokens that need rotation
                self.check_tokens_for_rotation()
                
                # Wait for next check
                await asyncio.sleep(interval_seconds)
            except Exception as e:
                logger.error(f"Error in rotation check loop: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes and retry
    
    def log_security_event(self, 
                        event_type: Union[SecurityEventType, str], 
                        user_id: Optional[str] = None,
                        description: str = "",
                        metadata: Optional[Dict[str, Any]] = None,
                        risk_level: Union[SecurityRisk, str] = SecurityRisk.INFO,
                        source_ip: Optional[str] = None) -> str:
        """Log a security event"""
        if not self.config["audit_trail"]["enabled"]:
            return ""
        
        # Convert string types to enum if needed
        if isinstance(event_type, str):
            event_type = SecurityEventType(event_type)
        
        if isinstance(risk_level, str):
            risk_level = SecurityRisk(risk_level)
        
        # Create event
        event = SecurityEvent(
            event_type=event_type,
            user_id=user_id,
            description=description,
            metadata=metadata or {},
            risk_level=risk_level,
            source_ip=source_ip
        )
        
        # Store event
        self.security_events.append(event)
        
        # Save events
        self._save_events()
        
        # Log high risk events
        if risk_level in [SecurityRisk.HIGH, SecurityRisk.CRITICAL]:
            logger.warning(f"HIGH RISK SECURITY EVENT: {description} (User: {user_id}, Type: {event_type.value})")
        
        return event.id
    
    def create_token(self, 
                   user_id: str, 
                   scope: List[str],
                   name: str = "",
                   expiration_days: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Create a new API token for a user"""
        # Check token limit per user
        user_tokens = self.get_tokens_for_user(user_id)
        active_tokens = [t for t in user_tokens if t.is_valid()]
        
        if len(active_tokens) >= self.config["max_tokens_per_user"]:
            logger.warning(f"User {user_id} has reached token limit")
            return None
        
        # Use configured expiration if not specified
        if expiration_days is None:
            expiration_days = self.config["token_expiration_days"]
        
        # Create new token
        token = Token(
            user_id=user_id,
            scope=scope,
            name=name,
            expiration_days=expiration_days
        )
        
        # Store raw token to return
        raw_token = token.get_raw_token()
        
        # Store token
        self.tokens[token.id] = token
        
        if user_id not in self.token_by_user:
            self.token_by_user[user_id] = []
        self.token_by_user[user_id].append(token.id)
        
        # Save tokens
        self._save_tokens()
        
        # Log event
        self.log_security_event(
            event_type=SecurityEventType.TOKEN_GENERATED,
            user_id=user_id,
            description=f"Generated new token: {name or 'Unnamed token'}",
            metadata={"token_id": token.id, "scope": scope}
        )
        
        # Return token info (including raw token)
        return {
            "token_id": token.id,
            "token_value": raw_token,
            "prefix": token.prefix,
            "name": token.name,
            "scope": token.scope,
            "expires_at": token.expires_at,
            "user_id": token.user_id
        }
    
    def verify_token(self, token_value: str) -> Optional[Dict[str, Any]]:
        """Verify a token and return token info if valid"""
        if not token_value or not token_value.startswith("nova_"):
            return None
        
        # Find token by prefix
        prefix = token_value[:8]
        matching_tokens = [t for t in self.tokens.values() if t.prefix == prefix]
        
        for token in matching_tokens:
            if token.verify_token(token_value):
                # Check if token is valid
                if not token.is_valid():
                    # Log invalid token usage attempt
                    self.log_security_event(
                        event_type=SecurityEventType.API_ACCESS,
                        user_id=token.user_id,
                        description="Attempted to use invalid or expired token",
                        metadata={"token_id": token.id},
                        risk_level=SecurityRisk.MEDIUM
                    )
                    return None
                
                # Update last used
                token.record_usage()
                self._save_tokens()
                
                # Log successful use
                self.log_security_event(
                    event_type=SecurityEventType.API_ACCESS,
                    user_id=token.user_id,
                    description="API access with valid token",
                    metadata={"token_id": token.id}
                )
                
                # Return token info
                return {
                    "token_id": token.id,
                    "user_id": token.user_id,
                    "scope": token.scope,
                    "name": token.name
                }
        
        # No matching token
        return None
    
    def revoke_token(self, token_id: str, reason: str = "Manually revoked") -> bool:
        """Revoke a token"""
        if token_id not in self.tokens:
            return False
        
        token = self.tokens[token_id]
        token.revoke(reason)
        self._save_tokens()
        
        # Log event
        self.log_security_event(
            event_type=SecurityEventType.TOKEN_REVOKED,
            user_id=token.user_id,
            description=f"Token revoked: {reason}",
            metadata={"token_id": token_id, "token_name": token.name}
        )
        
        return True
    
    def rotate_token(self, token_id: str, expiration_days: Optional[int] = None) -> Optional[str]:
        """Rotate a token and return the new value"""
        if token_id not in self.tokens:
            return None
        
        token = self.tokens[token_id]
        if not token.is_valid():
            return None
        
        # Rotate token
        new_token_value = token.rotate(expiration_days)
        if not new_token_value:
            return None
        
        self._save_tokens()
        
        # Log event
        self.log_security_event(
            event_type=SecurityEventType.TOKEN_ROTATION,
            user_id=token.user_id,
            description=f"Rotated token: {token.name}",
            metadata={"token_id": token_id}
        )
        
        return new_token_value
    
    def get_tokens_for_user(self, user_id: str) -> List[Token]:
        """Get all tokens for a user"""
        token_ids = self.token_by_user.get(user_id, [])
        return [self.tokens[tid] for tid in token_ids if tid in self.tokens]
    
    def check_tokens_for_rotation(self) -> List[str]:
        """Check for tokens that should be rotated based on policy"""
        if not self.config["auto_rotation"]["enabled"]:
            return []
        
        # Get rotation settings
        rotation_age_days = self.config["auto_rotation"]["rotation_age_days"]
        high_risk_hours = self.config["auto_rotation"]["high_risk_rotation_hours"]
        
        # Cutoff dates
        regular_cutoff = datetime.now() - timedelta(days=rotation_age_days)
        high_risk_cutoff = datetime.now() - timedelta(hours=high_risk_hours)
        
        # Find tokens needing rotation
        tokens_to_rotate = []
        
        for token in self.tokens.values():
            if not token.is_valid():
                continue
                
            # Check last rotation date
            last_rotated = (datetime.fromisoformat(token.last_rotated_at) 
                           if token.last_rotated_at 
                           else datetime.fromisoformat(token.created_at))
            
            # Check if token is used for high-risk operations
            high_risk = "admin" in token.scope
            
            # Apply appropriate cutoff
            cutoff = high_risk_cutoff if high_risk else regular_cutoff
            
            if last_rotated < cutoff:
                tokens_to_rotate.append(token.id)
        
        return tokens_to_rotate
    
    def is_ip_allowed(self, ip_address: str) -> bool:
        """Check if an IP address is allowed based on whitelist/blacklist"""
        if not self.config["ip_restrictions"]["enabled"]:
            return True
        
        try:
            # Parse IP address
            addr = ipaddress.ip_address(ip_address)
            
            # Check blacklist
            for block in self.config["ip_restrictions"]["blacklist"]:
                if self._ip_in_block(addr, block):
                    return False
            
            # If whitelist exists, IP must be in whitelist
            if self.config["ip_restrictions"]["whitelist"]:
                for block in self.config["ip_restrictions"]["whitelist"]:
                    if self._ip_in_block(addr, block):
                        return True
                return False
            
            # No whitelist, and not in blacklist
            return True
            
        except Exception as e:
            logger.error(f"Error checking IP restrictions: {e}")
            # Default to allowed on error
            return True
    
    def _ip_in_block(self, ip: Any, block: str) -> bool:
        """Check if IP address is in a CIDR block or matches exactly"""
        try:
            if "/" in block:
                network = ipaddress.ip_network(block)
                return ip in network
            else:
                return str(ip) == block
        except Exception:
            return False
    
    def check_login_attempt(self, 
                           user_id: str, 
                           success: bool, 
                           ip_address: Optional[str] = None) -> bool:
        """Record login attempt and check if account is locked"""
        # Track failed attempts
        now = datetime.now()
        cutoff = now - timedelta(minutes=self.config["login_attempts"]["lockout_minutes"])
        
        # Get recent failed attempts
        failed_attempts = [
            e for e in self.security_events
            if (e.event_type == SecurityEventType.LOGIN_FAILURE and 
                e.user_id == user_id and
                datetime.fromisoformat(e.timestamp) > cutoff)
        ]
        
        # Log the current attempt
        if success:
            self.log_security_event(
                event_type=SecurityEventType.LOGIN_SUCCESS,
                user_id=user_id,
                description="Successful login",
                source_ip=ip_address
            )
        else:
            self.log_security_event(
                event_type=SecurityEventType.LOGIN_FAILURE,
                user_id=user_id,
                description="Failed login attempt",
                risk_level=SecurityRisk.MEDIUM,
                source_ip=ip_address
            )
        
        # Check if account should be locked
        max_failures = self.config["login_attempts"]["max_failures"]
        
        if not success and len(failed_attempts) + 1 >= max_failures:
            # Account should be locked
            self.log_security_event(
                event_type=SecurityEventType.SUSPICIOUS_ACTIVITY,
                user_id=user_id,
                description=f"Account locked after {max_failures} failed login attempts",
                risk_level=SecurityRisk.HIGH,
                source_ip=ip_address
            )
            return False
        
        return True
    
    def get_security_events(self, 
                          user_id: Optional[str] = None,
                          event_types: Optional[List[SecurityEventType]] = None,
                          risk_level: Optional[SecurityRisk] = None,
                          start_date: Optional[datetime] = None,
                          end_date: Optional[datetime] = None,
                          limit: int = 100) -> List[Dict[str, Any]]:
        """Get security events with optional filtering"""
        # Apply filters
        filtered_events = self.security_events
        
        if user_id:
            filtered_events = [e for e in filtered_events if e.user_id == user_id]
        
        if event_types:
            filtered_events = [e for e in filtered_events if e.event_type in event_types]
        
        if risk_level:
            # Convert risk level to numeric for comparison
            risk_values = {
                SecurityRisk.CRITICAL: 4,
                SecurityRisk.HIGH: 3,
                SecurityRisk.MEDIUM: 2,
                SecurityRisk.LOW: 1,
                SecurityRisk.INFO: 0
            }
            min_risk = risk_values[risk_level]
            
            filtered_events = [
                e for e in filtered_events 
                if risk_values[e.risk_level] >= min_risk
            ]
        
        if start_date:
            filtered_events = [
                e for e in filtered_events 
                if datetime.fromisoformat(e.timestamp) >= start_date
            ]
        
        if end_date:
            filtered_events = [
                e for e in filtered_events 
                if datetime.fromisoformat(e.timestamp) <= end_date
            ]
        
        # Sort by timestamp (newest first)
        filtered_events.sort(key=lambda x: x.timestamp, reverse=True)
        
        # Apply limit
        filtered_events = filtered_events[:limit]
        
        # Convert to dictionaries
        return [e.to_dict() for e in filtered_events]
    
    def get_security_stats(self) -> Dict[str, Any]:
        """Get security statistics"""
        now = datetime.now()
        stats = {
            "events": {
                "total": len(self.security_events),
                "last_24h": len([e for e in self.security_events 
                               if datetime.fromisoformat(e.timestamp) > (now - timedelta(hours=24))]),
                "by_type": {},
                "by_risk": {},
            },
            "tokens": {
                "total": len(self.tokens),
                "active": len([t for t in self.tokens.values() if t.is_valid()]),
                "expired": len([t for t in self.tokens.values() if not t.is_valid() and not t.revoked]),
                "revoked": len([t for t in self.tokens.values() if t.revoked]),
                "needs_rotation": len(self.check_tokens_for_rotation())
            },
            "suspicious_activity": {
                "last_24h": len([
                    e for e in self.security_events 
                    if (e.event_type == SecurityEventType.SUSPICIOUS_ACTIVITY and
                        datetime.fromisoformat(e.timestamp) > (now - timedelta(hours=24)))
                ])
            },
            "login_failures": {
                "last_24h": len([
                    e for e in self.security_events 
                    if (e.event_type == SecurityEventType.LOGIN_FAILURE and
                        datetime.fromisoformat(e.timestamp) > (now - timedelta(hours=24)))
                ])
            },
            "generated_at": now.isoformat()
        }
        
        # Count by event type
        for event_type in SecurityEventType:
            count = len([e for e in self.security_events if e.event_type == event_type])
            stats["events"]["by_type"][event_type.value] = count
        
        # Count by risk level
        for risk in SecurityRisk:
            count = len([e for e in self.security_events if e.risk_level == risk])
            stats["events"]["by_risk"][risk.value] = count
            
        return stats

    def _load_scan_history(self):
        """Load scan history from storage"""
        history_file = self.storage_path / "scan_history.json"
        if history_file.exists():
            try:
                data = json.loads(history_file.read_text())
                self.scan_history = [
                    SecurityScan(
                        timestamp=datetime.fromisoformat(scan['timestamp']),
                        scan_type=ScanType(scan['scan_type']),
                        level=SecurityLevel(scan['level']),
                        findings=scan['findings'],
                        source=scan['source'],
                        context=scan.get('context')
                    )
                    for scan in data
                ]
            except Exception as e:
                logger.error(f"Failed to load scan history: {e}")
    
    async def _save_scan_history(self):
        """Save scan history to storage"""
        history_file = self.storage_path / "scan_history.json"
        try:
            data = [
                {
                    'timestamp': scan.timestamp.isoformat(),
                    'scan_type': scan.scan_type.value,
                    'level': scan.level.value,
                    'findings': scan.findings,
                    'source': scan.source,
                    'context': scan.context
                }
                for scan in self.scan_history[-self.max_history:]
            ]
            async with aiofiles.open(history_file, 'w') as f:
                await f.write(json.dumps(data, indent=2))
        except Exception as e:
            logger.error(f"Failed to save scan history: {e}")

# For backwards compatibility
_security_instance = None

def get_enhanced_security(config: Optional[Dict[str, Any]] = None) -> EnhancedSecurity:
    """Get the singleton EnhancedSecurity instance"""
    global _security_instance
    if _security_instance is None:
        _security_instance = EnhancedSecurity(config)
    return _security_instance
