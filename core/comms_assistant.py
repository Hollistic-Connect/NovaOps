"""
NovaOps Communications Assistant - Auto-emails with MystiDNA tone
Manages all automated communications for the MystiConnect ecosystem
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import asyncio
import re
try:
    from jinja2 import Template
    JINJA2_AVAILABLE = True
except ImportError:
    JINJA2_AVAILABLE = False
    # Basic template replacement when jinja2 not available
    class Template:
        def __init__(self, template_str):
            self.template_str = template_str
        
        def render(self, **kwargs):
            result = self.template_str
            for key, value in kwargs.items():
                result = result.replace(f'{{{{{key}}}}}', str(value))
                result = result.replace(f'{{{{ {key} }}}}', str(value))
            return result

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.comms_assistant')

# Communication types
class CommType(Enum):
    EMAIL = "email"
    SMS = "sms"
    DISCORD = "discord"
    SLACK = "slack"
    WEBHOOK = "webhook"

# Email categories
class EmailCategory(Enum):
    WELCOME = "welcome"
    NOTIFICATION = "notification"
    UPDATE = "update"
    REMINDER = "reminder"
    ALERT = "alert"
    REPORT = "report"
    MARKETING = "marketing"
    SUPPORT = "support"

# MystiDNA tone elements
class MystiTone(Enum):
    MYSTICAL = "mystical"
    EMPOWERING = "empowering"
    INNOVATIVE = "innovative"
    FRIENDLY = "friendly"
    PROFESSIONAL = "professional"
    URGENT = "urgent"
    CELEBRATORY = "celebratory"

@dataclass
class Communication:
    """Communication record model"""
    id: str
    type: CommType
    category: EmailCategory
    recipient: str
    subject: str
    content: str
    tone: List[MystiTone]
    status: str  # draft, scheduled, sent, failed
    scheduled_for: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    metadata: Dict[str, Any] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['category'] = self.category.value
        data['tone'] = [t.value for t in self.tone]
        if self.scheduled_for:
            data['scheduled_for'] = self.scheduled_for.isoformat()
        if self.sent_at:
            data['sent_at'] = self.sent_at.isoformat()
        data['created_at'] = self.created_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Communication':
        """Create from dictionary"""
        data['type'] = CommType(data['type'])
        data['category'] = EmailCategory(data['category'])
        data['tone'] = [MystiTone(t) for t in data['tone']]
        if data.get('scheduled_for'):
            data['scheduled_for'] = datetime.fromisoformat(data['scheduled_for'])
        if data.get('sent_at'):
            data['sent_at'] = datetime.fromisoformat(data['sent_at'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)

class CommsAssistant:
    """Main communications management system"""
    
    def __init__(self):
        self.communications: Dict[str, Communication] = {}
        self.templates: Dict[str, str] = {}
        self.tone_library: Dict[str, Any] = {}
        self.gmail_client = None
        
        # Storage
        self.data_dir = Path("data/communications")
        self.comms_file = self.data_dir / "communications.json"
        self.templates_dir = self.data_dir / "templates"
        self.tone_file = self.data_dir / "mystidna_tone.json"
        
        # MystiDNA sacred phrases
        self.sacred_phrases = {
            "greeting": [
                "Greetings, sacred innovator",
                "Welcome to the mystical realm",
                "Blessed be your journey",
                "May the code be with you"
            ],
            "closing": [
                "In sacred innovation",
                "With mystical regards",
                "May your path be illuminated",
                "In unity and code"
            ],
            "empowerment": [
                "You are the architect of digital destiny",
                "Your vision shapes reality",
                "Together we transcend limitations",
                "The future flows through your fingertips"
            ]
        }
        
        # Initialize
        self._init_storage()
        self._init_clients()
        self._load_data()
        self._load_tone_library()
        
        if not JINJA2_AVAILABLE:
            logger.warning("jinja2 not installed - using basic template rendering. Install with: pip install jinja2")
        
        logger.info("CommsAssistant initialized")
    
    def _init_storage(self):
        """Initialize storage"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(exist_ok=True)
        
        if not self.comms_file.exists():
            self.comms_file.write_text('{}')
        
        if not self.tone_file.exists():
            self._create_default_tone_library()
    
    def _init_clients(self):
        """Initialize communication clients"""
        # Gmail client initialization happens in gmail_api.py
        pass
    
    def _load_data(self):
        """Load communications history"""
        try:
            with open(self.comms_file, 'r') as f:
                data = json.load(f)
                for comm_id, comm_data in data.items():
                    self.communications[comm_id] = Communication.from_dict(comm_data)
            logger.info(f"Loaded {len(self.communications)} communications")
        except Exception as e:
            logger.error(f"Failed to load communications: {e}")
    
    def _save_communications(self):
        """Save communications to storage"""
        try:
            data = {comm_id: comm.to_dict() for comm_id, comm in self.communications.items()}
            with open(self.comms_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save communications: {e}")
    
    def _create_default_tone_library(self):
        """Create default MystiDNA tone library"""
        tone_library = {
            "mystical": {
                "phrases": [
                    "transcendent", "sacred", "mystical", "divine", "cosmic",
                    "ethereal", "luminous", "enchanted"
                ],
                "style": "poetic and spiritual"
            },
            "empowering": {
                "phrases": [
                    "empower", "unleash", "transform", "elevate", "manifest",
                    "actualize", "forge", "architect"
                ],
                "style": "inspiring and motivational"
            },
            "innovative": {
                "phrases": [
                    "revolutionary", "cutting-edge", "pioneering", "breakthrough",
                    "next-generation", "quantum leap", "paradigm shift"
                ],
                "style": "forward-thinking and technical"
            },
            "friendly": {
                "phrases": [
                    "friend", "partner", "journey together", "community",
                    "warmth", "support", "care"
                ],
                "style": "warm and approachable"
            }
        }
        
        with open(self.tone_file, 'w') as f:
            json.dump(tone_library, f, indent=2)
    
    def _load_tone_library(self):
        """Load MystiDNA tone library"""
        try:
            with open(self.tone_file, 'r') as f:
                self.tone_library = json.load(f)
            logger.info("Loaded MystiDNA tone library")
        except Exception as e:
            logger.error(f"Failed to load tone library: {e}")
    
    def apply_mystidna_tone(self, content: str, tones: List[MystiTone]) -> str:
        """Apply MystiDNA tone transformation to content"""
        transformed = content
        
        # Apply each tone layer
        for tone in tones:
            if tone == MystiTone.MYSTICAL:
                transformed = self._apply_mystical_transform(transformed)
            elif tone == MystiTone.EMPOWERING:
                transformed = self._apply_empowering_transform(transformed)
            elif tone == MystiTone.INNOVATIVE:
                transformed = self._apply_innovative_transform(transformed)
            elif tone == MystiTone.FRIENDLY:
                transformed = self._apply_friendly_transform(transformed)
            elif tone == MystiTone.URGENT:
                transformed = self._apply_urgent_transform(transformed)
        
        return transformed
    
    def _apply_mystical_transform(self, content: str) -> str:
        """Apply mystical tone transformation"""
        # Replace common words with mystical alternatives
        replacements = {
            r'\bhello\b': 'greetings',
            r'\bhi\b': 'blessed greetings',
            r'\bthanks\b': 'gratitude',
            r'\bawesome\b': 'transcendent',
            r'\bgreat\b': 'magnificent',
            r'\bgood\b': 'sacred',
            r'\bstart\b': 'embark',
            r'\bbegin\b': 'initiate',
            r'\bcreate\b': 'manifest',
            r'\bmake\b': 'forge'
        }
        
        result = content
        for pattern, replacement in replacements.items():
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _apply_empowering_transform(self, content: str) -> str:
        """Apply empowering tone transformation"""
        # Add empowering phrases
        phrases = [
            "You have the power to",
            "Together we will",
            "Your vision becomes reality",
            "Unleash your potential"
        ]
        
        # Insert empowering language
        result = content
        if "can" in result:
            result = result.replace("can", "will powerfully")
        if "try" in result:
            result = result.replace("try", "succeed in")
        
        return result
    
    def _apply_innovative_transform(self, content: str) -> str:
        """Apply innovative tone transformation"""
        replacements = {
            r'\bnew\b': 'revolutionary',
            r'\bupdate\b': 'evolution',
            r'\bfeature\b': 'innovation',
            r'\bsystem\b': 'ecosystem',
            r'\btool\b': 'instrument of transformation'
        }
        
        result = content
        for pattern, replacement in replacements.items():
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _apply_friendly_transform(self, content: str) -> str:
        """Apply friendly tone transformation"""
        # Add warmth and personality
        if not content.startswith(("Hey", "Hi", "Hello")):
            content = "Hey there! " + content
        
        # Add friendly closings
        if not any(closing in content for closing in ["Best", "Regards", "Thanks"]):
            content += "\n\nWarmly,"
        
        return content
    
    def _apply_urgent_transform(self, content: str) -> str:
        """Apply urgent tone transformation"""
        # Add urgency markers
        urgent_phrases = [
            "URGENT: ",
            "ACTION REQUIRED: ",
            "TIME SENSITIVE: "
        ]
        
        # Ensure urgency is communicated
        if not any(phrase in content for phrase in urgent_phrases):
            content = "🚨 URGENT: " + content
        
        # Emphasize deadlines
        content = re.sub(r'(\d+\s*days?)', r'**ONLY \1**', content)
        
        return content
    
    def create_email(self, recipient: str, subject: str, 
                    category: Union[str, EmailCategory],
                    template_name: Optional[str] = None,
                    template_vars: Optional[Dict[str, Any]] = None,
                    tone: Optional[List[Union[str, MystiTone]]] = None,
                    schedule_for: Optional[datetime] = None) -> Communication:
        """Create an email communication"""
        # Generate ID
        comm_id = f"comm_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.communications)}"
        
        # Convert types
        if isinstance(category, str):
            category = EmailCategory(category)
        
        # Default tone
        if tone is None:
            tone = [MystiTone.MYSTICAL, MystiTone.FRIENDLY]
        else:
            tone = [MystiTone(t) if isinstance(t, str) else t for t in tone]
        
        # Generate content
        if template_name:
            content = self._render_template(template_name, template_vars or {})
        else:
            content = self._generate_default_content(category, template_vars or {})
        
        # Apply MystiDNA tone
        content = self.apply_mystidna_tone(content, tone)
        subject = self.apply_mystidna_tone(subject, tone)
        
        # Create communication
        communication = Communication(
            id=comm_id,
            type=CommType.EMAIL,
            category=category,
            recipient=recipient,
            subject=subject,
            content=content,
            tone=tone,
            status="scheduled" if schedule_for else "draft",
            scheduled_for=schedule_for
        )
        
        # Store
        self.communications[comm_id] = communication
        self._save_communications()
        
        logger.info(f"Created email: {comm_id} to {recipient}")
        return communication
    
    def _render_template(self, template_name: str, variables: Dict[str, Any]) -> str:
        """Render email template with variables"""
        template_file = self.templates_dir / f"{template_name}.html"
        
        if not template_file.exists():
            logger.warning(f"Template not found: {template_name}")
            return self._generate_default_content(EmailCategory.NOTIFICATION, variables)
        
        try:
            template_content = template_file.read_text()
            template = Template(template_content)
            
            # Add sacred phrases to variables
            variables['sacred_greeting'] = self._get_sacred_phrase('greeting')
            variables['sacred_closing'] = self._get_sacred_phrase('closing')
            
            return template.render(**variables)
        except Exception as e:
            logger.error(f"Failed to render template: {e}")
            return self._generate_default_content(EmailCategory.NOTIFICATION, variables)
    
    def _generate_default_content(self, category: EmailCategory, 
                                 variables: Dict[str, Any]) -> str:
        """Generate default email content"""
        greeting = self._get_sacred_phrase('greeting')
        closing = self._get_sacred_phrase('closing')
        
        if category == EmailCategory.WELCOME:
            content = f"""
{greeting},

Welcome to MystiConnect, where sacred innovation meets digital transformation.

You've taken the first step on an extraordinary journey. Here, we don't just build technology—we manifest digital destinies.

What awaits you:
✨ Revolutionary AI companions
🔮 Sacred development tools
🚀 A community of visionary innovators
💫 The power to shape tomorrow

Your account is now active and ready to channel innovation.

{closing}
The MystiConnect Collective
            """
        
        elif category == EmailCategory.REMINDER:
            content = f"""
{greeting},

This is your sacred reminder: {variables.get('reminder_text', 'Important task awaits')}

The universe aligns when we take action. Your contribution matters.

{closing}
            """
        
        else:
            content = f"""
{greeting},

{variables.get('message', 'We have an update for you.')}

{closing}
            """
        
        return content.strip()
    
    def _get_sacred_phrase(self, phrase_type: str) -> str:
        """Get a random sacred phrase"""
        import random
        phrases = self.sacred_phrases.get(phrase_type, ["Greetings"])
        return random.choice(phrases)
    
    async def send_email(self, comm_id: str) -> bool:
        """Send an email communication"""
        if comm_id not in self.communications:
            logger.error(f"Communication not found: {comm_id}")
            return False
        
        communication = self.communications[comm_id]
        
        try:
            # Import gmail_api when needed
            from integrations.gmail_api import GmailAPI
            gmail = GmailAPI()
            
            # Send email
            success = await gmail.send_email(
                to=communication.recipient,
                subject=communication.subject,
                body=communication.content,
                is_html=True
            )
            
            if success:
                communication.status = "sent"
                communication.sent_at = datetime.now()
                logger.info(f"Email sent: {comm_id}")
            else:
                communication.status = "failed"
                logger.error(f"Failed to send email: {comm_id}")
            
            self._save_communications()
            return success
            
        except ImportError:
            logger.error("Gmail API not available")
            communication.status = "failed"
            self._save_communications()
            return False
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            communication.status = "failed"
            self._save_communications()
            return False
    
    async def process_scheduled_emails(self):
        """Process and send scheduled emails"""
        now = datetime.now()
        
        for communication in self.communications.values():
            if (communication.status == "scheduled" and 
                communication.scheduled_for and 
                communication.scheduled_for <= now):
                
                logger.info(f"Processing scheduled email: {communication.id}")
                await self.send_email(communication.id)
    
    def create_template(self, name: str, content: str, 
                       variables: List[str]) -> bool:
        """Create an email template"""
        template_file = self.templates_dir / f"{name}.html"
        
        try:
            # Add MystiDNA wrapper
            wrapped_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: 'Arial', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 15px;
            padding: 30px;
            max-width: 600px;
            margin: 0 auto;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }}
        .mystical-header {{
            text-align: center;
            color: #764ba2;
            font-size: 24px;
            margin-bottom: 20px;
        }}
        .sacred-symbol {{
            font-size: 30px;
            text-align: center;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="mystical-header">✨ MystiConnect ✨</div>
        {content}
        <div class="sacred-symbol">🔮</div>
    </div>
</body>
</html>
            """
            
            template_file.write_text(wrapped_content)
            
            # Store template metadata
            logger.info(f"Created template: {name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create template: {e}")
            return False
    
    def get_communication_stats(self) -> Dict[str, Any]:
        """Get communication statistics"""
        total = len(self.communications)
        
        # Count by status
        status_counts = {}
        for comm in self.communications.values():
            status_counts[comm.status] = status_counts.get(comm.status, 0) + 1
        
        # Count by category
        category_counts = {}
        for comm in self.communications.values():
            cat = comm.category.value
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        # Recent activity
        recent = [c for c in self.communications.values() 
                 if c.created_at > datetime.now() - timedelta(days=7)]
        
        return {
            'total_communications': total,
            'status_breakdown': status_counts,
            'category_breakdown': category_counts,
            'sent_last_7_days': len([c for c in recent if c.status == "sent"]),
            'scheduled': len([c for c in self.communications.values() 
                            if c.status == "scheduled"]),
            'success_rate': (status_counts.get('sent', 0) / 
                           (status_counts.get('sent', 0) + status_counts.get('failed', 0)) * 100
                           if status_counts.get('sent', 0) + status_counts.get('failed', 0) > 0 else 0)
        }
    
    def generate_tone_report(self, content: str) -> Dict[str, Any]:
        """Analyze content for MystiDNA tone compliance"""
        report = {
            'mystical_score': 0,
            'empowering_score': 0,
            'innovative_score': 0,
            'suggestions': []
        }
        
        # Check for mystical elements
        mystical_words = ['sacred', 'mystical', 'divine', 'cosmic', 'transcendent']
        mystical_count = sum(1 for word in mystical_words if word in content.lower())
        report['mystical_score'] = min(mystical_count * 20, 100)
        
        if report['mystical_score'] < 40:
            report['suggestions'].append("Add more mystical language (sacred, divine, cosmic)")
        
        # Check for empowering elements
        empowering_words = ['empower', 'transform', 'unleash', 'manifest', 'elevate']
        empowering_count = sum(1 for word in empowering_words if word in content.lower())
        report['empowering_score'] = min(empowering_count * 20, 100)
        
        if report['empowering_score'] < 40:
            report['suggestions'].append("Include empowering language (transform, unleash, manifest)")
        
        # Check for innovative elements
        innovative_words = ['revolutionary', 'innovative', 'cutting-edge', 'breakthrough']
        innovative_count = sum(1 for word in innovative_words if word in content.lower())
        report['innovative_score'] = min(innovative_count * 25, 100)
        
        if report['innovative_score'] < 40:
            report['suggestions'].append("Add innovative terminology (revolutionary, breakthrough)")
        
        # Overall score
        report['overall_mystidna_score'] = (
            report['mystical_score'] + 
            report['empowering_score'] + 
            report['innovative_score']
        ) / 3
        
        return report

# Singleton instance
_comms_assistant_instance = None

def get_comms_assistant() -> CommsAssistant:
    """Get the singleton CommsAssistant instance"""
    global _comms_assistant_instance
    if _comms_assistant_instance is None:
        _comms_assistant_instance = CommsAssistant()
    return _comms_assistant_instance

# Test functionality
async def main():
    """Test the communications assistant"""
    assistant = get_comms_assistant()
    
    # Create test email
    email = assistant.create_email(
        recipient="test@mysticonnect.ai",
        subject="Welcome to the Sacred Digital Realm",
        category=EmailCategory.WELCOME,
        tone=[MystiTone.MYSTICAL, MystiTone.EMPOWERING]
    )
    
    print(f"Created email: {email.id}")
    print(f"Subject: {email.subject}")
    print(f"Content preview: {email.content[:200]}...")
    
    # Test tone analysis
    report = assistant.generate_tone_report(email.content)
    print(f"\nTone Analysis:")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    asyncio.run(main()) 