"""
NovaOps Security Guardian - Advanced Protection System
Comprehensive security layer for all NovaOps operations
"""

import os
import json
import logging
import hashlib
import secrets
import hmac
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Set, Union
from dataclasses import dataclass, asdict, field
from enum import Enum
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import re
from collections import defaultdict, deque
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.security_guardian')

class ThreatLevel(Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AccessLevel(Enum):
    PUBLIC = "public"          # No auth required
    AUTHENTICATED = "authenticated"  # Basic auth
    TRUSTED = "trusted"        # Verified team member
    EXECUTIVE = "executive"    # Executive access
    ADMIN = "admin"           # Full admin rights
    SACRED = "sacred"         # Highest level - founders only

class SecurityEventType(Enum):
    LOGIN_ATTEMPT = "login_attempt"
    ACCESS_GRANTED = "access_granted"
    ACCESS_DENIED = "access_denied"
    THREAT_DETECTED = "threat_detected"
    ANOMALY_DETECTED = "anomaly_detected"
    DATA_ENCRYPTED = "data_encrypted"
    DATA_DECRYPTED = "data_decrypted"
    CONFIG_CHANGED = "config_changed"
    AUDIT_EVENT = "audit_event"

@dataclass
class SecurityEvent:
    """Security event record"""
    id: str
    timestamp: datetime
    event_type: SecurityEventType
    user_id: Optional[str]
    ip_address: Optional[str]
    module: str
    action: str
    success: bool
    threat_level: ThreatLevel
    details: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'event_type': self.event_type.value,
            'user_id': self.user_id,
            'ip_address': self.ip_address,
            'module': self.module,
            'action': self.action,
            'success': self.success,
            'threat_level': self.threat_level.value,
            'details': self.details
        }

@dataclass
class AccessToken:
    """Secure access token"""
    token: str
    user_id: str
    access_level: AccessLevel
    created_at: datetime
    expires_at: datetime
    scopes: List[str] = field(default_factory=list)
    active: bool = True
    
    def is_valid(self) -> bool:
        """Check if token is still valid"""
        return self.active and datetime.now() < self.expires_at

@dataclass
class SecurityPolicy:
    """Security policy configuration"""
    name: str
    min_password_length: int = 12
    require_mfa: bool = True
    session_timeout_minutes: int = 60
    max_login_attempts: int = 5
    lockout_duration_minutes: int = 30
    allowed_ip_ranges: List[str] = field(default_factory=list)
    require_encryption: bool = True
    audit_all_actions: bool = True

class SecurityGuardian:
    """Main security guardian system"""
    
    def __init__(self):
        # Security configuration
        self.policies: Dict[str, SecurityPolicy] = {}
        self.active_tokens: Dict[str, AccessToken] = {}
        self.user_permissions: Dict[str, Dict[str, Any]] = {}
        
        # Threat detection
        self.threat_indicators: Dict[str, int] = defaultdict(int)
        self.blocked_ips: Set[str] = set()
        self.login_attempts: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        
        # Encryption
        self.master_key = self._get_or_create_master_key()
        self.fernet = Fernet(self.master_key)
        
        # Audit log
        self.security_events: deque = deque(maxlen=10000)
        
        # Storage
        self.data_dir = Path("data/security")
        self.keys_file = self.data_dir / "keys.enc"
        self.policies_file = self.data_dir / "policies.json"
        self.permissions_file = self.data_dir / "permissions.enc"
        self.events_file = self.data_dir / "security_events.json"
        
        # Sacred protection
        self.sacred_keys = {}
        self.protection_circles = {}
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._setup_default_policies()
        self._initialize_sacred_protection()
        
        logger.info("SecurityGuardian initialized - Protection active")
    
    def _init_storage(self):
        """Initialize secure storage"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Set restrictive permissions on security directory
        try:
            os.chmod(self.data_dir, 0o700)  # Owner only
        except:
            pass  # Windows compatibility
    
    def _get_or_create_master_key(self) -> bytes:
        """Get or create master encryption key"""
        key_file = Path(".novaops_key")
        
        if key_file.exists():
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            # Generate new key
            key = Fernet.generate_key()
            
            # Save securely
            with open(key_file, 'wb') as f:
                f.write(key)
            
            # Set restrictive permissions
            try:
                os.chmod(key_file, 0o600)  # Owner read/write only
            except:
                pass
            
            logger.warning("Generated new master key - BACKUP IMMEDIATELY!")
            return key
    
    def _load_data(self):
        """Load security data"""
        # Load policies
        if self.policies_file.exists():
            try:
                with open(self.policies_file, 'r') as f:
                    policies_data = json.load(f)
                    for name, policy_data in policies_data.items():
                        self.policies[name] = SecurityPolicy(**policy_data)
            except Exception as e:
                logger.error(f"Failed to load policies: {e}")
        
        # Load encrypted permissions
        if self.permissions_file.exists():
            try:
                with open(self.permissions_file, 'rb') as f:
                    encrypted_data = f.read()
                    decrypted_data = self.fernet.decrypt(encrypted_data)
                    self.user_permissions = json.loads(decrypted_data)
            except Exception as e:
                logger.error(f"Failed to load permissions: {e}")
        
        # Load recent security events
        if self.events_file.exists():
            try:
                with open(self.events_file, 'r') as f:
                    events_data = json.load(f)
                    for event_data in events_data[-1000:]:  # Last 1000
                        event_data['timestamp'] = datetime.fromisoformat(event_data['timestamp'])
                        event_data['event_type'] = SecurityEventType(event_data['event_type'])
                        event_data['threat_level'] = ThreatLevel(event_data['threat_level'])
                        self.security_events.append(SecurityEvent(**event_data))
            except Exception as e:
                logger.error(f"Failed to load security events: {e}")
    
    def _save_data(self):
        """Save security data"""
        try:
            # Save policies
            policies_data = {
                name: asdict(policy) for name, policy in self.policies.items()
            }
            with open(self.policies_file, 'w') as f:
                json.dump(policies_data, f, indent=2)
            
            # Save encrypted permissions
            permissions_json = json.dumps(self.user_permissions)
            encrypted_permissions = self.fernet.encrypt(permissions_json.encode())
            with open(self.permissions_file, 'wb') as f:
                f.write(encrypted_permissions)
            
            # Save security events
            events_data = [event.to_dict() for event in list(self.security_events)[-1000:]]
            with open(self.events_file, 'w') as f:
                json.dump(events_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save security data: {e}")
    
    def _setup_default_policies(self):
        """Setup default security policies"""
        if not self.policies:
            # Default policy
            self.policies['default'] = SecurityPolicy(
                name='default',
                min_password_length=12,
                require_mfa=True,
                session_timeout_minutes=60
            )
            
            # Executive policy
            self.policies['executive'] = SecurityPolicy(
                name='executive',
                min_password_length=16,
                require_mfa=True,
                session_timeout_minutes=30,
                max_login_attempts=3,
                require_encryption=True
            )
            
            # Sacred policy (highest security)
            self.policies['sacred'] = SecurityPolicy(
                name='sacred',
                min_password_length=20,
                require_mfa=True,
                session_timeout_minutes=15,
                max_login_attempts=2,
                lockout_duration_minutes=60,
                require_encryption=True,
                audit_all_actions=True
            )
            
            self._save_data()
    
    def _initialize_sacred_protection(self):
        """Initialize sacred protection circles"""
        # Create protection for founders
        founders = ['dylan', 'bruce', 'landon']
        
        for founder in founders:
            self.protection_circles[f"{founder}_sacred"] = {
                'created': datetime.now(),
                'strength': 1.0,
                'elements': ['earth', 'water', 'fire', 'air', 'spirit'],
                'active': True
            }
            
            # Generate sacred key
            self.sacred_keys[founder] = self._generate_sacred_key(founder)
    
    def _generate_sacred_key(self, entity: str) -> str:
        """Generate a sacred protection key"""
        # Combine entity with sacred elements
        sacred_data = f"{entity}_mysticonnect_sacred_{datetime.now().isoformat()}"
        
        # Multi-layer hashing
        first_hash = hashlib.sha512(sacred_data.encode()).hexdigest()
        second_hash = hashlib.blake2b(first_hash.encode()).hexdigest()
        
        return second_hash[:64]  # 64 character key
    
    def authenticate(self, username: str, password: str, 
                     ip_address: Optional[str] = None,
                     require_mfa: bool = True) -> Optional[AccessToken]:
        """Authenticate user and generate token"""
        # Check login attempts
        if self._is_locked_out(username, ip_address):
            self._log_security_event(
                SecurityEventType.ACCESS_DENIED,
                username, ip_address, "authentication", "login",
                False, ThreatLevel.HIGH,
                {"reason": "account_locked"}
            )
            return None
        
        # Verify credentials (simplified - would integrate with real auth)
        if not self._verify_credentials(username, password):
            self._record_failed_login(username, ip_address)
            self._log_security_event(
                SecurityEventType.LOGIN_ATTEMPT,
                username, ip_address, "authentication", "login",
                False, ThreatLevel.MEDIUM,
                {"reason": "invalid_credentials"}
            )
            return None
        
        # Check MFA if required
        policy = self._get_user_policy(username)
        if policy.require_mfa and require_mfa:
            # Would implement MFA verification here
            pass
        
        # Generate token
        token = self._generate_token(username)
        
        self._log_security_event(
            SecurityEventType.ACCESS_GRANTED,
            username, ip_address, "authentication", "login",
            True, ThreatLevel.NONE
        )
        
        return token
    
    def _verify_credentials(self, username: str, password: str) -> bool:
        """Verify user credentials"""
        # Simplified verification - would use proper password hashing
        stored_hash = self.user_permissions.get(username, {}).get('password_hash')
        
        if not stored_hash:
            return False
        
        # Verify password hash
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            username.encode('utf-8'),  # Using username as salt (simplified)
            100000
        )
        
        return hmac.compare_digest(
            base64.b64encode(password_hash).decode(),
            stored_hash
        )
    
    def _generate_token(self, username: str) -> AccessToken:
        """Generate secure access token"""
        # Generate cryptographically secure token
        token_bytes = secrets.token_bytes(32)
        token_str = base64.urlsafe_b64encode(token_bytes).decode('utf-8')
        
        # Determine access level
        user_data = self.user_permissions.get(username, {})
        access_level = AccessLevel(user_data.get('access_level', 'authenticated'))
        
        # Create token object
        token = AccessToken(
            token=token_str,
            user_id=username,
            access_level=access_level,
            created_at=datetime.now(),
            expires_at=datetime.now() + timedelta(minutes=60),
            scopes=user_data.get('scopes', [])
        )
        
        # Store active token
        self.active_tokens[token_str] = token
        
        return token
    
    def validate_token(self, token_str: str) -> Optional[AccessToken]:
        """Validate access token"""
        token = self.active_tokens.get(token_str)
        
        if not token:
            return None
        
        if not token.is_valid():
            # Remove expired token
            del self.active_tokens[token_str]
            return None
        
        return token
    
    def check_permission(self, token: AccessToken, module: str, 
                        action: str) -> bool:
        """Check if token has permission for action"""
        # Admin and sacred have all permissions
        if token.access_level in [AccessLevel.ADMIN, AccessLevel.SACRED]:
            return True
        
        # Check specific permissions
        user_perms = self.user_permissions.get(token.user_id, {})
        module_perms = user_perms.get('permissions', {}).get(module, {})
        
        # Check if action is allowed
        if isinstance(module_perms, dict):
            return module_perms.get(action, False)
        elif isinstance(module_perms, list):
            return action in module_perms
        
        # Check scopes
        required_scope = f"{module}:{action}"
        return required_scope in token.scopes
    
    def encrypt_data(self, data: Union[str, bytes, dict], 
                    context: str = "general") -> bytes:
        """Encrypt sensitive data"""
        # Convert to bytes if needed
        if isinstance(data, str):
            data_bytes = data.encode('utf-8')
        elif isinstance(data, dict):
            data_bytes = json.dumps(data).encode('utf-8')
        else:
            data_bytes = data
        
        # Encrypt
        encrypted = self.fernet.encrypt(data_bytes)
        
        self._log_security_event(
            SecurityEventType.DATA_ENCRYPTED,
            None, None, "encryption", context,
            True, ThreatLevel.NONE,
            {"data_size": len(data_bytes)}
        )
        
        return encrypted
    
    def decrypt_data(self, encrypted_data: bytes, 
                    context: str = "general") -> Union[str, bytes]:
        """Decrypt sensitive data"""
        try:
            decrypted = self.fernet.decrypt(encrypted_data)
            
            self._log_security_event(
                SecurityEventType.DATA_DECRYPTED,
                None, None, "decryption", context,
                True, ThreatLevel.NONE
            )
            
            # Try to decode as string
            try:
                return decrypted.decode('utf-8')
            except:
                return decrypted
                
        except Exception as e:
            self._log_security_event(
                SecurityEventType.DATA_DECRYPTED,
                None, None, "decryption", context,
                False, ThreatLevel.HIGH,
                {"error": str(e)}
            )
            raise
    
    def detect_threats(self, module: str, action: str, 
                      data: Dict[str, Any],
                      user_id: Optional[str] = None,
                      ip_address: Optional[str] = None) -> ThreatLevel:
        """Detect potential security threats"""
        threat_score = 0
        
        # Check blocked IPs
        if ip_address and ip_address in self.blocked_ips:
            threat_score += 100
        
        # Check for SQL injection patterns
        sql_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION)\b)",
            r"(--|#|\/\*|\*\/)",
            r"(\bOR\b\s*\d+\s*=\s*\d+)",
            r"('|\"|;|\\)"
        ]
        
        data_str = json.dumps(data)
        for pattern in sql_patterns:
            if re.search(pattern, data_str, re.IGNORECASE):
                threat_score += 50
        
        # Check for XSS patterns
        xss_patterns = [
            r"<script[^>]*>",
            r"javascript:",
            r"on\w+\s*=",
            r"<iframe",
            r"<object"
        ]
        
        for pattern in xss_patterns:
            if re.search(pattern, data_str, re.IGNORECASE):
                threat_score += 40
        
        # Check rate limiting
        if user_id:
            recent_actions = self.threat_indicators.get(f"{user_id}:{module}:{action}", 0)
            if recent_actions > 100:  # More than 100 actions recently
                threat_score += 30
        
        # Check for path traversal
        if "../" in data_str or "..\\" in data_str:
            threat_score += 60
        
        # Determine threat level
        if threat_score >= 100:
            level = ThreatLevel.CRITICAL
        elif threat_score >= 70:
            level = ThreatLevel.HIGH
        elif threat_score >= 40:
            level = ThreatLevel.MEDIUM
        elif threat_score >= 20:
            level = ThreatLevel.LOW
        else:
            level = ThreatLevel.NONE
        
        # Log if threat detected
        if level != ThreatLevel.NONE:
            self._log_security_event(
                SecurityEventType.THREAT_DETECTED,
                user_id, ip_address, module, action,
                False, level,
                {"threat_score": threat_score, "data_preview": data_str[:100]}
            )
        
        return level
    
    def apply_sacred_protection(self, entity: str, protection_type: str = "full"):
        """Apply sacred protection to an entity"""
        if entity not in self.protection_circles:
            self.protection_circles[entity] = {
                'created': datetime.now(),
                'strength': 0.8,
                'elements': ['earth', 'water', 'fire', 'air'],
                'active': True
            }
        
        circle = self.protection_circles[entity]
        
        if protection_type == "full":
            circle['elements'] = ['earth', 'water', 'fire', 'air', 'spirit']
            circle['strength'] = 1.0
        elif protection_type == "enhanced":
            circle['strength'] = min(1.0, circle['strength'] + 0.2)
        
        # Generate new sacred key
        if entity not in self.sacred_keys:
            self.sacred_keys[entity] = self._generate_sacred_key(entity)
        
        logger.info(f"Sacred protection applied to {entity}: {protection_type}")
    
    def _is_locked_out(self, username: str, ip_address: Optional[str]) -> bool:
        """Check if user/IP is locked out"""
        # Check IP block list
        if ip_address and ip_address in self.blocked_ips:
            return True
        
        # Check login attempts
        attempts = list(self.login_attempts[username])
        if not attempts:
            return False
        
        policy = self._get_user_policy(username)
        
        # Count recent failed attempts
        cutoff = datetime.now() - timedelta(minutes=policy.lockout_duration_minutes)
        recent_failures = sum(1 for attempt in attempts 
                            if attempt['timestamp'] > cutoff and not attempt['success'])
        
        return recent_failures >= policy.max_login_attempts
    
    def _record_failed_login(self, username: str, ip_address: Optional[str]):
        """Record failed login attempt"""
        self.login_attempts[username].append({
            'timestamp': datetime.now(),
            'ip_address': ip_address,
            'success': False
        })
        
        # Increment threat indicator
        self.threat_indicators[f"failed_login:{username}"] += 1
        
        # Check if should block IP
        if ip_address:
            self.threat_indicators[f"failed_login_ip:{ip_address}"] += 1
            
            if self.threat_indicators[f"failed_login_ip:{ip_address}"] > 10:
                self.blocked_ips.add(ip_address)
                logger.warning(f"Blocked IP address: {ip_address}")
    
    def _get_user_policy(self, username: str) -> SecurityPolicy:
        """Get security policy for user"""
        user_data = self.user_permissions.get(username, {})
        policy_name = user_data.get('policy', 'default')
        
        return self.policies.get(policy_name, self.policies['default'])
    
    def _log_security_event(self, event_type: SecurityEventType,
                           user_id: Optional[str], ip_address: Optional[str],
                           module: str, action: str, success: bool,
                           threat_level: ThreatLevel,
                           details: Optional[Dict[str, Any]] = None):
        """Log security event"""
        event = SecurityEvent(
            id=f"sec_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.security_events)}",
            timestamp=datetime.now(),
            event_type=event_type,
            user_id=user_id,
            ip_address=ip_address,
            module=module,
            action=action,
            success=success,
            threat_level=threat_level,
            details=details or {}
        )
        
        self.security_events.append(event)
        
        # Log critical events
        if threat_level in [ThreatLevel.HIGH, ThreatLevel.CRITICAL]:
            logger.warning(f"Security event: {event_type.value} - {threat_level.value} - {module}:{action}")
        
        # Trigger immediate save for critical events
        if threat_level == ThreatLevel.CRITICAL:
            self._save_data()
    
    def create_user(self, username: str, password: str, 
                   access_level: AccessLevel = AccessLevel.AUTHENTICATED,
                   policy: str = "default") -> bool:
        """Create new user with secure password"""
        if username in self.user_permissions:
            return False
        
        # Hash password
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            username.encode('utf-8'),
            100000
        )
        
        self.user_permissions[username] = {
            'password_hash': base64.b64encode(password_hash).decode(),
            'access_level': access_level.value,
            'policy': policy,
            'created_at': datetime.now().isoformat(),
            'permissions': {},
            'scopes': []
        }
        
        self._save_data()
        return True
    
    def grant_permission(self, username: str, module: str, actions: List[str]):
        """Grant permissions to user"""
        if username not in self.user_permissions:
            return False
        
        if 'permissions' not in self.user_permissions[username]:
            self.user_permissions[username]['permissions'] = {}
        
        if module not in self.user_permissions[username]['permissions']:
            self.user_permissions[username]['permissions'][module] = {}
        
        for action in actions:
            self.user_permissions[username]['permissions'][module][action] = True
        
        self._save_data()
        return True
    
    def get_security_report(self) -> Dict[str, Any]:
        """Generate comprehensive security report"""
        recent_events = list(self.security_events)[-1000:]
        
        # Analyze events
        event_breakdown = defaultdict(int)
        threat_breakdown = defaultdict(int)
        failed_logins = 0
        successful_logins = 0
        
        for event in recent_events:
            event_breakdown[event.event_type.value] += 1
            threat_breakdown[event.threat_level.value] += 1
            
            if event.event_type == SecurityEventType.LOGIN_ATTEMPT:
                if event.success:
                    successful_logins += 1
                else:
                    failed_logins += 1
        
        return {
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_events': len(recent_events),
                'active_sessions': len(self.active_tokens),
                'blocked_ips': len(self.blocked_ips),
                'threat_level': self._calculate_overall_threat_level()
            },
            'events': {
                'breakdown': dict(event_breakdown),
                'threats': dict(threat_breakdown),
                'failed_logins': failed_logins,
                'successful_logins': successful_logins
            },
            'protection': {
                'sacred_circles': len(self.protection_circles),
                'active_policies': len(self.policies),
                'encrypted_files': self._count_encrypted_files()
            },
            'recommendations': self._generate_security_recommendations()
        }
    
    def _calculate_overall_threat_level(self) -> str:
        """Calculate overall system threat level"""
        recent_threats = [
            event for event in list(self.security_events)[-100:]
            if event.threat_level != ThreatLevel.NONE
        ]
        
        if any(e.threat_level == ThreatLevel.CRITICAL for e in recent_threats):
            return "critical"
        elif any(e.threat_level == ThreatLevel.HIGH for e in recent_threats):
            return "high"
        elif len(recent_threats) > 10:
            return "medium"
        elif len(recent_threats) > 0:
            return "low"
        else:
            return "none"
    
    def _count_encrypted_files(self) -> int:
        """Count encrypted files in data directory"""
        count = 0
        for file in Path("data").rglob("*.enc"):
            count += 1
        return count
    
    def _generate_security_recommendations(self) -> List[str]:
        """Generate security recommendations"""
        recommendations = []
        
        # Check password policies
        if any(p.min_password_length < 12 for p in self.policies.values()):
            recommendations.append("Increase minimum password length to 12+ characters")
        
        # Check MFA
        if not all(p.require_mfa for p in self.policies.values()):
            recommendations.append("Enable MFA for all security policies")
        
        # Check encryption
        if not all(p.require_encryption for p in self.policies.values()):
            recommendations.append("Enable encryption for all policies")
        
        # Check recent threats
        recent_threats = sum(1 for e in list(self.security_events)[-100:]
                           if e.threat_level in [ThreatLevel.HIGH, ThreatLevel.CRITICAL])
        
        if recent_threats > 10:
            recommendations.append("High threat activity detected - review security logs")
        
        # Check session timeouts
        if any(p.session_timeout_minutes > 120 for p in self.policies.values()):
            recommendations.append("Reduce session timeout to under 2 hours")
        
        return recommendations

    def get_security_stats(self) -> Dict[str, Any]:
        """Get security statistics"""
        total_events = len(self.security_events)
        recent_events = list(self.security_events)[-1000:]
        
        # Count events by type
        event_counts = defaultdict(int)
        threat_counts = defaultdict(int)
        
        for event in recent_events:
            event_counts[event.event_type.value] += 1
            threat_counts[event.threat_level.value] += 1
        
        # Calculate success rate
        successful_events = sum(1 for e in recent_events if e.success)
        success_rate = (successful_events / len(recent_events) * 100) if recent_events else 0
        
        return {
            'total_events': total_events,
            'recent_events': len(recent_events),
            'event_types': dict(event_counts),
            'threat_levels': dict(threat_counts),
            'success_rate': success_rate,
            'active_tokens': len(self.active_tokens),
            'blocked_ips': len(self.blocked_ips),
            'policies': len(self.policies),
            'protection_circles': len(self.protection_circles),
            'last_event': recent_events[-1].to_dict() if recent_events else None
        }

# Singleton instance
_security_instance = None

def get_security_guardian() -> SecurityGuardian:
    """Get singleton security guardian instance"""
    global _security_instance
    if _security_instance is None:
        _security_instance = SecurityGuardian()
    return _security_instance

# Test security
def test_security():
    """Test security features"""
    guardian = get_security_guardian()
    
    print("\n🔒 Testing NovaOps Security Guardian")
    print("="*50)
    
    # Create test user
    print("\n1. Creating test user...")
    guardian.create_user("test_user", "SecurePassword123!", AccessLevel.TRUSTED)
    
    # Test authentication
    print("\n2. Testing authentication...")
    token = guardian.authenticate("test_user", "SecurePassword123!", "192.168.1.1")
    if token:
        print(f"✅ Authentication successful: {token.token[:20]}...")
    
    # Test threat detection
    print("\n3. Testing threat detection...")
    threat_data = {
        "query": "SELECT * FROM users WHERE 1=1; DROP TABLE users;--"
    }
    threat_level = guardian.detect_threats("database", "query", threat_data, "test_user", "192.168.1.1")
    print(f"Threat level detected: {threat_level.value}")
    
    # Test encryption
    print("\n4. Testing encryption...")
    sensitive_data = {"api_key": "sk-1234567890", "password": "secret123"}
    encrypted = guardian.encrypt_data(sensitive_data, "api_keys")
    print(f"Encrypted data: {encrypted[:50]}...")
    
    decrypted = guardian.decrypt_data(encrypted, "api_keys")
    decrypted_dict = json.loads(decrypted)
    print(f"Decrypted successfully: {list(decrypted_dict.keys())}")
    
    # Apply sacred protection
    print("\n5. Applying sacred protection...")
    guardian.apply_sacred_protection("dylan", "full")
    
    # Generate security report
    print("\n6. Security Report:")
    report = guardian.get_security_report()
    print(f"Overall threat level: {report['summary']['threat_level']}")
    print(f"Active sessions: {report['summary']['active_sessions']}")
    print(f"Total events: {report['summary']['total_events']}")
    print("\nRecommendations:")
    for rec in report['recommendations']:
        print(f"  • {rec}")

if __name__ == "__main__":
    test_security() 