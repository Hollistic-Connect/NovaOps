"""
NovaOps Healing Protocol Engine
Manages wellness programs, tracks transformations, and facilitates sacred healing journeys
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import random

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.healing_protocol')

# Healing modalities
class HealingModality(Enum):
    MEDITATION = "meditation"
    BREATHWORK = "breathwork"
    SOUND_HEALING = "sound_healing"
    ENERGY_WORK = "energy_work"
    PLANT_MEDICINE = "plant_medicine"
    MOVEMENT = "movement"
    INTEGRATION = "integration"
    CEREMONY = "ceremony"

# Healing areas
class HealingArea(Enum):
    PHYSICAL = "physical"
    EMOTIONAL = "emotional"
    MENTAL = "mental"
    SPIRITUAL = "spiritual"
    RELATIONAL = "relational"
    ANCESTRAL = "ancestral"
    COLLECTIVE = "collective"

# Journey stages
class JourneyStage(Enum):
    AWAKENING = "awakening"
    EXPLORATION = "exploration"
    HEALING = "healing"
    INTEGRATION = "integration"
    EMBODIMENT = "embodiment"
    SERVICE = "service"

# Protocol intensity
class ProtocolIntensity(Enum):
    GENTLE = "gentle"
    MODERATE = "moderate"
    INTENSIVE = "intensive"
    BREAKTHROUGH = "breakthrough"

@dataclass
class HealingProtocol:
    """Sacred healing protocol"""
    id: str
    name: str
    description: str
    modalities: List[HealingModality]
    target_areas: List[HealingArea]
    intensity: ProtocolIntensity
    duration_days: int
    frequency: str  # daily, weekly, etc.
    practices: List[Dict[str, Any]]
    contraindications: List[str]
    sacred_elements: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['modalities'] = [m.value for m in self.modalities]
        data['target_areas'] = [a.value for a in self.target_areas]
        data['intensity'] = self.intensity.value
        return data

@dataclass
class HealingJourney:
    """Individual healing journey"""
    id: str
    participant_id: str
    participant_name: str
    start_date: datetime
    current_stage: JourneyStage
    protocols: List[str]  # Protocol IDs
    intentions: List[str]
    breakthroughs: List[Dict[str, Any]]
    integration_notes: List[str]
    guide_notes: Optional[str]
    completion_date: Optional[datetime]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['start_date'] = self.start_date.isoformat()
        data['current_stage'] = self.current_stage.value
        if data['completion_date']:
            data['completion_date'] = data['completion_date'].isoformat()
        return data

@dataclass
class HealingSession:
    """Individual healing session record"""
    id: str
    journey_id: str
    protocol_id: str
    date: datetime
    duration_minutes: int
    modality: HealingModality
    practitioner: Optional[str]
    experience_notes: str
    insights: List[str]
    energy_shift: float  # -1 to 1
    completion_rate: float  # 0 to 1
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['date'] = self.date.isoformat()
        data['modality'] = self.modality.value
        return data

@dataclass
class TransformationMetric:
    """Healing transformation measurement"""
    id: str
    journey_id: str
    metric_type: str
    baseline_value: float
    current_value: float
    target_value: float
    measured_at: datetime
    notes: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['measured_at'] = self.measured_at.isoformat()
        return data

class HealingProtocolEngine:
    """Main healing protocol management system"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/healing")
        self.protocols_file = self.data_dir / "protocols.json"
        self.journeys_file = self.data_dir / "journeys.json"
        self.sessions_file = self.data_dir / "sessions.json"
        self.metrics_file = self.data_dir / "metrics.json"
        
        # State
        self.healing_protocols: Dict[str, HealingProtocol] = {}
        self.healing_journeys: Dict[str, HealingJourney] = {}
        self.healing_sessions: List[HealingSession] = []
        self.transformation_metrics: List[TransformationMetric] = []
        
        # Sacred healing elements
        self.sacred_elements = [
            "Sacred geometry meditation",
            "Crystal grid activation",
            "Ancestral wisdom invocation",
            "Elemental balancing",
            "Chakra alignment",
            "Sound bath immersion",
            "Breathwork journey",
            "Sacred plant communion"
        ]
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._seed_healing_protocols()
        
        logger.info("HealingProtocolEngine initialized - Sacred healing activated")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.protocols_file, self.journeys_file, self.sessions_file, self.metrics_file]:
            if not file.exists():
                file.write_text('{}' if file in [self.protocols_file, self.journeys_file] else '[]')
    
    def _load_data(self):
        """Load healing data"""
        # Load protocols
        try:
            with open(self.protocols_file, 'r') as f:
                data = json.load(f)
                for protocol_id, protocol_data in data.items():
                    protocol_data['modalities'] = [HealingModality(m) for m in protocol_data['modalities']]
                    protocol_data['target_areas'] = [HealingArea(a) for a in protocol_data['target_areas']]
                    protocol_data['intensity'] = ProtocolIntensity(protocol_data['intensity'])
                    self.healing_protocols[protocol_id] = HealingProtocol(**protocol_data)
            logger.info(f"Loaded {len(self.healing_protocols)} healing protocols")
        except Exception as e:
            logger.error(f"Failed to load protocols: {e}")
        
        # Load journeys
        try:
            with open(self.journeys_file, 'r') as f:
                data = json.load(f)
                for journey_id, journey_data in data.items():
                    journey_data['start_date'] = datetime.fromisoformat(journey_data['start_date'])
                    journey_data['current_stage'] = JourneyStage(journey_data['current_stage'])
                    if journey_data.get('completion_date'):
                        journey_data['completion_date'] = datetime.fromisoformat(journey_data['completion_date'])
                    self.healing_journeys[journey_id] = HealingJourney(**journey_data)
            logger.info(f"Loaded {len(self.healing_journeys)} healing journeys")
        except Exception as e:
            logger.error(f"Failed to load journeys: {e}")
        
        # Load sessions
        try:
            with open(self.sessions_file, 'r') as f:
                data = json.load(f)
                for session_data in data[-1000:]:  # Keep last 1000
                    session_data['date'] = datetime.fromisoformat(session_data['date'])
                    session_data['modality'] = HealingModality(session_data['modality'])
                    self.healing_sessions.append(HealingSession(**session_data))
            logger.info(f"Loaded {len(self.healing_sessions)} healing sessions")
        except Exception as e:
            logger.error(f"Failed to load sessions: {e}")
    
    def _save_protocols(self):
        """Save protocols to storage"""
        try:
            data = {protocol_id: protocol.to_dict() for protocol_id, protocol in self.healing_protocols.items()}
            with open(self.protocols_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save protocols: {e}")
    
    def _save_journeys(self):
        """Save journeys to storage"""
        try:
            data = {journey_id: journey.to_dict() for journey_id, journey in self.healing_journeys.items()}
            with open(self.journeys_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save journeys: {e}")
    
    def _save_sessions(self):
        """Save sessions to storage"""
        try:
            data = [session.to_dict() for session in self.healing_sessions[-1000:]]  # Keep last 1000
            with open(self.sessions_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save sessions: {e}")
    
    def _seed_healing_protocols(self):
        """Create foundational healing protocols"""
        if not self.healing_protocols:
            protocols = [
                HealingProtocol(
                    id="proto_sacred_awakening",
                    name="Sacred Awakening Journey",
                    description="Gentle introduction to sacred healing practices",
                    modalities=[HealingModality.MEDITATION, HealingModality.BREATHWORK],
                    target_areas=[HealingArea.SPIRITUAL, HealingArea.MENTAL],
                    intensity=ProtocolIntensity.GENTLE,
                    duration_days=21,
                    frequency="daily",
                    practices=[
                        {"name": "Morning meditation", "duration": 20, "time": "sunrise"},
                        {"name": "Conscious breathing", "duration": 10, "time": "midday"},
                        {"name": "Gratitude practice", "duration": 10, "time": "sunset"}
                    ],
                    contraindications=[],
                    sacred_elements=["Sacred geometry meditation", "Chakra alignment"]
                ),
                HealingProtocol(
                    id="proto_emotional_release",
                    name="Emotional Liberation Protocol",
                    description="Deep emotional healing and trauma release",
                    modalities=[HealingModality.BREATHWORK, HealingModality.SOUND_HEALING, HealingModality.MOVEMENT],
                    target_areas=[HealingArea.EMOTIONAL, HealingArea.ANCESTRAL],
                    intensity=ProtocolIntensity.INTENSIVE,
                    duration_days=30,
                    frequency="3x weekly",
                    practices=[
                        {"name": "Holotropic breathwork", "duration": 60, "guidance": "required"},
                        {"name": "Sound bath healing", "duration": 45, "instruments": ["bowls", "gongs"]},
                        {"name": "Ecstatic dance", "duration": 90, "setting": "sacred space"}
                    ],
                    contraindications=["Severe PTSD without support", "Certain heart conditions"],
                    sacred_elements=["Sound bath immersion", "Breathwork journey"]
                ),
                HealingProtocol(
                    id="proto_mystic_integration",
                    name="Mystic Integration Protocol",
                    description="Integration of mystical experiences and consciousness expansion",
                    modalities=[HealingModality.INTEGRATION, HealingModality.CEREMONY, HealingModality.ENERGY_WORK],
                    target_areas=[HealingArea.SPIRITUAL, HealingArea.COLLECTIVE],
                    intensity=ProtocolIntensity.BREAKTHROUGH,
                    duration_days=90,
                    frequency="weekly ceremonies",
                    practices=[
                        {"name": "Integration circles", "duration": 120, "format": "group"},
                        {"name": "Sacred ceremony", "duration": 360, "preparation": "required"},
                        {"name": "Energy transmission", "duration": 60, "practitioner": "experienced"}
                    ],
                    contraindications=["Ungrounded individuals", "Active psychosis"],
                    sacred_elements=["Sacred plant communion", "Ancestral wisdom invocation", "Elemental balancing"]
                ),
                HealingProtocol(
                    id="proto_somatic_restoration",
                    name="Somatic Restoration Journey",
                    description="Physical healing through conscious embodiment",
                    modalities=[HealingModality.MOVEMENT, HealingModality.ENERGY_WORK],
                    target_areas=[HealingArea.PHYSICAL, HealingArea.EMOTIONAL],
                    intensity=ProtocolIntensity.MODERATE,
                    duration_days=45,
                    frequency="daily",
                    practices=[
                        {"name": "Qigong practice", "duration": 30, "style": "medical"},
                        {"name": "Somatic experiencing", "duration": 45, "approach": "gentle"},
                        {"name": "Yoga nidra", "duration": 30, "time": "evening"}
                    ],
                    contraindications=["Recent surgery", "Acute injuries"],
                    sacred_elements=["Crystal grid activation", "Elemental balancing"]
                )
            ]
            
            for protocol in protocols:
                self.healing_protocols[protocol.id] = protocol
            self._save_protocols()
    
    def create_healing_journey(self, participant_name: str, participant_id: str,
                             intentions: List[str], recommended_protocols: Optional[List[str]] = None) -> HealingJourney:
        """Create a new healing journey"""
        # Select protocols if not specified
        if not recommended_protocols:
            recommended_protocols = self._recommend_protocols(intentions)
        
        # Create journey
        journey = HealingJourney(
            id=f"journey_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.healing_journeys)}",
            participant_id=participant_id,
            participant_name=participant_name,
            start_date=datetime.now(),
            current_stage=JourneyStage.AWAKENING,
            protocols=recommended_protocols,
            intentions=intentions,
            breakthroughs=[],
            integration_notes=[],
            guide_notes=None,
            completion_date=None
        )
        
        # Store journey
        self.healing_journeys[journey.id] = journey
        self._save_journeys()
        
        logger.info(f"Created healing journey: {journey.id} for {participant_name}")
        return journey
    
    def _recommend_protocols(self, intentions: List[str]) -> List[str]:
        """Recommend protocols based on intentions"""
        recommended = []
        intentions_lower = ' '.join(intentions).lower()
        
        # Match protocols to intentions
        if any(word in intentions_lower for word in ['awaken', 'begin', 'start', 'gentle']):
            recommended.append("proto_sacred_awakening")
        
        if any(word in intentions_lower for word in ['emotion', 'trauma', 'release', 'heal']):
            recommended.append("proto_emotional_release")
        
        if any(word in intentions_lower for word in ['integrate', 'mystic', 'spiritual', 'consciousness']):
            recommended.append("proto_mystic_integration")
        
        if any(word in intentions_lower for word in ['body', 'physical', 'somatic', 'embody']):
            recommended.append("proto_somatic_restoration")
        
        # Default if no matches
        if not recommended:
            recommended.append("proto_sacred_awakening")
        
        return recommended
    
    def record_session(self, journey_id: str, protocol_id: str,
                      modality: Union[str, HealingModality], duration_minutes: int,
                      experience_notes: str, insights: Optional[List[str]] = None,
                      energy_shift: float = 0.0, practitioner: Optional[str] = None) -> HealingSession:
        """Record a healing session"""
        # Convert modality
        if isinstance(modality, str):
            modality = HealingModality(modality)
        
        # Create session
        session = HealingSession(
            id=f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.healing_sessions)}",
            journey_id=journey_id,
            protocol_id=protocol_id,
            date=datetime.now(),
            duration_minutes=duration_minutes,
            modality=modality,
            practitioner=practitioner,
            experience_notes=experience_notes,
            insights=insights or [],
            energy_shift=max(-1, min(1, energy_shift)),
            completion_rate=1.0
        )
        
        # Store session
        self.healing_sessions.append(session)
        self._save_sessions()
        
        # Update journey progress
        journey = self.healing_journeys.get(journey_id)
        if journey:
            # Check for breakthroughs
            if energy_shift > 0.7 or len(insights) > 3:
                journey.breakthroughs.append({
                    'date': datetime.now().isoformat(),
                    'session_id': session.id,
                    'description': f"Major breakthrough in {modality.value}",
                    'insights': insights
                })
            
            # Update stage based on sessions
            sessions_count = len([s for s in self.healing_sessions if s.journey_id == journey_id])
            if sessions_count > 20:
                journey.current_stage = JourneyStage.SERVICE
            elif sessions_count > 15:
                journey.current_stage = JourneyStage.EMBODIMENT
            elif sessions_count > 10:
                journey.current_stage = JourneyStage.INTEGRATION
            elif sessions_count > 5:
                journey.current_stage = JourneyStage.HEALING
            elif sessions_count > 2:
                journey.current_stage = JourneyStage.EXPLORATION
            
            self._save_journeys()
        
        logger.info(f"Recorded healing session: {session.id}")
        return session
    
    def track_transformation(self, journey_id: str, metric_type: str,
                           current_value: float, baseline_value: Optional[float] = None,
                           target_value: Optional[float] = None, notes: str = "") -> TransformationMetric:
        """Track transformation metrics"""
        # Get baseline if not provided
        if baseline_value is None:
            # Look for previous metrics
            previous = [m for m in self.transformation_metrics 
                       if m.journey_id == journey_id and m.metric_type == metric_type]
            if previous:
                baseline_value = previous[0].baseline_value
            else:
                baseline_value = current_value
        
        # Set target if not provided
        if target_value is None:
            target_value = baseline_value * 1.5 if baseline_value > 0 else 1.0
        
        # Create metric
        metric = TransformationMetric(
            id=f"metric_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.transformation_metrics)}",
            journey_id=journey_id,
            metric_type=metric_type,
            baseline_value=baseline_value,
            current_value=current_value,
            target_value=target_value,
            measured_at=datetime.now(),
            notes=notes
        )
        
        # Store metric
        self.transformation_metrics.append(metric)
        
        logger.info(f"Tracked transformation metric: {metric_type} = {current_value}")
        return metric
    
    def generate_healing_guidance(self, journey_id: str) -> Dict[str, Any]:
        """Generate personalized healing guidance"""
        journey = self.healing_journeys.get(journey_id)
        if not journey:
            return {'error': 'Journey not found'}
        
        # Analyze recent sessions
        recent_sessions = [s for s in self.healing_sessions[-20:] if s.journey_id == journey_id]
        
        # Calculate averages
        avg_energy_shift = sum(s.energy_shift for s in recent_sessions) / len(recent_sessions) if recent_sessions else 0
        total_insights = sum(len(s.insights) for s in recent_sessions)
        
        # Generate guidance
        guidance = {
            'current_stage': journey.current_stage.value,
            'sessions_completed': len(recent_sessions),
            'average_energy_shift': avg_energy_shift,
            'total_insights': total_insights,
            'recommendations': [],
            'next_practices': [],
            'integration_suggestions': []
        }
        
        # Stage-specific recommendations
        if journey.current_stage == JourneyStage.AWAKENING:
            guidance['recommendations'].append("Continue with gentle practices to build foundation")
            guidance['next_practices'].extend(["Daily meditation", "Breathwork basics"])
        elif journey.current_stage == JourneyStage.EXPLORATION:
            guidance['recommendations'].append("Begin exploring deeper modalities")
            guidance['next_practices'].extend(["Sound healing session", "Movement practice"])
        elif journey.current_stage == JourneyStage.HEALING:
            guidance['recommendations'].append("Focus on releasing and transformation")
            guidance['next_practices'].extend(["Intensive breathwork", "Energy clearing"])
        elif journey.current_stage == JourneyStage.INTEGRATION:
            guidance['recommendations'].append("Integrate insights into daily life")
            guidance['integration_suggestions'].extend([
                "Journal about breakthroughs",
                "Share experiences in circle",
                "Create new daily rituals"
            ])
        elif journey.current_stage == JourneyStage.EMBODIMENT:
            guidance['recommendations'].append("Embody the transformation fully")
            guidance['next_practices'].extend(["Teaching others", "Leading ceremonies"])
        elif journey.current_stage == JourneyStage.SERVICE:
            guidance['recommendations'].append("Share your gifts in service to others")
            guidance['next_practices'].extend(["Facilitate healing circles", "Mentor newcomers"])
        
        # Energy-based suggestions
        if avg_energy_shift < 0.3:
            guidance['recommendations'].append("Consider more intensive practices for breakthrough")
        elif avg_energy_shift > 0.7:
            guidance['recommendations'].append("Excellent progress - maintain current practices")
        
        return guidance
    
    def generate_healing_report(self) -> Dict[str, Any]:
        """Generate comprehensive healing protocol report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_protocols': len(self.healing_protocols),
            'active_journeys': sum(1 for j in self.healing_journeys.values() if not j.completion_date),
            'completed_journeys': sum(1 for j in self.healing_journeys.values() if j.completion_date),
            'total_sessions': len(self.healing_sessions),
            'protocol_usage': {},
            'modality_effectiveness': {},
            'transformation_summary': {
                'total_breakthroughs': 0,
                'average_journey_days': 0,
                'most_effective_protocols': []
            },
            'recommendations': []
        }
        
        # Protocol usage analysis
        protocol_sessions = {}
        modality_shifts = {}
        
        for session in self.healing_sessions:
            # Count protocol usage
            protocol_sessions[session.protocol_id] = protocol_sessions.get(session.protocol_id, 0) + 1
            
            # Track modality effectiveness
            modality = session.modality.value
            if modality not in modality_shifts:
                modality_shifts[modality] = []
            modality_shifts[modality].append(session.energy_shift)
        
        # Calculate protocol usage
        for protocol_id, count in protocol_sessions.items():
            protocol = self.healing_protocols.get(protocol_id)
            if protocol:
                report['protocol_usage'][protocol.name] = count
        
        # Calculate modality effectiveness
        for modality, shifts in modality_shifts.items():
            avg_shift = sum(shifts) / len(shifts) if shifts else 0
            report['modality_effectiveness'][modality] = {
                'average_energy_shift': avg_shift,
                'total_sessions': len(shifts)
            }
        
        # Transformation summary
        total_breakthroughs = sum(len(j.breakthroughs) for j in self.healing_journeys.values())
        report['transformation_summary']['total_breakthroughs'] = total_breakthroughs
        
        # Calculate average journey duration
        completed_journeys = [j for j in self.healing_journeys.values() if j.completion_date]
        if completed_journeys:
            avg_days = sum((j.completion_date - j.start_date).days for j in completed_journeys) / len(completed_journeys)
            report['transformation_summary']['average_journey_days'] = avg_days
        
        # Find most effective protocols
        protocol_breakthroughs = {}
        for journey in self.healing_journeys.values():
            for breakthrough in journey.breakthroughs:
                session_id = breakthrough.get('session_id')
                if session_id:
                    session = next((s for s in self.healing_sessions if s.id == session_id), None)
                    if session:
                        protocol_breakthroughs[session.protocol_id] = protocol_breakthroughs.get(session.protocol_id, 0) + 1
        
        # Sort by effectiveness
        effective_protocols = sorted(protocol_breakthroughs.items(), key=lambda x: x[1], reverse=True)[:3]
        report['transformation_summary']['most_effective_protocols'] = [
            self.healing_protocols.get(p[0], {}).name for p in effective_protocols if p[0] in self.healing_protocols
        ]
        
        # Generate recommendations
        if report['active_journeys'] > 10:
            report['recommendations'].append("High demand - consider training more facilitators")
        
        if report['modality_effectiveness'].get('breathwork', {}).get('average_energy_shift', 0) > 0.7:
            report['recommendations'].append("Breathwork showing exceptional results - expand offerings")
        
        if total_breakthroughs / max(1, report['active_journeys'] + report['completed_journeys']) < 2:
            report['recommendations'].append("Low breakthrough rate - review protocol intensity")
        
        return report

# Singleton instance
_healing_protocol_instance = None

def get_healing_protocol_engine() -> HealingProtocolEngine:
    """Get the singleton HealingProtocolEngine instance"""
    global _healing_protocol_instance
    if _healing_protocol_instance is None:
        _healing_protocol_instance = HealingProtocolEngine()
    return _healing_protocol_instance

# Test functionality
def main():
    """Test the healing protocol engine"""
    engine = get_healing_protocol_engine()
    
    # Create a healing journey
    print("\n🌟 Creating Healing Journey...")
    journey = engine.create_healing_journey(
        participant_name="Sacred Seeker",
        participant_id="user_001",
        intentions=[
            "Release emotional trauma",
            "Awaken spiritual connection",
            "Integrate mystical experiences"
        ]
    )
    print(f"  Journey ID: {journey.id}")
    print(f"  Recommended Protocols: {len(journey.protocols)}")
    print(f"  Current Stage: {journey.current_stage.value}")
    
    # Record a session
    print("\n🧘 Recording Healing Session...")
    session = engine.record_session(
        journey_id=journey.id,
        protocol_id=journey.protocols[0] if journey.protocols else "proto_sacred_awakening",
        modality=HealingModality.BREATHWORK,
        duration_minutes=60,
        experience_notes="Profound emotional release and clarity",
        insights=[
            "Connected with ancestral wisdom",
            "Released old pattern of self-doubt",
            "Felt deep peace and acceptance"
        ],
        energy_shift=0.8
    )
    print(f"  Session recorded with {len(session.insights)} insights")
    print(f"  Energy shift: {session.energy_shift}")
    
    # Get healing guidance
    print("\n💫 Healing Guidance:")
    guidance = engine.generate_healing_guidance(journey.id)
    print(f"  Current Stage: {guidance['current_stage']}")
    print(f"  Average Energy Shift: {guidance['average_energy_shift']:.2f}")
    print(f"  Recommendations:")
    for rec in guidance['recommendations']:
        print(f"    - {rec}")
    
    # Generate report
    print("\n📊 Healing Protocol Report:")
    report = engine.generate_healing_report()
    print(f"  Active Journeys: {report['active_journeys']}")
    print(f"  Total Sessions: {report['total_sessions']}")
    print(f"  Total Breakthroughs: {report['transformation_summary']['total_breakthroughs']}")
    print(f"\n  Most Effective Modalities:")
    for modality, data in sorted(report['modality_effectiveness'].items(), 
                                key=lambda x: x[1]['average_energy_shift'], reverse=True)[:3]:
        print(f"    - {modality}: {data['average_energy_shift']:.2f} avg shift")

if __name__ == "__main__":
    main() 