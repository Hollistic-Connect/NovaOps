"""
NovaOps API Configuration Hub
Central configuration for all external API integrations
"""

import os
from typing import Dict, Optional, Any
from pathlib import Path
from dotenv import load_dotenv
import json
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger('novaops.api_config')

class APIConfig:
    """Central API configuration management"""
    
    def __init__(self):
        # Base configuration directory
        self.config_dir = Path("config")
        self.secrets_file = self.config_dir / "api_secrets.json"
        self.env_file = Path(".env")
        
        # API configurations
        self.apis = {
            # AI Services
            "openai": {
                "name": "OpenAI API",
                "key_env": "OPENAI_API_KEY",
                "base_url": "https://api.openai.com/v1",
                "required": True,
                "status": "not_configured"
            },
            
            # Communication Services
            "discord": {
                "name": "Discord Bot",
                "key_env": "DISCORD_TOKEN",
                "required": True,
                "status": "not_configured"
            },
            "gmail": {
                "name": "Gmail API",
                "credentials_file": "config/gmail_credentials.json",
                "token_file": "config/gmail_token.json",
                "scopes": [
                    "https://www.googleapis.com/auth/gmail.send",
                    "https://www.googleapis.com/auth/gmail.readonly",
                    "https://www.googleapis.com/auth/gmail.modify"
                ],
                "required": True,
                "status": "not_configured"
            },
            "twilio": {
                "name": "Twilio SMS",
                "account_sid_env": "TWILIO_ACCOUNT_SID",
                "auth_token_env": "TWILIO_AUTH_TOKEN",
                "phone_number_env": "TWILIO_PHONE_NUMBER",
                "required": False,
                "status": "not_configured"
            },
            
            # Payment Services
            "stripe": {
                "name": "Stripe Payments",
                "key_env": "STRIPE_API_KEY",
                "webhook_secret_env": "STRIPE_WEBHOOK_SECRET",
                "base_url": "https://api.stripe.com/v1",
                "required": True,
                "status": "not_configured"
            },
            "paypal": {
                "name": "PayPal",
                "client_id_env": "PAYPAL_CLIENT_ID",
                "client_secret_env": "PAYPAL_CLIENT_SECRET",
                "sandbox": True,
                "required": False,
                "status": "not_configured"
            },
            
            # Analytics & Monitoring
            "google_analytics": {
                "name": "Google Analytics",
                "measurement_id_env": "GA_MEASUREMENT_ID",
                "api_secret_env": "GA_API_SECRET",
                "required": False,
                "status": "not_configured"
            },
            "sentry": {
                "name": "Sentry Error Tracking",
                "dsn_env": "SENTRY_DSN",
                "environment": "production",
                "required": False,
                "status": "not_configured"
            },
            
            # Cloud Services
            "aws": {
                "name": "Amazon Web Services",
                "access_key_env": "AWS_ACCESS_KEY_ID",
                "secret_key_env": "AWS_SECRET_ACCESS_KEY",
                "region_env": "AWS_DEFAULT_REGION",
                "services": ["s3", "ses", "lambda"],
                "required": False,
                "status": "not_configured"
            },
            "cloudflare": {
                "name": "Cloudflare",
                "api_token_env": "CLOUDFLARE_API_TOKEN",
                "zone_id_env": "CLOUDFLARE_ZONE_ID",
                "required": False,
                "status": "not_configured"
            },
            
            # Database & Storage
            "mongodb": {
                "name": "MongoDB Atlas",
                "uri_env": "MONGODB_URI",
                "database": "mysticonnect",
                "required": True,
                "status": "not_configured"
            },
            "redis": {
                "name": "Redis Cache",
                "url_env": "REDIS_URL",
                "required": False,
                "status": "not_configured"
            },
            
            # Marketing & CRM
            "mailchimp": {
                "name": "Mailchimp",
                "api_key_env": "MAILCHIMP_API_KEY",
                "server_prefix_env": "MAILCHIMP_SERVER",
                "list_id_env": "MAILCHIMP_LIST_ID",
                "required": False,
                "status": "not_configured"
            },
            "hubspot": {
                "name": "HubSpot CRM",
                "api_key_env": "HUBSPOT_API_KEY",
                "required": False,
                "status": "not_configured"
            },
            
            # Social Media
            "twitter": {
                "name": "Twitter/X API",
                "api_key_env": "TWITTER_API_KEY",
                "api_secret_env": "TWITTER_API_SECRET",
                "bearer_token_env": "TWITTER_BEARER_TOKEN",
                "required": False,
                "status": "not_configured"
            },
            "instagram": {
                "name": "Instagram Graph API",
                "access_token_env": "INSTAGRAM_ACCESS_TOKEN",
                "business_id_env": "INSTAGRAM_BUSINESS_ID",
                "required": False,
                "status": "not_configured"
            },
            
            # Development & Deployment
            "github": {
                "name": "GitHub API",
                "token_env": "GITHUB_TOKEN",
                "repo": "mysticonnect/novaops",
                "required": False,
                "status": "not_configured"
            },
            "vercel": {
                "name": "Vercel Deployment",
                "token_env": "VERCEL_TOKEN",
                "project_id_env": "VERCEL_PROJECT_ID",
                "required": False,
                "status": "not_configured"
            },
            
            # Blockchain & Web3
            "alchemy": {
                "name": "Alchemy Web3",
                "api_key_env": "ALCHEMY_API_KEY",
                "network": "eth-mainnet",
                "required": False,
                "status": "not_configured"
            },
            
            # AI/ML Services
            "replicate": {
                "name": "Replicate ML",
                "api_token_env": "REPLICATE_API_TOKEN",
                "required": False,
                "status": "not_configured"
            },
            "anthropic": {
                "name": "Anthropic Claude",
                "api_key_env": "ANTHROPIC_API_KEY",
                "required": False,
                "status": "not_configured"
            }
        }
        
        # Load configurations
        self._load_configs()
    
    def _load_configs(self):
        """Load API configurations from environment and files"""
        # Check each API configuration
        for api_key, config in self.apis.items():
            if self._check_api_config(api_key, config):
                config["status"] = "configured"
            else:
                config["status"] = "not_configured"
                if config.get("required", False):
                    logger.warning(f"Required API not configured: {config['name']}")
    
    def _check_api_config(self, api_key: str, config: Dict[str, Any]) -> bool:
        """Check if an API is properly configured"""
        # Check for API key in environment
        if "key_env" in config:
            if not os.getenv(config["key_env"]):
                return False
        
        # Check for multiple environment variables
        for key in ["account_sid_env", "auth_token_env", "client_id_env", 
                    "api_key_env", "api_secret_env", "access_key_env", 
                    "secret_key_env", "token_env", "bearer_token_env"]:
            if key in config and not os.getenv(config[key]):
                return False
        
        # Check for credential files
        if "credentials_file" in config:
            if not Path(config["credentials_file"]).exists():
                return False
        
        return True
    
    def get_api_key(self, api_name: str) -> Optional[str]:
        """Get API key for a service"""
        if api_name not in self.apis:
            return None
        
        config = self.apis[api_name]
        
        # Try different key environment variable names
        for key_name in ["key_env", "api_key_env", "token_env", "api_token_env"]:
            if key_name in config:
                return os.getenv(config[key_name])
        
        return None
    
    def get_credentials(self, api_name: str) -> Dict[str, Any]:
        """Get all credentials for an API"""
        if api_name not in self.apis:
            return {}
        
        config = self.apis[api_name]
        credentials = {}
        
        # Collect all environment-based credentials
        env_keys = [k for k in config.keys() if k.endswith("_env")]
        for env_key in env_keys:
            actual_key = env_key.replace("_env", "")
            credentials[actual_key] = os.getenv(config[env_key])
        
        # Add file-based credentials if they exist
        if "credentials_file" in config:
            cred_path = Path(config["credentials_file"])
            if cred_path.exists():
                with open(cred_path, 'r') as f:
                    credentials["file_credentials"] = json.load(f)
        
        return credentials
    
    def get_status_report(self) -> Dict[str, Any]:
        """Get comprehensive API configuration status"""
        total_apis = len(self.apis)
        configured = sum(1 for api in self.apis.values() if api["status"] == "configured")
        required_configured = sum(1 for api in self.apis.values() 
                                if api.get("required") and api["status"] == "configured")
        required_total = sum(1 for api in self.apis.values() if api.get("required"))
        
        return {
            "summary": {
                "total_apis": total_apis,
                "configured": configured,
                "percentage": (configured / total_apis * 100) if total_apis > 0 else 0,
                "required_configured": required_configured,
                "required_total": required_total,
                "all_required_ready": required_configured == required_total
            },
            "apis": {
                name: {
                    "name": api["name"],
                    "status": api["status"],
                    "required": api.get("required", False)
                }
                for name, api in self.apis.items()
            },
            "missing_required": [
                api["name"] for name, api in self.apis.items()
                if api.get("required") and api["status"] != "configured"
            ]
        }
    
    def generate_env_template(self) -> str:
        """Generate .env.template file content"""
        template_lines = [
            "# NovaOps API Configuration Template",
            "# Copy this to .env and fill in your actual API keys",
            "# Generated by NovaOps API Config",
            ""
        ]
        
        # Group by category
        categories = {
            "AI Services": ["openai", "anthropic", "replicate"],
            "Communication": ["discord", "twilio"],
            "Payments": ["stripe", "paypal"],
            "Analytics": ["google_analytics", "sentry"],
            "Cloud": ["aws", "cloudflare"],
            "Database": ["mongodb", "redis"],
            "Marketing": ["mailchimp", "hubspot"],
            "Social Media": ["twitter", "instagram"],
            "Development": ["github", "vercel"],
            "Web3": ["alchemy"]
        }
        
        for category, api_names in categories.items():
            template_lines.append(f"\n# {category}")
            template_lines.append("#" + "="*50)
            
            for api_name in api_names:
                if api_name in self.apis:
                    api = self.apis[api_name]
                    template_lines.append(f"\n# {api['name']}")
                    
                    # Add all environment variables
                    for key, value in api.items():
                        if key.endswith("_env"):
                            var_name = value
                            template_lines.append(f"{var_name}=")
        
        template_lines.append("\n# Gmail API credentials should be placed in config/gmail_credentials.json")
        
        return "\n".join(template_lines)
    
    def setup_api(self, api_name: str, credentials: Dict[str, str]) -> bool:
        """Setup API credentials"""
        if api_name not in self.apis:
            logger.error(f"Unknown API: {api_name}")
            return False
        
        config = self.apis[api_name]
        
        try:
            # Update environment variables
            env_content = []
            if self.env_file.exists():
                with open(self.env_file, 'r') as f:
                    env_content = f.readlines()
            
            # Add new credentials
            for key, value in credentials.items():
                env_var_key = config.get(f"{key}_env")
                if env_var_key:
                    # Update or add the environment variable
                    updated = False
                    for i, line in enumerate(env_content):
                        if line.startswith(f"{env_var_key}="):
                            env_content[i] = f"{env_var_key}={value}\n"
                            updated = True
                            break
                    
                    if not updated:
                        env_content.append(f"{env_var_key}={value}\n")
            
            # Write back to .env
            with open(self.env_file, 'w') as f:
                f.writelines(env_content)
            
            # Reload configuration
            load_dotenv(override=True)
            self._load_configs()
            
            logger.info(f"Successfully configured {config['name']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup {api_name}: {e}")
            return False

# Singleton instance
_api_config = None

def get_api_config() -> APIConfig:
    """Get singleton API configuration instance"""
    global _api_config
    if _api_config is None:
        _api_config = APIConfig()
    return _api_config

# Helper functions
def check_apis() -> Dict[str, Any]:
    """Check all API configurations"""
    config = get_api_config()
    return config.get_status_report()

def get_api_key(api_name: str) -> Optional[str]:
    """Get API key for a service"""
    config = get_api_config()
    return config.get_api_key(api_name)

def setup_api(api_name: str, **credentials) -> bool:
    """Setup API with credentials"""
    config = get_api_config()
    return config.setup_api(api_name, credentials)

if __name__ == "__main__":
    # Generate status report
    config = get_api_config()
    status = config.get_status_report()
    
    print("\n🔑 NovaOps API Configuration Status")
    print("="*50)
    print(f"Total APIs: {status['summary']['total_apis']}")
    print(f"Configured: {status['summary']['configured']} ({status['summary']['percentage']:.1f}%)")
    print(f"Required APIs Ready: {status['summary']['required_configured']}/{status['summary']['required_total']}")
    
    if status['missing_required']:
        print("\n❌ Missing Required APIs:")
        for api in status['missing_required']:
            print(f"   - {api}")
    
    print("\n📋 All APIs:")
    for name, info in status['apis'].items():
        icon = "✅" if info['status'] == "configured" else "❌"
        req = " (REQUIRED)" if info['required'] else ""
        print(f"   {icon} {info['name']}{req}")
    
    # Generate .env template
    print("\n📄 Generating .env.template...")
    template = config.generate_env_template()
    with open(".env.template", "w") as f:
        f.write(template)
    print("✅ Generated .env.template file") 