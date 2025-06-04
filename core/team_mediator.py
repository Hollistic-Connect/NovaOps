"""
NovaOps Team Alignment + Conflict Mediator
Monitors team dynamics, suggests sync sessions, and maintains energetic harmony
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
from collections import defaultdict
import statistics

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.team_mediator')

# Team member roles
class TeamRole(Enum):
    FOUNDER = "founder"
    DEVELOPER = "developer"
    DESIGNER = "designer"
    MARKETER = "marketer"
    OPERATOR = "operator"
    ADVISOR = "advisor"

# Alignment status
class AlignmentStatus(Enum):
    ALIGNED = "aligned"
    MINOR_DRIFT = "minor_drift"
    MODERATE_DRIFT = "moderate_drift"
    SIGNIFICANT_DRIFT = "significant_drift"
    CRITICAL = "critical"

# Energy levels
class EnergyLevel(Enum):
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    DEPLETED = "depleted"

# Conflict types
class ConflictType(Enum):
    TASK = "task"
    PROCESS = "process"
    RELATIONSHIP = "relationship"
    VISION = "vision"
    PRIORITY = "priority"
    COMMUNICATION = "communication"

@dataclass
class TeamMember:
    """Team member profile"""
    id: str
    name: str
    role: TeamRole
    email: str
    joined_date: datetime
    energy_level: EnergyLevel
    alignment_score: float  # 0-1
    last_sync: datetime
    strengths: List[str]
    growth_areas: List[str]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['role'] = self.role.value
        data['energy_level'] = self.energy_level.value
        data['joined_date'] = self.joined_date.isoformat()
        data['last_sync'] = self.last_sync.isoformat()
        return data

@dataclass
class TeamInteraction:
    """Record of team interaction"""
    id: str
    timestamp: datetime
    members: List[str]  # member IDs
    type: str  # meeting, task, discussion, etc.
    sentiment: float  # -1 to 1
    productivity: float  # 0 to 1
    conflicts: List[str]
    resolutions: List[str]
    notes: Optional[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class ConflictRecord:
    """Conflict tracking record"""
    id: str
    type: ConflictType
    severity: float  # 0-1
    parties: List[str]  # member IDs
    description: str
    detected_at: datetime
    resolved: bool
    resolved_at: Optional[datetime]
    resolution: Optional[str]
    mediator: Optional[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['detected_at'] = self.detected_at.isoformat()
        if data['resolved_at']:
            data['resolved_at'] = data['resolved_at'].isoformat()
        return data

@dataclass
class SyncRecommendation:
    """Team sync session recommendation"""
    id: str
    suggested_date: datetime
    participants: List[str]
    reason: str
    priority: str  # high, medium, low
    topics: List[str]
    estimated_duration: int  # minutes
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['suggested_date'] = self.suggested_date.isoformat()
        data['created_at'] = self.created_at.isoformat()
        return data

class TeamMediator:
    """Main team alignment and conflict mediator"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/team")
        self.members_file = self.data_dir / "team_members.json"
        self.interactions_file = self.data_dir / "interactions.json"
        self.conflicts_file = self.data_dir / "conflicts.json"
        self.recommendations_file = self.data_dir / "sync_recommendations.json"
        
        # State
        self.team_members: Dict[str, TeamMember] = {}
        self.interactions: List[TeamInteraction] = []
        self.conflicts: Dict[str, ConflictRecord] = {}
        self.sync_recommendations: Dict[str, SyncRecommendation] = {}
        
        # Configuration
        self.sync_threshold_days = 7  # Suggest sync if no interaction for this many days
        self.energy_threshold = 0.3  # Low energy threshold
        self.alignment_threshold = 0.7  # Misalignment threshold
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._create_founding_team()
        
        logger.info("TeamMediator initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.members_file, self.interactions_file, self.conflicts_file, self.recommendations_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_data(self):
        """Load team data"""
        # Load team members
        try:
            with open(self.members_file, 'r') as f:
                data = json.load(f)
                for member_id, member_data in data.items():
                    member_data['role'] = TeamRole(member_data['role'])
                    member_data['energy_level'] = EnergyLevel(member_data['energy_level'])
                    member_data['joined_date'] = datetime.fromisoformat(member_data['joined_date'])
                    member_data['last_sync'] = datetime.fromisoformat(member_data['last_sync'])
                    self.team_members[member_id] = TeamMember(**member_data)
            logger.info(f"Loaded {len(self.team_members)} team members")
        except Exception as e:
            logger.error(f"Failed to load team members: {e}")
        
        # Load interactions
        try:
            with open(self.interactions_file, 'r') as f:
                data = json.load(f)
                for interaction_data in data:
                    interaction_data['timestamp'] = datetime.fromisoformat(interaction_data['timestamp'])
                    self.interactions.append(TeamInteraction(**interaction_data))
            logger.info(f"Loaded {len(self.interactions)} interactions")
        except Exception as e:
            logger.error(f"Failed to load interactions: {e}")
        
        # Load conflicts
        try:
            with open(self.conflicts_file, 'r') as f:
                data = json.load(f)
                for conflict_id, conflict_data in data.items():
                    conflict_data['type'] = ConflictType(conflict_data['type'])
                    conflict_data['detected_at'] = datetime.fromisoformat(conflict_data['detected_at'])
                    if conflict_data.get('resolved_at'):
                        conflict_data['resolved_at'] = datetime.fromisoformat(conflict_data['resolved_at'])
                    self.conflicts[conflict_id] = ConflictRecord(**conflict_data)
            logger.info(f"Loaded {len(self.conflicts)} conflict records")
        except Exception as e:
            logger.error(f"Failed to load conflicts: {e}")
    
    def _save_members(self):
        """Save team members"""
        try:
            data = {member_id: member.to_dict() for member_id, member in self.team_members.items()}
            with open(self.members_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save team members: {e}")
    
    def _save_interactions(self):
        """Save interactions"""
        try:
            data = [interaction.to_dict() for interaction in self.interactions[-1000:]]  # Keep last 1000
            with open(self.interactions_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save interactions: {e}")
    
    def _save_conflicts(self):
        """Save conflicts"""
        try:
            data = {conflict_id: conflict.to_dict() for conflict_id, conflict in self.conflicts.items()}
            with open(self.conflicts_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save conflicts: {e}")
    
    def _save_recommendations(self):
        """Save sync recommendations"""
        try:
            data = {rec_id: rec.to_dict() for rec_id, rec in self.sync_recommendations.items()}
            with open(self.recommendations_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save recommendations: {e}")
    
    def _create_founding_team(self):
        """Create founding team members if they don't exist"""
        if not self.team_members:
            # Dylan
            self.add_team_member(
                name="Dylan",
                role=TeamRole.FOUNDER,
                email="dylan@mysticonnect.ai",
                strengths=["Vision", "Strategy", "Spiritual Alignment"],
                growth_areas=["Delegation", "Technical Details"]
            )
            
            # Bruce
            self.add_team_member(
                name="Bruce",
                role=TeamRole.FOUNDER,
                email="bruce@mysticonnect.ai",
                strengths=["Technical Architecture", "AI Development", "Problem Solving"],
                growth_areas=["Communication", "Documentation"]
            )
            
            # Landon
            self.add_team_member(
                name="Landon",
                role=TeamRole.FOUNDER,
                email="landon@mysticonnect.ai",
                strengths=["Operations", "Execution", "Team Coordination"],
                growth_areas=["Strategic Thinking", "Risk Assessment"]
            )
    
    def add_team_member(self, name: str, role: Union[str, TeamRole], email: str,
                       strengths: Optional[List[str]] = None,
                       growth_areas: Optional[List[str]] = None,
                       metadata: Optional[Dict[str, Any]] = None) -> TeamMember:
        """Add a new team member"""
        # Convert role
        if isinstance(role, str):
            role = TeamRole(role)
        
        # Create member
        member = TeamMember(
            id=f"member_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.team_members)}",
            name=name,
            role=role,
            email=email,
            joined_date=datetime.now(),
            energy_level=EnergyLevel.HIGH,
            alignment_score=1.0,
            last_sync=datetime.now(),
            strengths=strengths or [],
            growth_areas=growth_areas or [],
            metadata=metadata or {}
        )
        
        # Store member
        self.team_members[member.id] = member
        self._save_members()
        
        logger.info(f"Added team member: {member.id} - {name}")
        return member
    
    def record_interaction(self, member_ids: List[str], type: str,
                          sentiment: float = 0.5, productivity: float = 0.7,
                          conflicts: Optional[List[str]] = None,
                          resolutions: Optional[List[str]] = None,
                          notes: Optional[str] = None) -> TeamInteraction:
        """Record a team interaction"""
        # Create interaction
        interaction = TeamInteraction(
            id=f"interact_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.interactions)}",
            timestamp=datetime.now(),
            members=member_ids,
            type=type,
            sentiment=sentiment,
            productivity=productivity,
            conflicts=conflicts or [],
            resolutions=resolutions or [],
            notes=notes
        )
        
        # Store interaction
        self.interactions.append(interaction)
        self._save_interactions()
        
        # Update member last sync times
        for member_id in member_ids:
            if member_id in self.team_members:
                self.team_members[member_id].last_sync = datetime.now()
        self._save_members()
        
        # Analyze for conflicts
        if sentiment < 0.3 and len(interaction.conflicts) > 0:
            self._analyze_conflict_potential(interaction)
        
        logger.info(f"Recorded interaction: {interaction.id}")
        return interaction
    
    def _analyze_conflict_potential(self, interaction: TeamInteraction):
        """Analyze interaction for conflict potential"""
        if interaction.sentiment < 0.3 and len(interaction.conflicts) > 0:
            # Determine conflict type based on keywords
            conflict_type = ConflictType.RELATIONSHIP  # Default
            
            keywords = ' '.join(interaction.conflicts).lower()
            if any(word in keywords for word in ['task', 'deadline', 'assignment']):
                conflict_type = ConflictType.TASK
            elif any(word in keywords for word in ['process', 'workflow', 'method']):
                conflict_type = ConflictType.PROCESS
            elif any(word in keywords for word in ['vision', 'direction', 'goal']):
                conflict_type = ConflictType.VISION
            elif any(word in keywords for word in ['priority', 'urgent', 'important']):
                conflict_type = ConflictType.PRIORITY
            
            # Create conflict record
            conflict = ConflictRecord(
                id=f"conflict_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.conflicts)}",
                type=conflict_type,
                severity=1 - interaction.sentiment,  # Convert sentiment to severity
                parties=interaction.members,
                description=' '.join(interaction.conflicts),
                detected_at=datetime.now(),
                resolved=len(interaction.resolutions) > 0,
                resolved_at=datetime.now() if interaction.resolutions else None,
                resolution=' '.join(interaction.resolutions) if interaction.resolutions else None,
                mediator=None
            )
            
            self.conflicts[conflict.id] = conflict
            self._save_conflicts()
            
            logger.warning(f"Conflict detected: {conflict.id} - Type: {conflict_type.value}")
    
    def update_member_energy(self, member_id: str, energy_level: Union[str, EnergyLevel]):
        """Update a team member's energy level"""
        member = self.team_members.get(member_id)
        if not member:
            return None
        
        # Convert energy level
        if isinstance(energy_level, str):
            energy_level = EnergyLevel(energy_level)
        
        # Update energy
        member.energy_level = energy_level
        self._save_members()
        
        # Check for burnout risk
        if energy_level in [EnergyLevel.LOW, EnergyLevel.DEPLETED]:
            self._suggest_energy_intervention(member)
        
        logger.info(f"Updated {member.name} energy to {energy_level.value}")
        return member
    
    def _suggest_energy_intervention(self, member: TeamMember):
        """Suggest intervention for low energy member"""
        # Create sync recommendation
        recommendation = SyncRecommendation(
            id=f"rec_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.sync_recommendations)}",
            suggested_date=datetime.now() + timedelta(days=1),
            participants=[member.id],
            reason=f"{member.name} showing signs of burnout - energy level: {member.energy_level.value}",
            priority="high",
            topics=[
                "Workload assessment",
                "Support needs",
                "Energy restoration strategies",
                "Task redistribution"
            ],
            estimated_duration=60,
            created_at=datetime.now()
        )
        
        self.sync_recommendations[recommendation.id] = recommendation
        self._save_recommendations()
        
        logger.warning(f"Energy intervention suggested for {member.name}")
    
    def calculate_team_alignment(self) -> Dict[str, Any]:
        """Calculate overall team alignment"""
        if not self.team_members:
            return {'status': AlignmentStatus.ALIGNED.value, 'score': 1.0}
        
        # Calculate average alignment score
        alignment_scores = [member.alignment_score for member in self.team_members.values()]
        avg_alignment = statistics.mean(alignment_scores) if alignment_scores else 1.0
        
        # Determine status
        if avg_alignment >= 0.9:
            status = AlignmentStatus.ALIGNED
        elif avg_alignment >= 0.8:
            status = AlignmentStatus.MINOR_DRIFT
        elif avg_alignment >= 0.7:
            status = AlignmentStatus.MODERATE_DRIFT
        elif avg_alignment >= 0.5:
            status = AlignmentStatus.SIGNIFICANT_DRIFT
        else:
            status = AlignmentStatus.CRITICAL
        
        # Analyze recent interactions
        recent_interactions = [i for i in self.interactions 
                             if i.timestamp > datetime.now() - timedelta(days=7)]
        
        avg_sentiment = statistics.mean([i.sentiment for i in recent_interactions]) if recent_interactions else 0.5
        avg_productivity = statistics.mean([i.productivity for i in recent_interactions]) if recent_interactions else 0.7
        
        # Identify at-risk relationships
        interaction_counts = defaultdict(int)
        for interaction in recent_interactions:
            for i, member1 in enumerate(interaction.members):
                for member2 in interaction.members[i+1:]:
                    pair = tuple(sorted([member1, member2]))
                    interaction_counts[pair] += 1
        
        # Find pairs with no recent interaction
        at_risk_pairs = []
        member_ids = list(self.team_members.keys())
        for i, member1 in enumerate(member_ids):
            for member2 in member_ids[i+1:]:
                pair = tuple(sorted([member1, member2]))
                if interaction_counts[pair] == 0:
                    at_risk_pairs.append(pair)
        
        return {
            'status': status.value,
            'score': avg_alignment,
            'average_sentiment': avg_sentiment,
            'average_productivity': avg_productivity,
            'recent_interactions': len(recent_interactions),
            'at_risk_relationships': len(at_risk_pairs),
            'members_needing_sync': self._identify_sync_needs(),
            'active_conflicts': len([c for c in self.conflicts.values() if not c.resolved])
        }
    
    def _identify_sync_needs(self) -> List[str]:
        """Identify team members needing sync"""
        needs_sync = []
        
        for member in self.team_members.values():
            days_since_sync = (datetime.now() - member.last_sync).days
            
            if (days_since_sync > self.sync_threshold_days or
                member.energy_level in [EnergyLevel.LOW, EnergyLevel.DEPLETED] or
                member.alignment_score < self.alignment_threshold):
                needs_sync.append(member.name)
        
        return needs_sync
    
    def suggest_team_sync(self) -> List[SyncRecommendation]:
        """Generate team sync recommendations"""
        recommendations = []
        
        # Check for overdue syncs
        for member in self.team_members.values():
            days_since_sync = (datetime.now() - member.last_sync).days
            
            if days_since_sync > self.sync_threshold_days:
                rec = SyncRecommendation(
                    id=f"rec_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(recommendations)}",
                    suggested_date=datetime.now() + timedelta(days=1),
                    participants=[member.id],
                    reason=f"{member.name} hasn't synced in {days_since_sync} days",
                    priority="medium",
                    topics=["General check-in", "Current priorities", "Blockers"],
                    estimated_duration=30,
                    created_at=datetime.now()
                )
                recommendations.append(rec)
        
        # Check for unresolved conflicts
        for conflict in self.conflicts.values():
            if not conflict.resolved:
                parties_names = [self.team_members[p].name for p in conflict.parties if p in self.team_members]
                rec = SyncRecommendation(
                    id=f"rec_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(recommendations)}",
                    suggested_date=datetime.now() + timedelta(hours=24),
                    participants=conflict.parties,
                    reason=f"Unresolved {conflict.type.value} conflict",
                    priority="high",
                    topics=["Conflict resolution", "Understanding perspectives", "Finding common ground"],
                    estimated_duration=90,
                    created_at=datetime.now()
                )
                recommendations.append(rec)
        
        # Store recommendations
        for rec in recommendations:
            self.sync_recommendations[rec.id] = rec
        self._save_recommendations()
        
        return recommendations
    
    def generate_team_report(self) -> Dict[str, Any]:
        """Generate comprehensive team report"""
        alignment = self.calculate_team_alignment()
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'team_size': len(self.team_members),
            'alignment_status': alignment['status'],
            'alignment_score': alignment['score'],
            'team_health': {
                'average_energy': self._calculate_average_energy(),
                'burnout_risk': self._identify_burnout_risks(),
                'collaboration_score': alignment['average_productivity']
            },
            'interaction_metrics': {
                'total_interactions': len(self.interactions),
                'recent_interactions': alignment['recent_interactions'],
                'average_sentiment': alignment['average_sentiment']
            },
            'conflict_metrics': {
                'total_conflicts': len(self.conflicts),
                'active_conflicts': alignment['active_conflicts'],
                'resolution_rate': self._calculate_resolution_rate()
            },
            'recommendations': {
                'pending_syncs': len([r for r in self.sync_recommendations.values() 
                                    if r.suggested_date > datetime.now()]),
                'members_needing_attention': alignment['members_needing_sync']
            }
        }
        
        return report
    
    def _calculate_average_energy(self) -> float:
        """Calculate average team energy level"""
        energy_scores = {
            EnergyLevel.HIGH: 1.0,
            EnergyLevel.MODERATE: 0.7,
            EnergyLevel.LOW: 0.3,
            EnergyLevel.DEPLETED: 0.1
        }
        
        if not self.team_members:
            return 1.0
        
        scores = [energy_scores[member.energy_level] for member in self.team_members.values()]
        return statistics.mean(scores)
    
    def _identify_burnout_risks(self) -> List[str]:
        """Identify team members at risk of burnout"""
        at_risk = []
        
        for member in self.team_members.values():
            if member.energy_level in [EnergyLevel.LOW, EnergyLevel.DEPLETED]:
                at_risk.append(member.name)
        
        return at_risk
    
    def _calculate_resolution_rate(self) -> float:
        """Calculate conflict resolution rate"""
        if not self.conflicts:
            return 1.0
        
        resolved = len([c for c in self.conflicts.values() if c.resolved])
        return resolved / len(self.conflicts)

# Singleton instance
_team_mediator_instance = None

def get_team_mediator() -> TeamMediator:
    """Get the singleton TeamMediator instance"""
    global _team_mediator_instance
    if _team_mediator_instance is None:
        _team_mediator_instance = TeamMediator()
    return _team_mediator_instance

# Test functionality
def main():
    """Test the team mediator"""
    mediator = get_team_mediator()
    
    # Get team members
    print("\n👥 Team Members:")
    for member in mediator.team_members.values():
        print(f"  - {member.name} ({member.role.value}): Energy={member.energy_level.value}")
    
    # Record an interaction
    member_ids = list(mediator.team_members.keys())[:2]
    interaction = mediator.record_interaction(
        member_ids=member_ids,
        type="strategy_meeting",
        sentiment=0.8,
        productivity=0.9,
        notes="Discussed Q1 roadmap and resource allocation"
    )
    
    # Calculate alignment
    print("\n🎯 Team Alignment:")
    alignment = mediator.calculate_team_alignment()
    print(f"  Status: {alignment['status']}")
    print(f"  Score: {alignment['score']:.2f}")
    print(f"  Active Conflicts: {alignment['active_conflicts']}")
    
    # Generate sync suggestions
    print("\n📅 Sync Recommendations:")
    suggestions = mediator.suggest_team_sync()
    for rec in suggestions[:3]:
        print(f"  - {rec.reason} (Priority: {rec.priority})")
    
    # Generate report
    print("\n📊 Team Report:")
    report = mediator.generate_team_report()
    print(f"  Team Size: {report['team_size']}")
    print(f"  Average Energy: {report['team_health']['average_energy']:.2f}")
    print(f"  Collaboration Score: {report['team_health']['collaboration_score']:.2f}")
    print(f"  Resolution Rate: {report['conflict_metrics']['resolution_rate']:.2%}")

if __name__ == "__main__":
    main() 