"""
NovaOps Crisis Protocol Engine
Handles emergency response and crisis management procedures
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum, auto
from pathlib import Path
import asyncio
import random

# Add project root to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.llm import LLMProcessor
from utils.logger import setup_logging
from core.brain_integration import NovaOpsBrain
from core.task_manager import TaskManager, TaskPriority

# Configure logging
logger = setup_logging(name='novaops.crisis_protocol')

class CrisisSeverity(Enum):
    """Crisis severity levels"""
    LOW = auto()         # Minimal impact, managed with standard procedures
    MEDIUM = auto()      # Notable impact, requires some resource allocation
    HIGH = auto()        # Serious impact, requires significant resources
    CRITICAL = auto()    # Major impact, requires full response mobilization
    EXISTENTIAL = auto() # Threatens company existence, all-hands emergency

class CrisisStatus(Enum):
    """Status of a crisis event"""
    POTENTIAL = "potential"   # Identified but not confirmed
    ACTIVE = "active"         # Confirmed and being addressed
    CONTAINED = "contained"   # Initial response successful, still monitoring
    RESOLVED = "resolved"     # Fully resolved
    DORMANT = "dormant"       # Temporarily inactive but could return
    MITIGATED = "mitigated"   # Cannot be resolved but impact reduced

class CrisisCategory(Enum):
    """Categories of crises"""
    FINANCIAL = "financial"           # Cash flow issues, investor problems
    TECHNICAL = "technical"           # System outages, data breaches
    LEGAL = "legal"                   # Lawsuits, regulatory actions
    REPUTATION = "reputation"         # PR issues, social media crises
    OPERATIONAL = "operational"       # Supply chain, logistics failures
    PERSONNEL = "personnel"           # Key staff departure, leadership issues
    MARKET = "market"                 # Market crashes, competitor actions
    NATURAL = "natural"               # Natural disasters, weather events
    SECURITY = "security"             # Physical or cyber attacks
    SPIRITUAL = "spiritual"           # Brand/vision alignment crises

@dataclass
class CrisisEvent:
    """Represents a crisis event in the system"""
    id: str
    title: str
    description: str
    category: CrisisCategory
    severity: CrisisSeverity
    status: CrisisStatus
    created_at: datetime
    updated_at: datetime
    detected_by: str
    affected_areas: List[str]
    response_team: List[str] = None
    action_items: List[Dict[str, Any]] = None
    timeline: List[Dict[str, Any]] = None
    resources_allocated: Dict[str, Any] = None
    resolution_summary: Optional[str] = None
    lessons_learned: Optional[List[str]] = None
    related_crisis_ids: List[str] = None

class CrisisProtocolEngine:
    """Core engine for crisis detection, management and resolution"""
    
    def __init__(self):
        """Initialize the Crisis Protocol Engine"""
        self.database_dir = Path("data/crisis")
        self.database_dir.mkdir(exist_ok=True, parents=True)
        
        # Database files
        self.crisis_db_file = self.database_dir / "crisis_events.json"
        self.protocols_file = self.database_dir / "response_protocols.json"
        self.templates_file = self.database_dir / "message_templates.json"
        self.simulations_file = self.database_dir / "crisis_simulations.json"
        
        # Load databases
        self.crisis_events = self._load_crisis_events()
        self.response_protocols = self._load_response_protocols()
        self.message_templates = self._load_message_templates()
        self.crisis_simulations = self._load_simulations()
        
        # Initialize components
        self.llm = LLMProcessor()
        self.brain = NovaOpsBrain()
        self.task_manager = TaskManager()
        
        # Set up monitoring interval
        self.monitor_interval_minutes = 60
        
    def _load_crisis_events(self) -> List[CrisisEvent]:
        """Load crisis events database"""
        if not self.crisis_db_file.exists():
            return []
        
        try:
            with open(self.crisis_db_file, 'r') as f:
                data = json.load(f)
                return [
                    CrisisEvent(
                        id=item["id"],
                        title=item["title"],
                        description=item["description"],
                        category=CrisisCategory(item["category"]),
                        severity=CrisisSeverity[item["severity"]],
                        status=CrisisStatus(item["status"]),
                        created_at=datetime.fromisoformat(item["created_at"]),
                        updated_at=datetime.fromisoformat(item["updated_at"]),
                        detected_by=item["detected_by"],
                        affected_areas=item["affected_areas"],
                        response_team=item.get("response_team", []),
                        action_items=item.get("action_items", []),
                        timeline=item.get("timeline", []),
                        resources_allocated=item.get("resources_allocated", {}),
                        resolution_summary=item.get("resolution_summary"),
                        lessons_learned=item.get("lessons_learned", []),
                        related_crisis_ids=item.get("related_crisis_ids", [])
                    )
                    for item in data
                ]
        except Exception as e:
            logger.error(f"Failed to load crisis events: {str(e)}")
            return []
    
    def _load_response_protocols(self) -> Dict[str, Dict]:
        """Load crisis response protocols"""
        if not self.protocols_file.exists():
            # Create default protocols if none exist
            default_protocols = {
                "financial": {
                    "name": "Financial Crisis Protocol",
                    "steps": [
                        "Immediate cash flow assessment",
                        "Contact investors and key stakeholders",
                        "Implement emergency financial controls",
                        "Prepare financial contingency plan",
                        "Daily financial status meetings"
                    ],
                    "required_roles": ["CFO", "CEO", "Finance Team"],
                    "resources": ["Emergency Fund", "Financial Advisor"],
                    "communication_templates": ["investor_update", "team_financial_update"]
                },
                "technical": {
                    "name": "Technical Crisis Protocol",
                    "steps": [
                        "System diagnostic sweep",
                        "Isolate affected systems",
                        "Deploy redundancy systems",
                        "Implement recovery procedures",
                        "Root cause analysis"
                    ],
                    "required_roles": ["CTO", "DevOps Lead", "Technical Team"],
                    "resources": ["Backup Systems", "Monitoring Tools"],
                    "communication_templates": ["technical_incident", "status_page_update"]
                },
                "reputation": {
                    "name": "Public Relations Crisis Protocol",
                    "steps": [
                        "Assess PR damage scope",
                        "Prepare official statement",
                        "Brief all team members on communication strategy",
                        "Monitor social media and news outlets",
                        "Schedule regular updates"
                    ],
                    "required_roles": ["Communications Lead", "CEO", "Legal Advisor"],
                    "resources": ["Media Monitoring Tools", "PR Templates"],
                    "communication_templates": ["press_release", "social_media_response"]
                },
                # Default fallback protocol for other crisis types
                "default": {
                    "name": "General Crisis Response Protocol",
                    "steps": [
                        "Crisis team assembly",
                        "Situation assessment",
                        "Containment action plan",
                        "Stakeholder communication",
                        "Recovery planning",
                        "Post-crisis review"
                    ],
                    "required_roles": ["Crisis Lead", "CEO", "Communications"],
                    "resources": ["Crisis Handbook", "Communication Tools"],
                    "communication_templates": ["general_update", "team_briefing"]
                }
            }
            
            with open(self.protocols_file, 'w') as f:
                json.dump(default_protocols, f, indent=2)
                
            return default_protocols
        
        try:
            with open(self.protocols_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load response protocols: {str(e)}")
            return {"default": {"name": "Emergency Protocol", "steps": ["Assess situation", "Contact leadership"]}}
    
    def _load_message_templates(self) -> Dict[str, str]:
        """Load crisis communication templates"""
        if not self.templates_file.exists():
            default_templates = {
                "press_release": self._get_default_press_release(),
                "team_update": self._get_default_team_update(),
                "investor_update": self._get_default_investor_update(),
                "customer_notice": self._get_default_customer_notice()
            }
            
            with open(self.templates_file, 'w') as f:
                json.dump(default_templates, f, indent=2)
                
            return default_templates
        
        try:
            with open(self.templates_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load message templates: {str(e)}")
            return {"default": "Crisis update: {crisis_description}. We are addressing this situation and will provide updates."}
    
    def _load_simulations(self) -> List[Dict]:
        """Load crisis simulation scenarios"""
        if not self.simulations_file.exists():
            default_simulations = [
                {
                    "title": "Major Product Outage",
                    "category": "technical",
                    "severity": "HIGH",
                    "description": "Simulation of complete service outage affecting all customers",
                    "timeline_hours": 8,
                    "affected_areas": ["Product", "Customer Support", "Engineering"],
                    "key_metrics": ["Time to Detection", "Time to Resolution", "Customer Impact"]
                },
                {
                    "title": "Cash Flow Emergency",
                    "category": "financial",
                    "severity": "CRITICAL",
                    "description": "Simulation of sudden liquidity crisis requiring immediate action",
                    "timeline_hours": 48,
                    "affected_areas": ["Finance", "Operations", "Leadership"],
                    "key_metrics": ["Time to Secure Funding", "Business Continuity", "Stakeholder Confidence"]
                },
                {
                    "title": "Social Media PR Crisis",
                    "category": "reputation",
                    "severity": "MEDIUM",
                    "description": "Simulation of viral negative content about the company",
                    "timeline_hours": 24,
                    "affected_areas": ["PR", "Social Media", "Executive Team"],
                    "key_metrics": ["Sentiment Recovery", "Response Time", "Message Consistency"]
                }
            ]
            
            with open(self.simulations_file, 'w') as f:
                json.dump(default_simulations, f, indent=2)
                
            return default_simulations
        
        try:
            with open(self.simulations_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load crisis simulations: {str(e)}")
            return []
            
    def _save_crisis_events(self):
        """Save crisis events to database"""
        try:
            data = []
            for crisis in self.crisis_events:
                crisis_dict = {
                    "id": crisis.id,
                    "title": crisis.title,
                    "description": crisis.description,
                    "category": crisis.category.value,
                    "severity": crisis.severity.name,
                    "status": crisis.status.value,
                    "created_at": crisis.created_at.isoformat(),
                    "updated_at": crisis.updated_at.isoformat(),
                    "detected_by": crisis.detected_by,
                    "affected_areas": crisis.affected_areas,
                    "response_team": crisis.response_team,
                    "action_items": crisis.action_items,
                    "timeline": crisis.timeline,
                    "resources_allocated": crisis.resources_allocated,
                    "resolution_summary": crisis.resolution_summary,
                    "lessons_learned": crisis.lessons_learned,
                    "related_crisis_ids": crisis.related_crisis_ids
                }
                data.append(crisis_dict)
                
            with open(self.crisis_db_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save crisis events: {str(e)}")
    
    def _save_response_protocols(self):
        """Save response protocols to database"""
        try:
            with open(self.protocols_file, 'w') as f:
                json.dump(self.response_protocols, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save response protocols: {str(e)}")
    
    def _save_message_templates(self):
        """Save message templates to database"""
        try:
            with open(self.templates_file, 'w') as f:
                json.dump(self.message_templates, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save message templates: {str(e)}")
    
    def _save_simulations(self):
        """Save crisis simulations to database"""
        try:
            with open(self.simulations_file, 'w') as f:
                json.dump(self.crisis_simulations, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save crisis simulations: {str(e)}")
    
    def _get_default_press_release(self) -> str:
        """Return default press release template"""
        return """
FOR IMMEDIATE RELEASE
{current_date}

{company_name} Addresses {crisis_title}

{city}, {state} - {company_name} is currently addressing a {crisis_category} situation involving {crisis_description}.

{company_statement}

"We take this matter very seriously and are implementing our established protocols to address it promptly and effectively," said {spokesperson_name}, {spokesperson_title} at {company_name}. "{response_statement}"

{additional_details}

{company_name} will continue to provide updates as the situation develops. For the most current information, please visit {company_website} or contact {contact_information}.

###

About {company_name}
{company_boilerplate}

Media Contact:
{media_contact_name}
{media_contact_title}
{media_contact_email}
{media_contact_phone}
"""
    
    def _get_default_team_update(self) -> str:
        """Return default team update template"""
        return """
Subject: [TEAM UPDATE] {crisis_title} - Action Plan

Dear Team,

As you may be aware, we are currently addressing a {crisis_severity} {crisis_category} situation: {crisis_title}.

SITUATION OVERVIEW:
{crisis_description}

CURRENT STATUS:
{current_status}

ACTION PLAN:
{action_plan}

YOUR ROLE:
{team_instructions}

COMMUNICATION GUIDELINES:
- All external inquiries should be directed to {communication_lead}
- Please maintain confidentiality regarding internal details
- Use the approved messaging points if you need to discuss this externally

UPDATES:
We will provide regular updates through {update_channel} every {update_frequency}.

If you have questions or need guidance, please reach out to {point_of_contact}.

Thank you for your professionalism and support during this time.

Best regards,
{sender_name}
{sender_title}
"""
    
    def _get_default_investor_update(self) -> str:
        """Return default investor update template"""
        return """
Subject: [CONFIDENTIAL] {company_name} - {crisis_title} Situation Update

Dear Investors,

I'm writing to provide you with a confidential update regarding a {crisis_category} situation that {company_name} is currently addressing.

SITUATION SUMMARY:
{crisis_description}

BUSINESS IMPACT:
{business_impact}

OUR RESPONSE:
{response_actions}

FINANCIAL IMPLICATIONS:
{financial_impact}

TIMELINE & RESOLUTION:
{resolution_timeline}

We remain committed to transparent communication with our investors and will provide regular updates as this situation evolves. A formal investor call is scheduled for {investor_call_date} at {investor_call_time} to discuss this matter in greater detail.

If you have immediate questions, please don't hesitate to contact me directly.

Sincerely,

{sender_name}
{sender_title}
{company_name}
{contact_information}
"""
    
    def _get_default_customer_notice(self) -> str:
        """Return default customer notice template"""
        return """
Subject: Important Notice: {crisis_title}

Dear Valued Customer,

We want to inform you about a {crisis_category} situation that may affect your experience with our services.

WHAT HAPPENED:
{crisis_description}

HOW THIS AFFECTS YOU:
{customer_impact}

WHAT WE'RE DOING:
{company_response}

WHAT YOU SHOULD DO:
{customer_instructions}

We sincerely apologize for any inconvenience this may cause. Our team is working diligently to resolve this matter as quickly as possible.

For updates, please visit {status_page_url} or contact our dedicated support team at {support_contact}.

Thank you for your patience and understanding.

Best regards,
{sender_name}
{sender_title}
{company_name}
"""

    async def create_crisis_event(self, crisis_data: Dict[str, Any]) -> CrisisEvent:
        """
        Create a new crisis event in the system
        
        Args:
            crisis_data: Dictionary with crisis information
            
        Returns:
            The created CrisisEvent object
        """
        # Generate crisis ID
        crisis_id = f"CR{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Set timestamps
        now = datetime.now()
        
        # Create crisis event
        new_crisis = CrisisEvent(
            id=crisis_id,
            title=crisis_data["title"],
            description=crisis_data["description"],
            category=CrisisCategory(crisis_data["category"]),
            severity=CrisisSeverity[crisis_data["severity"]],
            status=CrisisStatus(crisis_data.get("status", "active")),
            created_at=now,
            updated_at=now,
            detected_by=crisis_data.get("detected_by", "system"),
            affected_areas=crisis_data["affected_areas"],
            response_team=crisis_data.get("response_team", []),
            action_items=[],
            timeline=[{"timestamp": now.isoformat(), "event": "Crisis identified", "details": crisis_data["description"]}],
            resources_allocated={},
            resolution_summary=None,
            lessons_learned=[],
            related_crisis_ids=crisis_data.get("related_crisis_ids", [])
        )
        
        # Add to database
        self.crisis_events.append(new_crisis)
        self._save_crisis_events()
        
        # Set up initial response
        await self._initiate_crisis_response(new_crisis)
        
        logger.info(f"Created new crisis event: {crisis_id} - {new_crisis.title}")
        return new_crisis
    
    async def _initiate_crisis_response(self, crisis: CrisisEvent):
        """
        Initialize response for a crisis event
        
        Args:
            crisis: The crisis event to respond to
        """
        logger.info(f"Initiating response for crisis: {crisis.id}")
        
        # Get appropriate protocol
        protocol = self.response_protocols.get(crisis.category.value, self.response_protocols.get("default"))
        
        # Create action items from protocol steps
        for i, step in enumerate(protocol.get("steps", [])):
            action_item = {
                "id": f"{crisis.id}-A{i+1}",
                "description": step,
                "status": "pending",
                "assigned_to": None,
                "created_at": datetime.now().isoformat(),
                "completed_at": None
            }
            crisis.action_items.append(action_item)
            
            # Create task in task manager
            await self.task_manager.create_task(
                title=f"Crisis {crisis.id}: {step}",
                description=f"Crisis response task for '{crisis.title}': {step}",
                priority=TaskPriority.CRITICAL if crisis.severity in [CrisisSeverity.CRITICAL, CrisisSeverity.EXISTENTIAL] else TaskPriority.HIGH,
                due_date=datetime.now() + timedelta(hours=24),
                tags=["crisis", crisis.category.value, crisis.id],
                assignee=None
            )
        
        # Update crisis timeline
        crisis.timeline.append({
            "timestamp": datetime.now().isoformat(),
            "event": "Crisis response initiated",
            "details": f"Response protocol '{protocol['name']}' activated"
        })
        
        # Save updates
        self._save_crisis_events()
    
    async def update_crisis_status(self, crisis_id: str, new_status: str) -> CrisisEvent:
        """
        Update the status of a crisis
        
        Args:
            crisis_id: ID of the crisis
            new_status: New status (active, contained, resolved, etc.)
            
        Returns:
            Updated crisis event
        """
        # Find crisis
        crisis = next((c for c in self.crisis_events if c.id == crisis_id), None)
        if not crisis:
            raise ValueError(f"Crisis not found: {crisis_id}")
        
        # Update status
        old_status = crisis.status
        crisis.status = CrisisStatus(new_status)
        crisis.updated_at = datetime.now()
        
        # Update timeline
        crisis.timeline.append({
            "timestamp": datetime.now().isoformat(),
            "event": "Status update",
            "details": f"Status changed from {old_status.value} to {new_status}"
        })
        
        # Save changes
        self._save_crisis_events()
        
        logger.info(f"Updated crisis {crisis_id} status: {old_status} -> {new_status}")
        return crisis
    
    async def add_crisis_action(self, 
                              crisis_id: str, 
                              action_description: str, 
                              assigned_to: Optional[str] = None) -> Dict[str, Any]:
        """
        Add an action item to a crisis response
        
        Args:
            crisis_id: ID of the crisis
            action_description: Description of the action
            assigned_to: Person assigned to the action
            
        Returns:
            The created action item
        """
        # Find crisis
        crisis = next((c for c in self.crisis_events if c.id == crisis_id), None)
        if not crisis:
            raise ValueError(f"Crisis not found: {crisis_id}")
        
        # Create action item
        action_id = f"{crisis.id}-A{len(crisis.action_items) + 1}"
        action_item = {
            "id": action_id,
            "description": action_description,
            "status": "pending",
            "assigned_to": assigned_to,
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }
        
        # Add to crisis
        crisis.action_items.append(action_item)
        crisis.updated_at = datetime.now()
        
        # Update timeline
        crisis.timeline.append({
            "timestamp": datetime.now().isoformat(),
            "event": "Action item added",
            "details": f"New action: {action_description}" + (f" (Assigned to: {assigned_to})" if assigned_to else "")
        })
        
        # Save changes
        self._save_crisis_events()
        
        # Create task in task manager
        await self.task_manager.create_task(
            title=f"Crisis {crisis.id}: {action_description[:50]}{'...' if len(action_description) > 50 else ''}",
            description=action_description,
            priority=TaskPriority.CRITICAL if crisis.severity in [CrisisSeverity.CRITICAL, CrisisSeverity.EXISTENTIAL] else TaskPriority.HIGH,
            due_date=datetime.now() + timedelta(hours=24),
            tags=["crisis", crisis.category.value, crisis.id],
            assignee=assigned_to
        )
        
        logger.info(f"Added action item {action_id} to crisis {crisis_id}")
        return action_item
    
    async def update_action_status(self, 
                                 crisis_id: str, 
                                 action_id: str, 
                                 status: str,
                                 notes: Optional[str] = None) -> Dict[str, Any]:
        """
        Update the status of a crisis action item
        
        Args:
            crisis_id: ID of the crisis
            action_id: ID of the action item
            status: New status (pending, in-progress, completed, blocked)
            notes: Optional notes about the status update
            
        Returns:
            Updated action item
        """
        # Find crisis
        crisis = next((c for c in self.crisis_events if c.id == crisis_id), None)
        if not crisis:
            raise ValueError(f"Crisis not found: {crisis_id}")
        
        # Find action item
        action_item = next((a for a in crisis.action_items if a["id"] == action_id), None)
        if not action_item:
            raise ValueError(f"Action item not found: {action_id}")
        
        # Update status
        old_status = action_item["status"]
        action_item["status"] = status
        
        # If completed, set completion timestamp
        if status == "completed" and old_status != "completed":
            action_item["completed_at"] = datetime.now().isoformat()
        elif status != "completed" and old_status == "completed":
            action_item["completed_at"] = None
        
        # Update crisis
        crisis.updated_at = datetime.now()
        
        # Update timeline
        timeline_entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "Action status update",
            "details": f"Action {action_id}: {old_status} -> {status}"
        }
        if notes:
            timeline_entry["notes"] = notes
            
        crisis.timeline.append(timeline_entry)
        
        # Save changes
        self._save_crisis_events()
        
        logger.info(f"Updated action {action_id} status: {old_status} -> {status}")
        return action_item
    
    async def generate_crisis_communication(self, 
                                          crisis_id: str, 
                                          template_type: str = "team_update",
                                          custom_data: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate crisis communication based on templates
        
        Args:
            crisis_id: ID of the crisis
            template_type: Type of template to use
            custom_data: Additional data for template
            
        Returns:
            Generated communication text
        """
        # Find crisis
        crisis = next((c for c in self.crisis_events if c.id == crisis_id), None)
        if not crisis:
            raise ValueError(f"Crisis not found: {crisis_id}")
        
        # Get template
        template = self.message_templates.get(template_type)
        if not template:
            logger.warning(f"Template not found: {template_type}, using default")
            template = "Crisis update: {crisis_description}. We are addressing this situation and will provide updates."
        
        # Default data
        data = {
            "crisis_title": crisis.title,
            "crisis_description": crisis.description,
            "crisis_category": crisis.category.value,
            "crisis_severity": crisis.severity.name,
            "current_status": crisis.status.value,
            "company_name": "MystiConnect",
            "current_date": datetime.now().strftime("%B %d, %Y"),
        }
        
        # Add custom data
        if custom_data:
            data.update(custom_data)
        
        # If there's missing data, use AI to fill in reasonable values
        required_fields = []
        for field in self._extract_template_fields(template):
            if field not in data:
                required_fields.append(field)
        
        if required_fields:
            logger.info(f"Using AI to generate missing template fields: {', '.join(required_fields)}")
            generated_data = await self._generate_missing_fields(crisis, template_type, required_fields)
            data.update(generated_data)
        
        # Fill template
        try:
            # Try with format first for simple templates
            message = template.format(**data)
        except (KeyError, ValueError) as e:
            # For any missing keys, replace with placeholders
            logger.warning(f"Error filling template: {str(e)}")
            for field in self._extract_template_fields(template):
                if field not in data:
                    data[field] = f"[{field}]"
            message = template.format(**data)
        
        return message
    
    def _extract_template_fields(self, template: str) -> List[str]:
        """Extract field names from a template string"""
        import re
        fields = []
        # Find all {field_name} patterns
        for match in re.finditer(r'\{([^}]+)\}', template):
            fields.append(match.group(1))
        return fields
    
    async def _generate_missing_fields(self, 
                                     crisis: CrisisEvent, 
                                     template_type: str,
                                     required_fields: List[str]) -> Dict[str, str]:
        """Use AI to generate missing template fields"""
        
        prompt = f"""
        I need to generate content for a {template_type} about a crisis situation.

        Crisis details:
        - Title: {crisis.title}
        - Description: {crisis.description}
        - Category: {crisis.category.value}
        - Severity: {crisis.severity.name}
        - Status: {crisis.status.value}

        Please generate appropriate content for these fields:
        {', '.join([f"- {field}" for field in required_fields])}

        Format your response as JSON with these fields as keys.
        """
        
        try:
            # Generate content using LLM
            response = await self.llm.generate_with_fallback(
                prompt,
                system_prompt="You are an expert crisis communications specialist helping to draft appropriate language for crisis communications. Provide professional, measured responses that balance transparency with protection of company interests."
            )
            
            # Extract JSON from response
            import re
            import json
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            
            if json_match:
                try:
                    generated_data = json.loads(json_match.group(0))
                    # Validate we got what we needed
                    for field in required_fields:
                        if field not in generated_data:
                            generated_data[field] = f"[MISSING: {field}]"
                    return generated_data
                except json.JSONDecodeError:
                    logger.error("Failed to parse JSON from LLM response")
            
            # Fallback: generate simple placeholders
            return {field: f"[GENERATED: {field}]" for field in required_fields}
            
        except Exception as e:
            logger.error(f"Error generating template fields: {str(e)}")
            return {field: f"[ERROR: {field}]" for field in required_fields}
    
    async def resolve_crisis(self, 
                           crisis_id: str, 
                           resolution_summary: str,
                           lessons_learned: List[str] = None) -> CrisisEvent:
        """
        Mark a crisis as resolved with summary and lessons
        
        Args:
            crisis_id: ID of the crisis
            resolution_summary: Summary of how the crisis was resolved
            lessons_learned: List of lessons learned
            
        Returns:
            Updated crisis event
        """
        # Find crisis
        crisis = next((c for c in self.crisis_events if c.id == crisis_id), None)
        if not crisis:
            raise ValueError(f"Crisis not found: {crisis_id}")
        
        # Update crisis
        crisis.status = CrisisStatus.RESOLVED
        crisis.resolution_summary = resolution_summary
        crisis.lessons_learned = lessons_learned or []
        crisis.updated_at = datetime.now()
        
        # Update timeline
        crisis.timeline.append({
            "timestamp": datetime.now().isoformat(),
            "event": "Crisis resolved",
            "details": resolution_summary
        })
        
        # Save changes
        self._save_crisis_events()
        
        logger.info(f"Crisis {crisis_id} resolved: {resolution_summary[:50]}...")
        return crisis
    
    async def monitor_for_potential_crises(self) -> List[Dict[str, Any]]:
        """
        Monitor system for potential crisis signals
        
        Returns:
            List of potential crisis signals detected
        """
        logger.info("Running crisis detection monitoring")
        
        signals = []
        
        # This is where you would integrate with other systems to detect crisis signals
        # For example:
        # - Financial system for cash flow issues
        # - Monitoring for system outages
        # - Social media for reputation issues
        
        # For demonstration, we'll simulate finding potential issues
        
        # Check financial health (simulate)
        try:
            from core.finance_controller import FinanceController
            finance = FinanceController()
            
            # Simulate financial checks
            cash_flow = await finance.get_cash_flow_status()
            if cash_flow.get("status") == "warning":
                signals.append({
                    "source": "finance",
                    "category": "financial",
                    "severity": "MEDIUM",
                    "title": "Cash Flow Warning",
                    "description": cash_flow.get("message", "Cash flow below target threshold"),
                    "affected_areas": ["Finance", "Operations"]
                })
        except Exception as e:
            logger.error(f"Error checking financial health: {str(e)}")
        
        # Check system health (simulate)
        try:
            from core.diagnostics_engine import DiagnosticsEngine
            diagnostics = DiagnosticsEngine()
            
            # Simulate system health check
            system_health = await diagnostics.get_system_health()
            if system_health.get("status") != "healthy":
                signals.append({
                    "source": "diagnostics",
                    "category": "technical",
                    "severity": "HIGH" if system_health.get("status") == "critical" else "MEDIUM",
                    "title": f"System Health: {system_health.get('status').upper()}",
                    "description": system_health.get("message", "System health check failed"),
                    "affected_areas": ["Technical", "Operations"]
                })
        except Exception as e:
            logger.error(f"Error checking system health: {str(e)}")
        
        # Check for brand/reputation issues (simulate)
        try:
            from core.brand_ai import BrandAI
            brand_monitor = BrandAI()
            
            # Simulate brand sentiment check
            brand_health = await brand_monitor.get_brand_sentiment()
            if brand_health.get("sentiment_score", 0) < -0.5:
                signals.append({
                    "source": "brand",
                    "category": "reputation",
                    "severity": "MEDIUM",
                    "title": "Negative Brand Sentiment Detected",
                    "description": f"Brand sentiment score at {brand_health.get('sentiment_score')}: {brand_health.get('summary')}",
                    "affected_areas": ["Marketing", "Communications", "Social Media"]
                })
        except Exception as e:
            logger.error(f"Error checking brand health: {str(e)}")
        
        # Process signals
        for signal in signals:
            await self._process_crisis_signal(signal)
        
        return signals
    
    async def _process_crisis_signal(self, signal: Dict[str, Any]):
        """Process a potential crisis signal"""
        logger.info(f"Processing crisis signal: {signal['title']}")
        
        # Check if similar crisis already exists and is active
        existing_crisis = next((
            c for c in self.crisis_events 
            if c.category.value == signal["category"] 
            and c.title.lower() == signal["title"].lower()
            and c.status != CrisisStatus.RESOLVED
        ), None)
        
        if existing_crisis:
            # Update existing crisis
            existing_crisis.updated_at = datetime.now()
            existing_crisis.timeline.append({
                "timestamp": datetime.now().isoformat(),
                "event": "Signal detected again",
                "details": signal["description"]
            })
            
            # If severity increased, update it
            if CrisisSeverity[signal["severity"]].value > existing_crisis.severity.value:
                old_severity = existing_crisis.severity
                existing_crisis.severity = CrisisSeverity[signal["severity"]]
                
                existing_crisis.timeline.append({
                    "timestamp": datetime.now().isoformat(),
                    "event": "Severity increased",
                    "details": f"Severity changed from {old_severity.name} to {signal['severity']}"
                })
            
            self._save_crisis_events()
            logger.info(f"Updated existing crisis {existing_crisis.id} with new signal")
            
        else:
            # For potential new crises, evaluate if it should be created
            if signal["severity"] in ["HIGH", "CRITICAL", "EXISTENTIAL"]:
                # High severity signals automatically create crisis events
                await self.create_crisis_event({
                    "title": signal["title"],
                    "description": signal["description"],
                    "category": signal["category"],
                    "severity": signal["severity"],
                    "status": "active",
                    "detected_by": signal["source"],
                    "affected_areas": signal["affected_areas"]
                })
                logger.info(f"Created new crisis from high severity signal: {signal['title']}")
            
            else:
                # Lower severity signals create potential crises
                await self.create_crisis_event({
                    "title": signal["title"],
                    "description": signal["description"],
                    "category": signal["category"],
                    "severity": signal["severity"],
                    "status": "potential",
                    "detected_by": signal["source"],
                    "affected_areas": signal["affected_areas"]
                })
                logger.info(f"Created potential crisis from signal: {signal['title']}")
    
    async def run_crisis_simulation(self, scenario_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Run a crisis simulation exercise
        
        Args:
            scenario_id: ID of the scenario to run (None for random)
            
        Returns:
            Simulation results
        """
        # Select scenario
        if scenario_id is not None and 0 <= scenario_id < len(self.crisis_simulations):
            scenario = self.crisis_simulations[scenario_id]
        else:
            # Pick random scenario
            scenario = random.choice(self.crisis_simulations)
        
        logger.info(f"Starting crisis simulation: {scenario['title']}")
        
        # Create simulated crisis event
        sim_crisis = await self.create_crisis_event({
            "title": f"[SIMULATION] {scenario['title']}",
            "description": scenario['description'],
            "category": scenario['category'],
            "severity": scenario['severity'],
            "status": "active",
            "detected_by": "simulation",
            "affected_areas": scenario['affected_areas']
        })
        
        # Record simulation start
        start_time = datetime.now()
        simulation_id = f"SIM{start_time.strftime('%Y%m%d%H%M%S')}"
        
        # Set up simulation tracking
        simulation_data = {
            "id": simulation_id,
            "crisis_id": sim_crisis.id,
            "scenario": scenario,
            "start_time": start_time.isoformat(),
            "end_time": None,
            "metrics": {},
            "completed": False
        }
        
        # In a real implementation, you would simulate the crisis progression
        # For now, let's just simulate a response
        
        # Add some simulated actions
        await self.add_crisis_action(
            sim_crisis.id,
            "Assemble crisis response team",
            assigned_to="Crisis Lead"
        )
        
        await self.add_crisis_action(
            sim_crisis.id,
            "Prepare initial communication for stakeholders",
            assigned_to="Communications Director"
        )
        
        await self.add_crisis_action(
            sim_crisis.id,
            "Implement technical mitigation measures",
            assigned_to="CTO"
        )
        
        # End simulation after some time
        # In real implementation, this would have more sophisticated logic
        end_time = datetime.now()
        resolution_time = (end_time - start_time).total_seconds() / 60  # in minutes
        
        # Resolve the simulated crisis
        await self.resolve_crisis(
            sim_crisis.id,
            "This was a simulated crisis that has now been resolved. The response team successfully implemented the crisis protocol.",
            [
                "Response time needs improvement",
                "Communication templates should be updated",
                "Technical response was effective"
            ]
        )
        
        # Update simulation data
        simulation_data["end_time"] = end_time.isoformat()
        simulation_data["metrics"] = {
            "detection_time": 0,  # immediate in simulation
            "response_time": 5,  # simulated 5 minute response time
            "resolution_time": resolution_time,
            "communication_score": random.randint(70, 95),
            "protocol_adherence": random.randint(80, 100)
        }
        simulation_data["completed"] = True
        
        logger.info(f"Completed crisis simulation: {simulation_id}")
        return simulation_data
    
    async def get_active_crises(self) -> List[CrisisEvent]:
        """
        Get all active crises
        
        Returns:
            List of active crisis events
        """
        return [c for c in self.crisis_events if c.status == CrisisStatus.ACTIVE]
    
    async def get_crisis_report(self, timeframe_days: int = 30) -> str:
        """
        Generate a crisis report for a given timeframe
        
        Args:
            timeframe_days: Number of days to include in report
            
        Returns:
            Markdown formatted report
        """
        cutoff_date = datetime.now() - timedelta(days=timeframe_days)
        
        # Filter crises
        relevant_crises = [
            c for c in self.crisis_events 
            if c.created_at >= cutoff_date or c.updated_at >= cutoff_date
        ]
        
        if not relevant_crises:
            return f"No crisis events recorded in the past {timeframe_days} days."
        
        # Generate report
        report = f"# MystiConnect Crisis Report\n\n"
        report += f"*Period: Last {timeframe_days} days (Generated on {datetime.now().strftime('%Y-%m-%d')})*\n\n"
        
        # Summary statistics
        active_count = sum(1 for c in relevant_crises if c.status == CrisisStatus.ACTIVE)
        resolved_count = sum(1 for c in relevant_crises if c.status == CrisisStatus.RESOLVED)
        contained_count = sum(1 for c in relevant_crises if c.status == CrisisStatus.CONTAINED)
        other_count = len(relevant_crises) - active_count - resolved_count - contained_count
        
        report += "## Summary\n\n"
        report += f"- **Total Events:** {len(relevant_crises)}\n"
        report += f"- **Active:** {active_count}\n"
        report += f"- **Contained:** {contained_count}\n"
        report += f"- **Resolved:** {resolved_count}\n"
        report += f"- **Other Status:** {other_count}\n\n"
        
        # Active crises
        report += "## Active Crises\n\n"
        active_crises = [c for c in relevant_crises if c.status == CrisisStatus.ACTIVE]
        if active_crises:
            report += "| ID | Title | Category | Severity | Created | Updated |\n"
            report += "|-----|-------|----------|----------|---------|--------|\n"
            
            for crisis in sorted(active_crises, key=lambda x: x.severity.value, reverse=True):
                report += f"| {crisis.id} | {crisis.title} | {crisis.category.value} | "
                report += f"{crisis.severity.name} | {crisis.created_at.strftime('%Y-%m-%d')} | "
                report += f"{crisis.updated_at.strftime('%Y-%m-%d')} |\n"
        else:
            report += "*No active crises.*\n\n"
        
        # Recently resolved
        report += "\n## Recently Resolved\n\n"
        resolved_crises = [
            c for c in relevant_crises 
            if c.status == CrisisStatus.RESOLVED and c.updated_at >= cutoff_date
        ]
        
        if resolved_crises:
            report += "| ID | Title | Category | Resolution Date | Duration (days) |\n"
            report += "|-----|-------|----------|-----------------|-----------------|\n"
            
            for crisis in sorted(resolved_crises, key=lambda x: x.updated_at, reverse=True):
                # Calculate duration
                try:
                    # Find resolution date from timeline
                    resolution_entry = next((
                        entry for entry in reversed(crisis.timeline)
                        if "event" in entry and entry["event"] == "Crisis resolved"
                    ), None)
                    
                    if resolution_entry:
                        resolution_date = datetime.fromisoformat(resolution_entry["timestamp"])
                    else:
                        resolution_date = crisis.updated_at
                        
                    duration_days = (resolution_date - crisis.created_at).days
                    
                    report += f"| {crisis.id} | {crisis.title} | {crisis.category.value} | "
                    report += f"{resolution_date.strftime('%Y-%m-%d')} | {duration_days} |\n"
                except Exception as e:
                    logger.error(f"Error calculating crisis duration: {str(e)}")
                    report += f"| {crisis.id} | {crisis.title} | {crisis.category.value} | "
                    report += f"{crisis.updated_at.strftime('%Y-%m-%d')} | - |\n"
        else:
            report += "*No crises resolved in this period.*\n\n"
        
        # Lessons learned
        report += "\n## Key Lessons Learned\n\n"
        all_lessons = []
        for crisis in relevant_crises:
            if crisis.lessons_learned:
                for lesson in crisis.lessons_learned:
                    all_lessons.append(f"- **{crisis.id}:** {lesson}")
                    
        if all_lessons:
            report += "\n".join(all_lessons)
        else:
            report += "*No lessons recorded for this period.*\n\n"
        
        return report
