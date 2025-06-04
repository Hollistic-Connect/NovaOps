"""
NovaOps Gmail API Integration
Handles email sending through Gmail API
"""

import os
import json
import logging
import base64
from pathlib import Path
from typing import Optional, List, Dict, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.gmail_api')

class GmailAPI:
    """Gmail API integration for NovaOps"""
    
    def __init__(self):
        self.service = None
        self.credentials = None
        self.token_file = Path("data/credentials/gmail_token.json")
        self.credentials_file = Path("data/credentials/gmail_credentials.json")
        
        # Initialize Gmail service
        self._init_service()
        
    def _init_service(self):
        """Initialize Gmail API service"""
        try:
            # Check for Google API client library
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            
            SCOPES = ['https://www.googleapis.com/auth/gmail.send',
                     'https://www.googleapis.com/auth/gmail.compose']
            
            creds = None
            
            # Load existing token
            if self.token_file.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_file), SCOPES)
            
            # If there are no (valid) credentials available, let the user log in
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if self.credentials_file.exists():
                        flow = InstalledAppFlow.from_client_secrets_file(
                            str(self.credentials_file), SCOPES)
                        creds = flow.run_local_server(port=0)
                    else:
                        logger.warning("Gmail credentials file not found. Using mock mode.")
                        self.service = None
                        return
                
                # Save the credentials for the next run
                self.token_file.parent.mkdir(parents=True, exist_ok=True)
                with open(self.token_file, 'w') as token:
                    token.write(creds.to_json())
            
            self.service = build('gmail', 'v1', credentials=creds)
            self.credentials = creds
            logger.info("Gmail API service initialized successfully")
            
        except ImportError:
            logger.warning("Google API client library not installed. Running in mock mode.")
            logger.info("Install with: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
            self.service = None
        except Exception as e:
            logger.error(f"Failed to initialize Gmail API: {e}")
            self.service = None
    
    def create_message(self, to: str, subject: str, body: str, 
                      from_email: Optional[str] = None,
                      cc: Optional[List[str]] = None,
                      bcc: Optional[List[str]] = None,
                      attachments: Optional[List[Dict[str, Any]]] = None,
                      is_html: bool = False) -> Dict[str, Any]:
        """Create an email message"""
        try:
            # Create message container
            if attachments:
                message = MIMEMultipart()
            else:
                message = MIMEText(body, 'html' if is_html else 'plain')
            
            # Set headers
            message['To'] = to
            message['Subject'] = subject
            
            if from_email:
                message['From'] = from_email
            else:
                # Use default from environment or config
                message['From'] = os.getenv('GMAIL_FROM_EMAIL', 'noreply@mysticonnect.ai')
            
            if cc:
                message['Cc'] = ', '.join(cc)
            
            if bcc:
                message['Bcc'] = ', '.join(bcc)
            
            # Add body if multipart
            if attachments:
                message.attach(MIMEText(body, 'html' if is_html else 'plain'))
                
                # Add attachments
                for attachment in attachments:
                    self._attach_file(message, attachment)
            
            # Encode the message
            raw_message = base64.urlsafe_b64encode(
                message.as_bytes()).decode('utf-8')
            
            return {'raw': raw_message}
            
        except Exception as e:
            logger.error(f"Failed to create message: {e}")
            raise
    
    def _attach_file(self, message: MIMEMultipart, attachment: Dict[str, Any]):
        """Attach a file to the message"""
        try:
            file_path = attachment.get('path')
            file_name = attachment.get('name', Path(file_path).name)
            
            # Read file
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Create attachment
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(file_data)
            encoders.encode_base64(part)
            
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {file_name}'
            )
            
            message.attach(part)
            
        except Exception as e:
            logger.error(f"Failed to attach file: {e}")
    
    async def send_email(self, to: str, subject: str, body: str,
                        from_email: Optional[str] = None,
                        cc: Optional[List[str]] = None,
                        bcc: Optional[List[str]] = None,
                        attachments: Optional[List[Dict[str, Any]]] = None,
                        is_html: bool = False) -> bool:
        """Send an email through Gmail API"""
        try:
            if not self.service:
                logger.warning("Gmail API not available. Simulating email send.")
                logger.info(f"Would send email to: {to}")
                logger.info(f"Subject: {subject}")
                logger.info(f"Body preview: {body[:100]}...")
                
                # Save to mock sent folder
                self._save_mock_email(to, subject, body)
                return True
            
            # Create message
            message = self.create_message(
                to=to,
                subject=subject,
                body=body,
                from_email=from_email,
                cc=cc,
                bcc=bcc,
                attachments=attachments,
                is_html=is_html
            )
            
            # Send message
            result = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            logger.info(f"Email sent successfully. Message ID: {result['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def _save_mock_email(self, to: str, subject: str, body: str):
        """Save mock email for testing"""
        mock_dir = Path("data/communications/mock_sent")
        mock_dir.mkdir(parents=True, exist_ok=True)
        
        email_data = {
            'to': to,
            'subject': subject,
            'body': body,
            'sent_at': str(asyncio.get_event_loop().time())
        }
        
        filename = mock_dir / f"email_{len(list(mock_dir.glob('*.json')))}.json"
        with open(filename, 'w') as f:
            json.dump(email_data, f, indent=2)
    
    async def send_bulk_emails(self, recipients: List[Dict[str, str]], 
                             subject_template: str,
                             body_template: str,
                             is_html: bool = True,
                             delay_seconds: int = 1) -> Dict[str, Any]:
        """Send bulk emails with rate limiting"""
        results = {
            'sent': [],
            'failed': []
        }
        
        for recipient in recipients:
            try:
                # Personalize subject and body
                subject = subject_template.format(**recipient)
                body = body_template.format(**recipient)
                
                # Send email
                success = await self.send_email(
                    to=recipient['email'],
                    subject=subject,
                    body=body,
                    is_html=is_html
                )
                
                if success:
                    results['sent'].append(recipient['email'])
                else:
                    results['failed'].append(recipient['email'])
                
                # Rate limiting
                await asyncio.sleep(delay_seconds)
                
            except Exception as e:
                logger.error(f"Failed to send to {recipient.get('email')}: {e}")
                results['failed'].append(recipient.get('email', 'unknown'))
        
        logger.info(f"Bulk send complete. Sent: {len(results['sent'])}, Failed: {len(results['failed'])}")
        return results
    
    def create_draft(self, to: str, subject: str, body: str,
                    from_email: Optional[str] = None,
                    is_html: bool = False) -> Optional[str]:
        """Create a draft email"""
        try:
            if not self.service:
                logger.warning("Gmail API not available. Cannot create draft.")
                return None
            
            # Create message
            message = self.create_message(
                to=to,
                subject=subject,
                body=body,
                from_email=from_email,
                is_html=is_html
            )
            
            # Create draft
            draft = {
                'message': message
            }
            
            result = self.service.users().drafts().create(
                userId='me',
                body=draft
            ).execute()
            
            draft_id = result['id']
            logger.info(f"Draft created successfully. Draft ID: {draft_id}")
            return draft_id
            
        except Exception as e:
            logger.error(f"Failed to create draft: {e}")
            return None
    
    def get_email_templates(self) -> List[Dict[str, str]]:
        """Get available email templates"""
        templates_dir = Path("data/communications/templates")
        templates = []
        
        if templates_dir.exists():
            for template_file in templates_dir.glob("*.html"):
                templates.append({
                    'name': template_file.stem,
                    'path': str(template_file),
                    'modified': template_file.stat().st_mtime
                })
        
        return templates
    
    def validate_email_address(self, email: str) -> bool:
        """Validate email address format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def get_quota_info(self) -> Dict[str, Any]:
        """Get Gmail API quota information"""
        # This would typically connect to Gmail API to check quotas
        # For now, return mock data
        return {
            'daily_quota': 1000,
            'daily_used': 0,
            'per_user_quota': 250,
            'per_user_used': 0,
            'status': 'healthy'
        }
    
    def setup_oauth_credentials(self, client_id: str, client_secret: str,
                              redirect_uri: str = 'http://localhost:8080'):
        """Setup OAuth credentials for Gmail API"""
        credentials = {
            "installed": {
                "client_id": client_id,
                "client_secret": client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "redirect_uris": [redirect_uri]
            }
        }
        
        # Save credentials
        self.credentials_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.credentials_file, 'w') as f:
            json.dump(credentials, f, indent=2)
        
        logger.info("OAuth credentials saved. Run initialization to authenticate.")
        
        # Reinitialize service
        self._init_service()

# Singleton instance
_gmail_api_instance = None

def get_gmail_api() -> GmailAPI:
    """Get the singleton GmailAPI instance"""
    global _gmail_api_instance
    if _gmail_api_instance is None:
        _gmail_api_instance = GmailAPI()
    return _gmail_api_instance

# Test functionality
async def main():
    """Test Gmail API"""
    gmail = get_gmail_api()
    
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