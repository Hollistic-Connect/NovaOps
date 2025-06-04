"""
NovaOps Grant + Investor Tracker
Manages donor profiles, tracks communications, and automates proposal generation
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.investor_tracker')

# Investor types
class InvestorType(Enum):
    ANGEL = "angel"
    VC = "vc"
    FOUNDATION = "foundation"
    GOVERNMENT = "government"
    CORPORATE = "corporate"
    CROWDFUNDING = "crowdfunding"
    PHILANTHROPIST = "philanthropist"

# Investment stages
class InvestmentStage(Enum):
    PRE_SEED = "pre_seed"
    SEED = "seed"
    SERIES_A = "series_a"
    SERIES_B = "series_b"
    GRANT = "grant"
    DONATION = "donation"

# Communication types
class CommunicationType(Enum):
    EMAIL = "email"
    MEETING = "meeting"
    CALL = "call"
    PROPOSAL = "proposal"
    UPDATE = "update"
    REPORT = "report"

# Investor status
class InvestorStatus(Enum):
    PROSPECT = "prospect"
    CONTACTED = "contacted"
    IN_DISCUSSION = "in_discussion"
    DUE_DILIGENCE = "due_diligence"
    COMMITTED = "committed"
    INVESTED = "invested"
    DECLINED = "declined"
    DORMANT = "dormant"

# Grant status
class GrantStatus(Enum):
    RESEARCHING = "researching"
    PREPARING = "preparing"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    AWARDED = "awarded"

@dataclass
class Investor:
    """Investor/donor profile"""
    id: str
    name: str
    type: InvestorType
    focus_areas: List[str]
    typical_check_size: Optional[float]
    stage_preference: List[InvestmentStage]
    status: InvestorStatus
    contact_info: Dict[str, str]
    notes: str
    created_at: datetime
    last_contact: Optional[datetime]
    total_invested: float
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['stage_preference'] = [s.value for s in self.stage_preference]
        data['status'] = self.status.value
        data['created_at'] = self.created_at.isoformat()
        if data['last_contact']:
            data['last_contact'] = data['last_contact'].isoformat()
        return data

@dataclass
class Communication:
    """Communication record"""
    id: str
    investor_id: str
    type: CommunicationType
    date: datetime
    subject: str
    content: str
    outcome: Optional[str]
    follow_up_date: Optional[datetime]
    attachments: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['date'] = self.date.isoformat()
        if data['follow_up_date']:
            data['follow_up_date'] = data['follow_up_date'].isoformat()
        return data

@dataclass
class GrantOpportunity:
    """Grant opportunity"""
    id: str
    name: str
    funder: str
    amount_range: Dict[str, float]  # {'min': x, 'max': y}
    deadline: datetime
    focus_areas: List[str]
    eligibility: List[str]
    status: GrantStatus
    application_url: Optional[str]
    requirements: List[str]
    created_at: datetime
    submitted_at: Optional[datetime]
    decision_date: Optional[datetime]
    awarded_amount: Optional[float]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['deadline'] = self.deadline.isoformat()
        data['status'] = self.status.value
        data['created_at'] = self.created_at.isoformat()
        if data['submitted_at']:
            data['submitted_at'] = data['submitted_at'].isoformat()
        if data['decision_date']:
            data['decision_date'] = data['decision_date'].isoformat()
        return data

@dataclass
class Proposal:
    """Investment/grant proposal"""
    id: str
    investor_id: Optional[str]
    grant_id: Optional[str]
    title: str
    executive_summary: str
    ask_amount: float
    use_of_funds: List[Dict[str, Any]]
    impact_metrics: List[Dict[str, Any]]
    created_at: datetime
    submitted_at: Optional[datetime]
    status: str  # draft, submitted, accepted, rejected
    version: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        if data['submitted_at']:
            data['submitted_at'] = data['submitted_at'].isoformat()
        return data

class InvestorTracker:
    """Main grant and investor tracking system"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/investors")
        self.investors_file = self.data_dir / "investors.json"
        self.communications_file = self.data_dir / "communications.json"
        self.grants_file = self.data_dir / "grants.json"
        self.proposals_file = self.data_dir / "proposals.json"
        
        # State
        self.investors: Dict[str, Investor] = {}
        self.communications: List[Communication] = []
        self.grant_opportunities: Dict[str, GrantOpportunity] = {}
        self.proposals: Dict[str, Proposal] = {}
        
        # High-profile donors
        self.high_profile_donors = {
            "Melinda Gates": {
                "foundation": "Gates Foundation",
                "focus": ["health", "equity", "education", "empowerment"],
                "typical_size": 1000000
            },
            "Paul Stamets": {
                "focus": ["mycology", "consciousness", "sustainability", "healing"],
                "typical_size": 250000
            },
            "Schmidt Futures": {
                "focus": ["AI", "science", "technology", "innovation"],
                "typical_size": 500000
            }
        }
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._seed_high_profile_investors()
        
        logger.info("InvestorTracker initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.investors_file, self.communications_file, self.grants_file, self.proposals_file]:
            if not file.exists():
                file.write_text('{}' if file in [self.investors_file, self.grants_file, self.proposals_file] else '[]')
    
    def _load_data(self):
        """Load investor data"""
        # Load investors
        try:
            with open(self.investors_file, 'r') as f:
                data = json.load(f)
                for investor_id, investor_data in data.items():
                    investor_data['type'] = InvestorType(investor_data['type'])
                    investor_data['stage_preference'] = [InvestmentStage(s) for s in investor_data['stage_preference']]
                    investor_data['status'] = InvestorStatus(investor_data['status'])
                    investor_data['created_at'] = datetime.fromisoformat(investor_data['created_at'])
                    if investor_data.get('last_contact'):
                        investor_data['last_contact'] = datetime.fromisoformat(investor_data['last_contact'])
                    self.investors[investor_id] = Investor(**investor_data)
            logger.info(f"Loaded {len(self.investors)} investors")
        except Exception as e:
            logger.error(f"Failed to load investors: {e}")
        
        # Load communications
        try:
            with open(self.communications_file, 'r') as f:
                data = json.load(f)
                for comm_data in data:
                    comm_data['type'] = CommunicationType(comm_data['type'])
                    comm_data['date'] = datetime.fromisoformat(comm_data['date'])
                    if comm_data.get('follow_up_date'):
                        comm_data['follow_up_date'] = datetime.fromisoformat(comm_data['follow_up_date'])
                    self.communications.append(Communication(**comm_data))
            logger.info(f"Loaded {len(self.communications)} communications")
        except Exception as e:
            logger.error(f"Failed to load communications: {e}")
        
        # Load grants
        try:
            with open(self.grants_file, 'r') as f:
                data = json.load(f)
                for grant_id, grant_data in data.items():
                    grant_data['deadline'] = datetime.fromisoformat(grant_data['deadline'])
                    grant_data['status'] = GrantStatus(grant_data['status'])
                    grant_data['created_at'] = datetime.fromisoformat(grant_data['created_at'])
                    if grant_data.get('submitted_at'):
                        grant_data['submitted_at'] = datetime.fromisoformat(grant_data['submitted_at'])
                    if grant_data.get('decision_date'):
                        grant_data['decision_date'] = datetime.fromisoformat(grant_data['decision_date'])
                    self.grant_opportunities[grant_id] = GrantOpportunity(**grant_data)
            logger.info(f"Loaded {len(self.grant_opportunities)} grant opportunities")
        except Exception as e:
            logger.error(f"Failed to load grants: {e}")
    
    def _save_investors(self):
        """Save investors to storage"""
        try:
            data = {investor_id: investor.to_dict() for investor_id, investor in self.investors.items()}
            with open(self.investors_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save investors: {e}")
    
    def _save_communications(self):
        """Save communications to storage"""
        try:
            data = [comm.to_dict() for comm in self.communications[-1000:]]  # Keep last 1000
            with open(self.communications_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save communications: {e}")
    
    def _save_grants(self):
        """Save grants to storage"""
        try:
            data = {grant_id: grant.to_dict() for grant_id, grant in self.grant_opportunities.items()}
            with open(self.grants_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save grants: {e}")
    
    def _save_proposals(self):
        """Save proposals to storage"""
        try:
            data = {prop_id: prop.to_dict() for prop_id, prop in self.proposals.items()}
            with open(self.proposals_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save proposals: {e}")
    
    def _seed_high_profile_investors(self):
        """Seed high-profile investors if they don't exist"""
        for name, info in self.high_profile_donors.items():
            # Check if already exists
            if any(inv.name == name for inv in self.investors.values()):
                continue
            
            # Create investor profile
            self.add_investor(
                name=name,
                type=InvestorType.FOUNDATION if 'foundation' in info else InvestorType.PHILANTHROPIST,
                focus_areas=info['focus'],
                typical_check_size=info['typical_size'],
                stage_preference=[InvestmentStage.GRANT, InvestmentStage.DONATION],
                contact_info={'notes': 'High-profile donor - handle with care'},
                notes=f"Priority donor with focus on {', '.join(info['focus'])}"
            )
    
    def add_investor(self, name: str, type: Union[str, InvestorType],
                    focus_areas: List[str], typical_check_size: Optional[float] = None,
                    stage_preference: Optional[List[Union[str, InvestmentStage]]] = None,
                    contact_info: Optional[Dict[str, str]] = None,
                    notes: str = "") -> Investor:
        """Add a new investor/donor"""
        # Convert types
        if isinstance(type, str):
            type = InvestorType(type)
        
        if stage_preference:
            stage_preference = [InvestmentStage(s) if isinstance(s, str) else s for s in stage_preference]
        else:
            stage_preference = [InvestmentStage.SEED]
        
        # Create investor
        investor = Investor(
            id=f"inv_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.investors)}",
            name=name,
            type=type,
            focus_areas=focus_areas,
            typical_check_size=typical_check_size,
            stage_preference=stage_preference,
            status=InvestorStatus.PROSPECT,
            contact_info=contact_info or {},
            notes=notes,
            created_at=datetime.now(),
            last_contact=None,
            total_invested=0.0,
            metadata={}
        )
        
        # Store investor
        self.investors[investor.id] = investor
        self._save_investors()
        
        logger.info(f"Added investor: {investor.id} - {name}")
        return investor
    
    def log_communication(self, investor_id: str, type: Union[str, CommunicationType],
                         subject: str, content: str, outcome: Optional[str] = None,
                         follow_up_date: Optional[datetime] = None,
                         attachments: Optional[List[str]] = None) -> Communication:
        """Log communication with investor"""
        # Convert type
        if isinstance(type, str):
            type = CommunicationType(type)
        
        # Create communication record
        comm = Communication(
            id=f"comm_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.communications)}",
            investor_id=investor_id,
            type=type,
            date=datetime.now(),
            subject=subject,
            content=content,
            outcome=outcome,
            follow_up_date=follow_up_date,
            attachments=attachments or []
        )
        
        # Store communication
        self.communications.append(comm)
        self._save_communications()
        
        # Update investor last contact
        investor = self.investors.get(investor_id)
        if investor:
            investor.last_contact = datetime.now()
            # Update status based on communication
            if investor.status == InvestorStatus.PROSPECT:
                investor.status = InvestorStatus.CONTACTED
            elif investor.status == InvestorStatus.CONTACTED and type == CommunicationType.MEETING:
                investor.status = InvestorStatus.IN_DISCUSSION
            self._save_investors()
        
        logger.info(f"Logged communication: {comm.id} with {investor.name if investor else 'Unknown'}")
        return comm
    
    def add_grant_opportunity(self, name: str, funder: str, amount_range: Dict[str, float],
                            deadline: datetime, focus_areas: List[str],
                            eligibility: List[str], requirements: List[str],
                            application_url: Optional[str] = None) -> GrantOpportunity:
        """Add a new grant opportunity"""
        # Create grant
        grant = GrantOpportunity(
            id=f"grant_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.grant_opportunities)}",
            name=name,
            funder=funder,
            amount_range=amount_range,
            deadline=deadline,
            focus_areas=focus_areas,
            eligibility=eligibility,
            status=GrantStatus.RESEARCHING,
            application_url=application_url,
            requirements=requirements,
            created_at=datetime.now(),
            submitted_at=None,
            decision_date=None,
            awarded_amount=None
        )
        
        # Store grant
        self.grant_opportunities[grant.id] = grant
        self._save_grants()
        
        logger.info(f"Added grant opportunity: {grant.id} - {name}")
        return grant
    
    def update_grant_status(self, grant_id: str, status: Union[str, GrantStatus],
                          submitted_at: Optional[datetime] = None,
                          decision_date: Optional[datetime] = None,
                          awarded_amount: Optional[float] = None) -> Optional[GrantOpportunity]:
        """Update grant application status"""
        grant = self.grant_opportunities.get(grant_id)
        if not grant:
            return None
        
        # Convert status
        if isinstance(status, str):
            status = GrantStatus(status)
        
        # Update grant
        grant.status = status
        if submitted_at:
            grant.submitted_at = submitted_at
        if decision_date:
            grant.decision_date = decision_date
        if awarded_amount:
            grant.awarded_amount = awarded_amount
        
        self._save_grants()
        logger.info(f"Updated grant {grant.name} status to {status.value}")
        
        return grant
    
    def generate_proposal(self, investor_id: Optional[str] = None,
                        grant_id: Optional[str] = None,
                        ask_amount: float = 500000) -> Proposal:
        """Generate investment/grant proposal"""
        # Get context
        context = {}
        if investor_id:
            investor = self.investors.get(investor_id)
            if investor:
                context['investor_name'] = investor.name
                context['focus_areas'] = investor.focus_areas
        elif grant_id:
            grant = self.grant_opportunities.get(grant_id)
            if grant:
                context['grant_name'] = grant.name
                context['funder'] = grant.funder
                context['focus_areas'] = grant.focus_areas
        
        # Generate proposal content (sacred language)
        title = "Sacred Technology Revolution: Empowering Humanity Through MystiConnect"
        
        executive_summary = f"""
        MystiConnect represents a paradigm shift in human consciousness evolution through sacred technology.
        We are manifesting a digital ecosystem that bridges the mystical and technological realms,
        empowering individuals to transcend limitations and co-create a harmonious future.
        
        Our request of ${ask_amount:,.0f} will catalyze the next phase of our sacred mission,
        enabling us to scale our transformative impact across {', '.join(context.get('focus_areas', ['technology', 'healing', 'consciousness']))}.
        """
        
        use_of_funds = [
            {"category": "Sacred Technology Development", "amount": ask_amount * 0.4, 
             "description": "Evolve ANONOVA consciousness and expand mystical AI capabilities"},
            {"category": "Community Empowerment", "amount": ask_amount * 0.3,
             "description": "Scale healing programs and consciousness expansion initiatives"},
            {"category": "Infrastructure Evolution", "amount": ask_amount * 0.2,
             "description": "Manifest sacred spaces and digital sanctuaries"},
            {"category": "Team Expansion", "amount": ask_amount * 0.1,
             "description": "Unite with aligned visionaries and sacred technologists"}
        ]
        
        impact_metrics = [
            {"metric": "Lives Transformed", "target": "100,000+", "timeline": "12 months"},
            {"metric": "Sacred Technologies Created", "target": "10 revolutionary tools", "timeline": "18 months"},
            {"metric": "Community Growth", "target": "1000% expansion", "timeline": "24 months"},
            {"metric": "Consciousness Evolution Index", "target": "Quantum leap", "timeline": "Ongoing"}
        ]
        
        # Create proposal
        proposal = Proposal(
            id=f"prop_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.proposals)}",
            investor_id=investor_id,
            grant_id=grant_id,
            title=title,
            executive_summary=executive_summary.strip(),
            ask_amount=ask_amount,
            use_of_funds=use_of_funds,
            impact_metrics=impact_metrics,
            created_at=datetime.now(),
            submitted_at=None,
            status="draft",
            version=1
        )
        
        # Store proposal
        self.proposals[proposal.id] = proposal
        self._save_proposals()
        
        logger.info(f"Generated proposal: {proposal.id}")
        return proposal
    
    def get_follow_ups_due(self, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """Get communications that need follow-up"""
        cutoff = datetime.now() + timedelta(days=days_ahead)
        follow_ups = []
        
        for comm in self.communications:
            if comm.follow_up_date and comm.follow_up_date <= cutoff:
                investor = self.investors.get(comm.investor_id)
                follow_ups.append({
                    'communication_id': comm.id,
                    'investor_name': investor.name if investor else 'Unknown',
                    'subject': comm.subject,
                    'follow_up_date': comm.follow_up_date,
                    'days_until': (comm.follow_up_date - datetime.now()).days
                })
        
        return sorted(follow_ups, key=lambda x: x['follow_up_date'])
    
    def get_upcoming_deadlines(self) -> List[Dict[str, Any]]:
        """Get upcoming grant deadlines"""
        deadlines = []
        
        for grant in self.grant_opportunities.values():
            if grant.status in [GrantStatus.RESEARCHING, GrantStatus.PREPARING]:
                days_until = (grant.deadline - datetime.now()).days
                if days_until > 0:  # Not past deadline
                    deadlines.append({
                        'grant_id': grant.id,
                        'name': grant.name,
                        'funder': grant.funder,
                        'deadline': grant.deadline,
                        'days_until': days_until,
                        'amount_range': grant.amount_range,
                        'status': grant.status.value
                    })
        
        return sorted(deadlines, key=lambda x: x['deadline'])
    
    def generate_investor_report(self) -> Dict[str, Any]:
        """Generate comprehensive investor tracking report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'investors': {
                'total': len(self.investors),
                'by_type': {},
                'by_status': {},
                'total_raised': 0
            },
            'grants': {
                'total': len(self.grant_opportunities),
                'by_status': {},
                'total_awarded': 0,
                'upcoming_deadlines': []
            },
            'communications': {
                'total': len(self.communications),
                'last_30_days': 0,
                'pending_follow_ups': []
            },
            'proposals': {
                'total': len(self.proposals),
                'total_ask': 0,
                'success_rate': 0
            },
            'high_priority_actions': []
        }
        
        # Investor analysis
        for investor in self.investors.values():
            # By type
            type_key = investor.type.value
            report['investors']['by_type'][type_key] = report['investors']['by_type'].get(type_key, 0) + 1
            
            # By status
            status_key = investor.status.value
            report['investors']['by_status'][status_key] = report['investors']['by_status'].get(status_key, 0) + 1
            
            # Total raised
            report['investors']['total_raised'] += investor.total_invested
        
        # Grant analysis
        for grant in self.grant_opportunities.values():
            status_key = grant.status.value
            report['grants']['by_status'][status_key] = report['grants']['by_status'].get(status_key, 0) + 1
            
            if grant.awarded_amount:
                report['grants']['total_awarded'] += grant.awarded_amount
        
        # Upcoming deadlines
        report['grants']['upcoming_deadlines'] = self.get_upcoming_deadlines()[:5]
        
        # Communication analysis
        cutoff = datetime.now() - timedelta(days=30)
        recent_comms = [c for c in self.communications if c.date > cutoff]
        report['communications']['last_30_days'] = len(recent_comms)
        report['communications']['pending_follow_ups'] = self.get_follow_ups_due()[:5]
        
        # Proposal analysis
        for proposal in self.proposals.values():
            report['proposals']['total_ask'] += proposal.ask_amount
        
        # Calculate success rate
        successful = sum(1 for p in self.proposals.values() if p.status == 'accepted')
        total_submitted = sum(1 for p in self.proposals.values() if p.status in ['accepted', 'rejected'])
        if total_submitted > 0:
            report['proposals']['success_rate'] = successful / total_submitted
        
        # High priority actions
        # Investors needing contact
        for investor in self.investors.values():
            if investor.status == InvestorStatus.IN_DISCUSSION:
                if not investor.last_contact or (datetime.now() - investor.last_contact).days > 14:
                    report['high_priority_actions'].append(
                        f"Follow up with {investor.name} - No contact in {(datetime.now() - investor.last_contact).days if investor.last_contact else 'N/A'} days"
                    )
        
        # Grants needing attention
        for deadline in report['grants']['upcoming_deadlines'][:3]:
            if deadline['days_until'] < 30 and deadline['status'] == 'researching':
                report['high_priority_actions'].append(
                    f"Prepare {deadline['name']} application - Due in {deadline['days_until']} days"
                )
        
        return report

# Singleton instance
_investor_tracker_instance = None

def get_investor_tracker() -> InvestorTracker:
    """Get the singleton InvestorTracker instance"""
    global _investor_tracker_instance
    if _investor_tracker_instance is None:
        _investor_tracker_instance = InvestorTracker()
    return _investor_tracker_instance

# Test functionality
def main():
    """Test the investor tracker"""
    tracker = get_investor_tracker()
    
    # Add a test grant opportunity
    grant = tracker.add_grant_opportunity(
        name="Sacred Technology Innovation Grant",
        funder="Consciousness Foundation",
        amount_range={'min': 250000, 'max': 1000000},
        deadline=datetime.now() + timedelta(days=45),
        focus_areas=["technology", "consciousness", "healing"],
        eligibility=["501c3 nonprofits", "technology innovators"],
        requirements=["Impact metrics", "5-year sustainability plan"],
        application_url="https://consciousness.foundation/grants"
    )
    
    # Log communication with high-profile donor
    melinda_investor = next((inv for inv in tracker.investors.values() 
                           if inv.name == "Melinda Gates"), None)
    
    if melinda_investor:
        comm = tracker.log_communication(
            investor_id=melinda_investor.id,
            type=CommunicationType.EMAIL,
            subject="MystiConnect Impact on Women's Empowerment",
            content="Shared our vision for empowering women through sacred technology...",
            outcome="Positive response - requested full proposal",
            follow_up_date=datetime.now() + timedelta(days=7)
        )
    
    # Generate a proposal
    print("\n📄 Generating Proposal...")
    proposal = tracker.generate_proposal(
        grant_id=grant.id,
        ask_amount=500000
    )
    print(f"  Title: {proposal.title}")
    print(f"  Ask Amount: ${proposal.ask_amount:,.0f}")
    
    # Check follow-ups
    print("\n📅 Follow-ups Due:")
    follow_ups = tracker.get_follow_ups_due()
    for fu in follow_ups[:3]:
        print(f"  - {fu['investor_name']}: {fu['subject']} (Due in {fu['days_until']} days)")
    
    # Check deadlines
    print("\n⏰ Upcoming Grant Deadlines:")
    deadlines = tracker.get_upcoming_deadlines()
    for dl in deadlines[:3]:
        print(f"  - {dl['name']}: ${dl['amount_range']['min']:,.0f}-${dl['amount_range']['max']:,.0f} (Due in {dl['days_until']} days)")
    
    # Generate report
    print("\n📊 Investor Tracking Report:")
    report = tracker.generate_investor_report()
    print(f"  Total Investors: {report['investors']['total']}")
    print(f"  Total Raised: ${report['investors']['total_raised']:,.0f}")
    print(f"  Grant Opportunities: {report['grants']['total']}")
    print(f"  Recent Communications: {report['communications']['last_30_days']}")
    print(f"\n  High Priority Actions:")
    for action in report['high_priority_actions'][:3]:
        print(f"    - {action}")

if __name__ == "__main__":
    main() 