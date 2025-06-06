"""
NovaOps Gmail API Integration
Handles email communication with proper authentication and message management
"""

import os
import json
import logging
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64
import pickle
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import aiofiles

from core.secrets import get_secrets_manager
from core.audit import get_audit_logger, AuditLevel, AuditCategory

# Configure logging
logger = logging.getLogger('novaops.gmail')

class GmailError(Exception):
    """Base exception for Gmail API errors"""
    pass

class GmailAuthError(GmailError):
    """Raised when authentication fails"""
    pass

class GmailAPI:
    """Gmail API integration"""
    
    SCOPES = [
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.send',
        'https://www.googleapis.com/auth/gmail.modify'
    ]
    
    def __init__(self):
        # Set up storage
        self.credentials_dir = Path('data/credentials')
        self.credentials_dir.mkdir(parents=True, exist_ok=True)
        self.token_path = self.credentials_dir / 'gmail_token.pickle'
        self.credentials_path = self.credentials_dir / 'gmail_credentials.json'
        
        # API client
        self.service = None
        self.user_id = 'me'
        
        # Cache
        self.labels_cache = {}
        self._cache_lock = asyncio.Lock()
        
        # Audit logger
        self.audit = None
        self.secrets = None
        
        # Initialize
        asyncio.create_task(self._init_api())
    
    async def _init_api(self):
        """Initialize Gmail API client"""
        try:
            # Get audit logger
            self.audit = await get_audit_logger()
            self.secrets = await get_secrets_manager()
            
            # Load or get credentials
            creds = await self._get_credentials()
            
            # Build service
            self.service = build('gmail', 'v1', credentials=creds)
            
            # Log success
            await self.audit.log_event(
                action="gmail_api_init",
                level=AuditLevel.INFO,
                category=AuditCategory.SYSTEM,
                details={"status": "initialized"}
            )
            
            logger.info("Gmail API initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize Gmail API: {e}")
            await self.audit.log_event(
                action="gmail_api_init",
                level=AuditLevel.ERROR,
                category=AuditCategory.SYSTEM,
                details={"error": str(e)}
            )
    
    async def _get_credentials(self) -> Credentials:
        """Get Gmail API credentials"""
        creds = None
        
        # Try to load existing token
        if self.token_path.exists():
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials available, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    logger.error(f"Failed to refresh token: {e}")
                    creds = None
            
            if not creds:
                # Get credentials from secrets
                try:
                    creds_json = await self.secrets.get_secret('gmail_credentials')
                    with open(self.credentials_path, 'w') as f:
                        f.write(creds_json)
                except Exception as e:
                    logger.error(f"Failed to get credentials from secrets: {e}")
                    raise GmailAuthError("No Gmail credentials available")
                
                # Get new token
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path,
                    self.SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)
        
        return creds
    
    async def send_email(
        self,
        to: Union[str, List[str]],
        subject: str,
        body: str,
        html: Optional[str] = None,
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        thread_id: Optional[str] = None
    ) -> str:
        """Send an email"""
        try:
            # Create message
            message = MIMEMultipart('alternative')
            message['to'] = to if isinstance(to, str) else ','.join(to)
            message['subject'] = subject
            
            if cc:
                message['cc'] = cc if isinstance(cc, str) else ','.join(cc)
            if bcc:
                message['bcc'] = bcc if isinstance(bcc, str) else ','.join(bcc)
            
            # Add body
            message.attach(MIMEText(body, 'plain'))
            if html:
                message.attach(MIMEText(html, 'html'))
            
            # Encode message
            encoded_message = base64.urlsafe_b64encode(
                message.as_bytes()
            ).decode()
            
            # Create send request
            send_message = {
                'raw': encoded_message,
                'threadId': thread_id
            }
            
            # Send message
            result = self.service.users().messages().send(
                userId=self.user_id,
                body=send_message
            ).execute()
            
            # Log event
            await self.audit.log_event(
                action="send_email",
                level=AuditLevel.INFO,
                category=AuditCategory.COMMUNICATION,
                details={
                    "to": to,
                    "subject": subject,
                    "thread_id": thread_id,
                    "message_id": result['id']
                }
            )
            
            return result['id']
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            await self.audit.log_event(
                action="send_email",
                level=AuditLevel.ERROR,
                category=AuditCategory.COMMUNICATION,
                details={
                    "error": str(e),
                    "to": to,
                    "subject": subject
                }
            )
            raise GmailError(f"Failed to send email: {e}")
    
    async def get_messages(
        self,
        query: Optional[str] = None,
        max_results: int = 100,
        include_body: bool = False
    ) -> List[Dict[str, Any]]:
        """Get messages matching query"""
        try:
            # List messages
            results = self.service.users().messages().list(
                userId=self.user_id,
                q=query,
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            # Get full message details if needed
            if include_body:
                full_messages = []
                for msg in messages:
                    message = self.service.users().messages().get(
                        userId=self.user_id,
                        id=msg['id'],
                        format='full'
                    ).execute()
                    full_messages.append(message)
                messages = full_messages
            
            # Log event
            await self.audit.log_event(
                action="get_messages",
                level=AuditLevel.INFO,
                category=AuditCategory.COMMUNICATION,
                details={
                    "query": query,
                    "count": len(messages)
                }
            )
            
            return messages
            
        except Exception as e:
            logger.error(f"Failed to get messages: {e}")
            await self.audit.log_event(
                action="get_messages",
                level=AuditLevel.ERROR,
                category=AuditCategory.COMMUNICATION,
                details={
                    "error": str(e),
                    "query": query
                }
            )
            raise GmailError(f"Failed to get messages: {e}")
    
    async def get_thread(self, thread_id: str) -> Dict[str, Any]:
        """Get a thread by ID"""
        try:
            thread = self.service.users().threads().get(
                userId=self.user_id,
                id=thread_id
            ).execute()
            
            await self.audit.log_event(
                action="get_thread",
                level=AuditLevel.INFO,
                category=AuditCategory.COMMUNICATION,
                details={
                    "thread_id": thread_id,
                    "message_count": len(thread['messages'])
                }
            )
            
            return thread
            
        except Exception as e:
            logger.error(f"Failed to get thread {thread_id}: {e}")
            await self.audit.log_event(
                action="get_thread",
                level=AuditLevel.ERROR,
                category=AuditCategory.COMMUNICATION,
                details={
                    "error": str(e),
                    "thread_id": thread_id
                }
            )
            raise GmailError(f"Failed to get thread: {e}")
    
    async def modify_message(
        self,
        message_id: str,
        add_labels: Optional[List[str]] = None,
        remove_labels: Optional[List[str]] = None
    ):
        """Modify message labels"""
        try:
            # Get label IDs
            label_ids = {
                'addLabelIds': [],
                'removeLabelIds': []
            }
            
            if add_labels:
                label_ids['addLabelIds'] = await self._get_label_ids(add_labels)
            if remove_labels:
                label_ids['removeLabelIds'] = await self._get_label_ids(remove_labels)
            
            # Modify message
            result = self.service.users().messages().modify(
                userId=self.user_id,
                id=message_id,
                body=label_ids
            ).execute()
            
            await self.audit.log_event(
                action="modify_message",
                level=AuditLevel.INFO,
                category=AuditCategory.COMMUNICATION,
                details={
                    "message_id": message_id,
                    "add_labels": add_labels,
                    "remove_labels": remove_labels
                }
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to modify message {message_id}: {e}")
            await self.audit.log_event(
                action="modify_message",
                level=AuditLevel.ERROR,
                category=AuditCategory.COMMUNICATION,
                details={
                    "error": str(e),
                    "message_id": message_id
                }
            )
            raise GmailError(f"Failed to modify message: {e}")
    
    async def _get_label_ids(self, label_names: List[str]) -> List[str]:
        """Get label IDs from names"""
        async with self._cache_lock:
            # Update cache if empty
            if not self.labels_cache:
                results = self.service.users().labels().list(
                    userId=self.user_id
                ).execute()
                
                for label in results['labels']:
                    self.labels_cache[label['name']] = label['id']
            
            # Get IDs
            label_ids = []
            for name in label_names:
                if name in self.labels_cache:
                    label_ids.append(self.labels_cache[name])
                else:
                    # Try to create label
                    try:
                        label = self.service.users().labels().create(
                            userId=self.user_id,
                            body={'name': name}
                        ).execute()
                        self.labels_cache[name] = label['id']
                        label_ids.append(label['id'])
                    except Exception as e:
                        logger.error(f"Failed to create label {name}: {e}")
            
            return label_ids

# Global Gmail API instance
_gmail_api = None

async def get_gmail_api() -> GmailAPI:
    """Get or create Gmail API instance"""
    global _gmail_api
    if _gmail_api is None:
        _gmail_api = GmailAPI()
        await _gmail_api._init_api()
    return _gmail_api

# Test functionality
async def main():
    """Test Gmail API"""
    gmail = await get_gmail_api()
    
    # Test email validation
    test_email = "test@example.com"
    is_valid = gmail.validate_email_address(test_email)
    print(f"Email {test_email} is valid: {is_valid}")
    
    # Test sending email
    success = await gmail.send_email(
        to="test@mysticonnect.ai",
        subject="Test Email from NovaOps",
        body="<h1>Greetings!</h1><p>This is a test email from the NovaOps Gmail integration.</p>",
        is_html=True
    )
    
    print(f"Email send {'successful' if success else 'failed'}")
    
    # Check quota
    quota = gmail.get_quota_info()
    print(f"Gmail quota: {quota}")

if __name__ == "__main__":
    asyncio.run(main()) 