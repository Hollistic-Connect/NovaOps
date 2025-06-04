"""
NovaOps Legal Tracker - Compliance alerts and entity logs
Tracks all legal requirements and deadlines for the MystiConnect ecosystem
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

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.legal_tracker')

# Compliance types
class ComplianceType(Enum):
    FILING = "filing"
    LICENSE = "license"
    PERMIT = "permit"
    REPORT = "report"
    TAX = "tax"
    REGISTRATION = "registration"
    CERTIFICATION = "certification"
    AUDIT = "audit"
    DISCLOSURE = "disclosure"

# Entity types
class EntityType(Enum):
    LLC = "llc"
    CORPORATION = "corporation"
    PARTNERSHIP = "partnership"
    TRUST = "trust"
    NONPROFIT = "nonprofit"
    INDIVIDUAL = "individual"

# Compliance status
class ComplianceStatus(Enum):
    COMPLIANT = "compliant"
    PENDING = "pending"
    DUE_SOON = "due_soon"
    OVERDUE = "overdue"
    EXPIRED = "expired"
    SUBMITTED = "submitted"
    IN_REVIEW = "in_review"

@dataclass
class ComplianceRequirement:
    """Legal compliance requirement model"""
    id: str
    entity_id: str
    type: ComplianceType
    name: str
    description: str
    due_date: datetime
    frequency: Optional[str] = None  # annual, quarterly, monthly, one-time
    status: ComplianceStatus = ComplianceStatus.PENDING
    last_completed: Optional[datetime] = None
    next_due: Optional[datetime] = None
    responsible_party: Optional[str] = None
    documents: List[str] = None
    metadata: Dict[str, Any] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.documents is None:
            self.documents = []
        if self.metadata is None:
            self.metadata = {}
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['status'] = self.status.value
        data['due_date'] = self.due_date.isoformat()
        if self.last_completed:
            data['last_completed'] = self.last_completed.isoformat()
        if self.next_due:
            data['next_due'] = self.next_due.isoformat()
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ComplianceRequirement':
        """Create from dictionary"""
        data['type'] = ComplianceType(data['type'])
        data['status'] = ComplianceStatus(data['status'])
        data['due_date'] = datetime.fromisoformat(data['due_date'])
        if data.get('last_completed'):
            data['last_completed'] = datetime.fromisoformat(data['last_completed'])
        if data.get('next_due'):
            data['next_due'] = datetime.fromisoformat(data['next_due'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)

@dataclass
class LegalEntity:
    """Legal entity model"""
    id: str
    name: str
    type: EntityType
    formation_date: datetime
    jurisdiction: str
    ein: Optional[str] = None
    state_id: Optional[str] = None
    registered_agent: Optional[str] = None
    address: Optional[Dict[str, str]] = None
    owners: List[Dict[str, Any]] = None
    metadata: Dict[str, Any] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.owners is None:
            self.owners = []
        if self.metadata is None:
            self.metadata = {}
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['formation_date'] = self.formation_date.isoformat()
        data['created_at'] = self.created_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LegalEntity':
        """Create from dictionary"""
        data['type'] = EntityType(data['type'])
        data['formation_date'] = datetime.fromisoformat(data['formation_date'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)

class LegalTracker:
    """Main legal compliance tracking system"""
    
    def __init__(self):
        self.entities: Dict[str, LegalEntity] = {}
        self.requirements: Dict[str, ComplianceRequirement] = {}
        self.supabase_client = None
        
        # Storage
        self.data_dir = Path("data/legal")
        self.entities_file = self.data_dir / "entities.json"
        self.requirements_file = self.data_dir / "requirements.json"
        self.alerts_file = self.data_dir / "alerts.json"
        
        # Alert thresholds
        self.alert_days_before = {
            'annual': 60,
            'quarterly': 30,
            'monthly': 7,
            'one-time': 30
        }
        
        # Initialize
        self._init_storage()
        self._init_clients()
        self._load_data()
        self._setup_default_requirements()
        
        logger.info("LegalTracker initialized")
    
    def _init_storage(self):
        """Initialize storage"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.entities_file, self.requirements_file, self.alerts_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _init_clients(self):
        """Initialize external clients"""
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_ANON_KEY')
            
            if supabase_url and supabase_key:
                from supabase import create_client
                self.supabase_client = create_client(supabase_url, supabase_key)
                logger.info("Supabase client initialized for legal tracking")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase: {e}")
    
    def _load_data(self):
        """Load data from storage"""
        # Load entities
        try:
            with open(self.entities_file, 'r') as f:
                data = json.load(f)
                for entity_id, entity_data in data.items():
                    self.entities[entity_id] = LegalEntity.from_dict(entity_data)
            logger.info(f"Loaded {len(self.entities)} entities")
        except Exception as e:
            logger.error(f"Failed to load entities: {e}")
        
        # Load requirements
        try:
            with open(self.requirements_file, 'r') as f:
                data = json.load(f)
                for req_id, req_data in data.items():
                    self.requirements[req_id] = ComplianceRequirement.from_dict(req_data)
            logger.info(f"Loaded {len(self.requirements)} requirements")
        except Exception as e:
            logger.error(f"Failed to load requirements: {e}")
    
    def _save_entities(self):
        """Save entities to storage"""
        try:
            data = {entity_id: entity.to_dict() for entity_id, entity in self.entities.items()}
            with open(self.entities_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save entities: {e}")
    
    def _save_requirements(self):
        """Save requirements to storage"""
        try:
            data = {req_id: req.to_dict() for req_id, req in self.requirements.items()}
            with open(self.requirements_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save requirements: {e}")
    
    def _setup_default_requirements(self):
        """Setup default compliance requirements"""
        # This would be customized based on entity type and jurisdiction
        pass
    
    def create_entity(self, name: str, type: Union[str, EntityType],
                     formation_date: Union[str, datetime],
                     jurisdiction: str,
                     ein: Optional[str] = None,
                     state_id: Optional[str] = None,
                     registered_agent: Optional[str] = None,
                     address: Optional[Dict[str, str]] = None,
                     owners: Optional[List[Dict[str, Any]]] = None) -> LegalEntity:
        """Create a new legal entity"""
        # Generate ID
        entity_id = f"entity_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.entities)}"
        
        # Convert types
        if isinstance(type, str):
            type = EntityType(type)
        if isinstance(formation_date, str):
            formation_date = datetime.fromisoformat(formation_date)
        
        # Create entity
        entity = LegalEntity(
            id=entity_id,
            name=name,
            type=type,
            formation_date=formation_date,
            jurisdiction=jurisdiction,
            ein=ein,
            state_id=state_id,
            registered_agent=registered_agent,
            address=address,
            owners=owners or []
        )
        
        # Store and save
        self.entities[entity_id] = entity
        self._save_entities()
        
        # Setup default requirements based on entity type
        self._create_default_requirements(entity)
        
        logger.info(f"Created entity: {entity_id} - {name}")
        return entity
    
    def _create_default_requirements(self, entity: LegalEntity):
        """Create default compliance requirements for an entity"""
        defaults = []
        
        if entity.type == EntityType.LLC:
            # LLC requirements
            defaults.extend([
                {
                    'type': ComplianceType.FILING,
                    'name': 'Annual Report',
                    'description': f'Annual report filing for {entity.jurisdiction}',
                    'frequency': 'annual',
                    'due_days': 365
                },
                {
                    'type': ComplianceType.TAX,
                    'name': 'Form 1065 - Partnership Return',
                    'description': 'Annual partnership tax return',
                    'frequency': 'annual',
                    'due_days': 365
                },
                {
                    'type': ComplianceType.LICENSE,
                    'name': 'Business License Renewal',
                    'description': 'Local business license renewal',
                    'frequency': 'annual',
                    'due_days': 365
                }
            ])
        
        # Create requirements
        for default in defaults:
            due_date = entity.formation_date + timedelta(days=default['due_days'])
            self.create_requirement(
                entity_id=entity.id,
                type=default['type'],
                name=default['name'],
                description=default['description'],
                due_date=due_date,
                frequency=default['frequency']
            )
    
    def create_requirement(self, entity_id: str, 
                          type: Union[str, ComplianceType],
                          name: str,
                          description: str,
                          due_date: Union[str, datetime],
                          frequency: Optional[str] = None,
                          responsible_party: Optional[str] = None) -> ComplianceRequirement:
        """Create a new compliance requirement"""
        # Validate entity
        if entity_id not in self.entities:
            raise ValueError(f"Entity not found: {entity_id}")
        
        # Generate ID
        req_id = f"req_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.requirements)}"
        
        # Convert types
        if isinstance(type, str):
            type = ComplianceType(type)
        if isinstance(due_date, str):
            due_date = datetime.fromisoformat(due_date)
        
        # Determine status
        status = self._calculate_status(due_date)
        
        # Create requirement
        requirement = ComplianceRequirement(
            id=req_id,
            entity_id=entity_id,
            type=type,
            name=name,
            description=description,
            due_date=due_date,
            frequency=frequency,
            status=status,
            responsible_party=responsible_party
        )
        
        # Store and save
        self.requirements[req_id] = requirement
        self._save_requirements()
        
        # Sync to Supabase
        if self.supabase_client:
            self._sync_requirement_to_supabase(requirement)
        
        logger.info(f"Created requirement: {req_id} - {name}")
        return requirement
    
    def _calculate_status(self, due_date: datetime) -> ComplianceStatus:
        """Calculate compliance status based on due date"""
        now = datetime.now()
        days_until_due = (due_date - now).days
        
        if days_until_due < 0:
            return ComplianceStatus.OVERDUE
        elif days_until_due <= 30:
            return ComplianceStatus.DUE_SOON
        else:
            return ComplianceStatus.PENDING
    
    def _sync_requirement_to_supabase(self, requirement: ComplianceRequirement):
        """Sync requirement to Supabase"""
        try:
            req_data = requirement.to_dict()
            self.supabase_client.table('compliance_requirements').insert(req_data).execute()
        except Exception as e:
            logger.error(f"Failed to sync requirement to Supabase: {e}")
    
    def complete_requirement(self, req_id: str, 
                           completion_date: Optional[datetime] = None,
                           documents: Optional[List[str]] = None) -> ComplianceRequirement:
        """Mark a requirement as completed"""
        if req_id not in self.requirements:
            raise ValueError(f"Requirement not found: {req_id}")
        
        requirement = self.requirements[req_id]
        requirement.status = ComplianceStatus.COMPLIANT
        requirement.last_completed = completion_date or datetime.now()
        
        # Add documents
        if documents:
            requirement.documents.extend(documents)
        
        # Calculate next due date if recurring
        if requirement.frequency:
            requirement.next_due = self._calculate_next_due(
                requirement.last_completed,
                requirement.frequency
            )
            requirement.due_date = requirement.next_due
            requirement.status = self._calculate_status(requirement.next_due)
        
        requirement.updated_at = datetime.now()
        
        # Save
        self._save_requirements()
        
        logger.info(f"Completed requirement: {req_id}")
        return requirement
    
    def _calculate_next_due(self, from_date: datetime, frequency: str) -> datetime:
        """Calculate next due date based on frequency"""
        if frequency == 'annual':
            return from_date + timedelta(days=365)
        elif frequency == 'quarterly':
            return from_date + timedelta(days=90)
        elif frequency == 'monthly':
            return from_date + timedelta(days=30)
        else:
            return from_date
    
    def get_upcoming_requirements(self, days: int = 60) -> List[ComplianceRequirement]:
        """Get requirements due within specified days"""
        threshold = datetime.now() + timedelta(days=days)
        upcoming = []
        
        for requirement in self.requirements.values():
            if requirement.due_date <= threshold and requirement.status != ComplianceStatus.COMPLIANT:
                upcoming.append(requirement)
        
        # Sort by due date
        upcoming.sort(key=lambda r: r.due_date)
        return upcoming
    
    def get_overdue_requirements(self) -> List[ComplianceRequirement]:
        """Get all overdue requirements"""
        return [r for r in self.requirements.values() 
                if r.status == ComplianceStatus.OVERDUE]
    
    def get_entity_requirements(self, entity_id: str) -> List[ComplianceRequirement]:
        """Get all requirements for an entity"""
        return [r for r in self.requirements.values() 
                if r.entity_id == entity_id]
    
    def check_compliance_status(self) -> Dict[str, Any]:
        """Check overall compliance status"""
        total_requirements = len(self.requirements)
        
        # Count by status
        status_counts = {}
        for status in ComplianceStatus:
            count = len([r for r in self.requirements.values() if r.status == status])
            status_counts[status.value] = count
        
        # Calculate compliance rate
        compliant = status_counts.get(ComplianceStatus.COMPLIANT.value, 0)
        compliance_rate = (compliant / total_requirements * 100) if total_requirements > 0 else 0
        
        return {
            'total_requirements': total_requirements,
            'status_breakdown': status_counts,
            'compliance_rate': compliance_rate,
            'overdue_count': status_counts.get(ComplianceStatus.OVERDUE.value, 0),
            'due_soon_count': status_counts.get(ComplianceStatus.DUE_SOON.value, 0)
        }
    
    def generate_compliance_alerts(self) -> List[Dict[str, Any]]:
        """Generate compliance alerts"""
        alerts = []
        
        # Check each requirement
        for requirement in self.requirements.values():
            days_until_due = (requirement.due_date - datetime.now()).days
            
            # Determine alert threshold
            threshold = self.alert_days_before.get(requirement.frequency or 'one-time', 30)
            
            # Create alerts
            if requirement.status == ComplianceStatus.OVERDUE:
                alerts.append({
                    'id': f"alert_{requirement.id}",
                    'severity': 'critical',
                    'requirement_id': requirement.id,
                    'entity_id': requirement.entity_id,
                    'entity_name': self.entities.get(requirement.entity_id, {}).name,
                    'requirement_name': requirement.name,
                    'message': f"OVERDUE: {requirement.name} was due on {requirement.due_date.strftime('%Y-%m-%d')}",
                    'days_overdue': abs(days_until_due),
                    'created_at': datetime.now().isoformat()
                })
            elif days_until_due <= threshold and days_until_due > 0:
                alerts.append({
                    'id': f"alert_{requirement.id}",
                    'severity': 'warning',
                    'requirement_id': requirement.id,
                    'entity_id': requirement.entity_id,
                    'entity_name': self.entities.get(requirement.entity_id, {}).name,
                    'requirement_name': requirement.name,
                    'message': f"DUE SOON: {requirement.name} due in {days_until_due} days",
                    'days_until_due': days_until_due,
                    'created_at': datetime.now().isoformat()
                })
        
        # Save alerts
        try:
            with open(self.alerts_file, 'w') as f:
                json.dump(alerts, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save alerts: {e}")
        
        return alerts
    
    def generate_compliance_report(self, entity_id: Optional[str] = None) -> Dict[str, Any]:
        """Generate comprehensive compliance report"""
        if entity_id:
            # Report for specific entity
            entity = self.entities.get(entity_id)
            if not entity:
                raise ValueError(f"Entity not found: {entity_id}")
            
            requirements = self.get_entity_requirements(entity_id)
            
            # Calculate entity compliance
            compliant = len([r for r in requirements if r.status == ComplianceStatus.COMPLIANT])
            compliance_rate = (compliant / len(requirements) * 100) if requirements else 0
            
            return {
                'entity': entity.to_dict(),
                'requirements': [r.to_dict() for r in requirements],
                'compliance_rate': compliance_rate,
                'compliant_count': compliant,
                'overdue_count': len([r for r in requirements if r.status == ComplianceStatus.OVERDUE]),
                'due_soon_count': len([r for r in requirements if r.status == ComplianceStatus.DUE_SOON]),
                'generated_at': datetime.now().isoformat()
            }
        else:
            # Overall report
            status = self.check_compliance_status()
            alerts = self.generate_compliance_alerts()
            
            # Entity summaries
            entity_summaries = []
            for entity in self.entities.values():
                entity_reqs = self.get_entity_requirements(entity.id)
                compliant = len([r for r in entity_reqs if r.status == ComplianceStatus.COMPLIANT])
                
                entity_summaries.append({
                    'entity_id': entity.id,
                    'entity_name': entity.name,
                    'entity_type': entity.type.value,
                    'total_requirements': len(entity_reqs),
                    'compliant': compliant,
                    'compliance_rate': (compliant / len(entity_reqs) * 100) if entity_reqs else 0
                })
            
            return {
                'overall_status': status,
                'entity_summaries': entity_summaries,
                'active_alerts': alerts,
                'upcoming_requirements': [r.to_dict() for r in self.get_upcoming_requirements()],
                'generated_at': datetime.now().isoformat()
            }
    
    async def run_compliance_check(self):
        """Run automated compliance check"""
        logger.info("Running compliance check...")
        
        # Update all requirement statuses
        for requirement in self.requirements.values():
            old_status = requirement.status
            requirement.status = self._calculate_status(requirement.due_date)
            
            if old_status != requirement.status:
                logger.info(f"Status changed for {requirement.name}: {old_status.value} -> {requirement.status.value}")
        
        # Save updates
        self._save_requirements()
        
        # Generate alerts
        alerts = self.generate_compliance_alerts()
        logger.info(f"Generated {len(alerts)} compliance alerts")
        
        # Send notifications if needed
        critical_alerts = [a for a in alerts if a['severity'] == 'critical']
        if critical_alerts:
            logger.warning(f"{len(critical_alerts)} CRITICAL compliance issues require immediate attention!")

# Singleton instance
_legal_tracker_instance = None

def get_legal_tracker() -> LegalTracker:
    """Get the singleton LegalTracker instance"""
    global _legal_tracker_instance
    if _legal_tracker_instance is None:
        _legal_tracker_instance = LegalTracker()
    return _legal_tracker_instance

# Test functionality
async def main():
    """Test the legal tracker"""
    tracker = get_legal_tracker()
    
    # Create test entity
    entity = tracker.create_entity(
        name="MystiConnect LLC",
        type=EntityType.LLC,
        formation_date=datetime.now() - timedelta(days=180),
        jurisdiction="Delaware",
        ein="XX-XXXXXXX"
    )
    
    # Create test requirement
    requirement = tracker.create_requirement(
        entity_id=entity.id,
        type=ComplianceType.FILING,
        name="Test Annual Report",
        description="Annual report filing test",
        due_date=datetime.now() + timedelta(days=45),
        frequency="annual"
    )
    
    # Run compliance check
    await tracker.run_compliance_check()
    
    # Generate report
    report = tracker.generate_compliance_report()
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    asyncio.run(main()) 