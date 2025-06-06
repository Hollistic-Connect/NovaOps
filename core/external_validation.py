"""
NovaOps External Service Validator
Validates and manages external service connections
"""

import os
import logging
import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger('novaops.external_validation')

class ServiceStatus(Enum):
    READY = "ready"
    DEGRADED = "degraded"
    FAILED = "failed"
    DISABLED = "disabled"

@dataclass
class ServiceConfig:
    name: str
    required_vars: List[str]
    optional_vars: List[str] = None
    test_function: Optional[callable] = None
    fallback_mode: str = "local"
    
    def __post_init__(self):
        if self.optional_vars is None:
            self.optional_vars = []

class ExternalServiceValidator:
    """Validates and manages external service connections"""
    
    def __init__(self):
        self.services: Dict[str, ServiceConfig] = {
            'supabase': ServiceConfig(
                name='Supabase',
                required_vars=['SUPABASE_URL', 'SUPABASE_ANON_KEY'],
                test_function=self._test_supabase
            ),
            'notion': ServiceConfig(
                name='Notion',
                required_vars=['NOTION_TOKEN', 'NOTION_DATABASE_ID'],
                test_function=self._test_notion
            ),
            'stripe': ServiceConfig(
                name='Stripe',
                required_vars=['STRIPE_SECRET_KEY', 'STRIPE_PUBLISHABLE_KEY'],
                test_function=self._test_stripe
            ),
            'openai': ServiceConfig(
                name='OpenAI',
                required_vars=['OPENAI_API_KEY'],
                optional_vars=['OPENAI_ORG_ID'],
                test_function=self._test_openai
            ),
            'gmail': ServiceConfig(
                name='Gmail',
                required_vars=['GMAIL_CREDENTIALS_FILE', 'GMAIL_TOKEN_FILE'],
                test_function=self._test_gmail
            )
        }
        
        self.status: Dict[str, ServiceStatus] = {}
    
    async def _test_supabase(self) -> bool:
        """Test Supabase connection"""
        try:
            from supabase import create_client
            url = os.getenv('SUPABASE_URL')
            key = os.getenv('SUPABASE_ANON_KEY')
            client = create_client(url, key)
            # Test a simple query
            await client.table('health_check').select('id').limit(1).execute()
            return True
        except Exception as e:
            logger.error(f"Supabase connection test failed: {e}")
            return False
    
    async def _test_notion(self) -> bool:
        """Test Notion connection"""
        try:
            from notion_client import AsyncClient
            token = os.getenv('NOTION_TOKEN')
            client = AsyncClient(auth=token)
            # Test API access
            await client.users.me()
            return True
        except Exception as e:
            logger.error(f"Notion connection test failed: {e}")
            return False
    
    async def _test_stripe(self) -> bool:
        """Test Stripe connection"""
        try:
            import stripe
            stripe.api_key = os.getenv('STRIPE_SECRET_KEY')
            # Test API access
            await stripe.Customer.list(limit=1)
            return True
        except Exception as e:
            logger.error(f"Stripe connection test failed: {e}")
            return False
    
    async def _test_openai(self) -> bool:
        """Test OpenAI connection"""
        try:
            import openai
            openai.api_key = os.getenv('OPENAI_API_KEY')
            if org_id := os.getenv('OPENAI_ORG_ID'):
                openai.organization = org_id
            # Test API access with minimal tokens
            await openai.Completion.create(
                model="gpt-3.5-turbo-instruct",
                prompt="test",
                max_tokens=1
            )
            return True
        except Exception as e:
            logger.error(f"OpenAI connection test failed: {e}")
            return False
    
    async def _test_gmail(self) -> bool:
        """Test Gmail connection"""
        try:
            from integrations.gmail_api import get_gmail_api
            gmail = get_gmail_api()
            # Test API access
            await gmail.test_connection()
            return True
        except Exception as e:
            logger.error(f"Gmail connection test failed: {e}")
            return False
    
    def _check_env_vars(self, service: ServiceConfig) -> bool:
        """Check if required environment variables are set"""
        missing_vars = [var for var in service.required_vars if not os.getenv(var)]
        if missing_vars:
            logger.warning(f"{service.name} missing required variables: {missing_vars}")
            return False
        return True
    
    async def validate_service(self, service_name: str) -> ServiceStatus:
        """Validate a specific service"""
        service = self.services.get(service_name)
        if not service:
            raise ValueError(f"Unknown service: {service_name}")
        
        # Check environment variables
        if not self._check_env_vars(service):
            self.status[service_name] = ServiceStatus.DEGRADED
            return ServiceStatus.DEGRADED
        
        # Test connection if test function exists
        if service.test_function:
            success = await service.test_function()
            self.status[service_name] = ServiceStatus.READY if success else ServiceStatus.FAILED
            return self.status[service_name]
        
        # If no test function, assume ready if env vars are set
        self.status[service_name] = ServiceStatus.READY
        return ServiceStatus.READY
    
    async def validate_all_services(self) -> Dict[str, ServiceStatus]:
        """Validate all services"""
        tasks = [self.validate_service(name) for name in self.services]
        await asyncio.gather(*tasks)
        return self.status
    
    def get_service_status(self, service_name: str) -> ServiceStatus:
        """Get current status of a service"""
        return self.status.get(service_name, ServiceStatus.DISABLED)
    
    def is_service_ready(self, service_name: str) -> bool:
        """Check if a service is ready"""
        return self.get_service_status(service_name) == ServiceStatus.READY

# Singleton instance
_validator_instance = None

async def get_service_validator() -> ExternalServiceValidator:
    """Get or create service validator instance"""
    global _validator_instance
    if _validator_instance is None:
        _validator_instance = ExternalServiceValidator()
        await _validator_instance.validate_all_services()
    return _validator_instance 