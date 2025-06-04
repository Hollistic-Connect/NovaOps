"""
NovaOps Spiritual Guardian Module
Protects sacred energies, monitors alignment, and maintains spiritual integrity
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.spiritual_guardian')

# Sacred principles
class SacredPrinciple(Enum):
    UNITY = "unity"
    SOVEREIGNTY = "sovereignty"
    TRANSPARENCY = "transparency"
    EMPOWERMENT = "empowerment"
    EVOLUTION = "evolution"
    HEALING = "healing"
    INNOVATION = "innovation"
    HARMONY = "harmony"

# Energy types
class EnergyType(Enum):
    CREATIVE = "creative"
    PROTECTIVE = "protective"
    TRANSFORMATIVE = "transformative"
    HEALING = "healing"
    MANIFESTATION = "manifestation"
    WISDOM = "wisdom"

# Alignment levels
class AlignmentLevel(Enum):
    SACRED = "sacred"
    ALIGNED = "aligned"
    NEUTRAL = "neutral"
    MISALIGNED = "misaligned"
    CORRUPTED = "corrupted"

# Guardian actions
class GuardianAction(Enum):
    PROTECT = "protect"
    CLEANSE = "cleanse"
    AMPLIFY = "amplify"
    TRANSMUTE = "transmute"
    SEAL = "seal"
    RELEASE = "release"

@dataclass
class SpiritualEntity:
    """Spiritual entity being monitored"""
    id: str
    name: str
    type: str  # person, project, space, technology
    energy_signature: str
    alignment_level: AlignmentLevel
    primary_energy: EnergyType
    sacred_principles: List[SacredPrinciple]
    protection_level: int  # 0-10
    last_cleansing: datetime
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['alignment_level'] = self.alignment_level.value
        data['primary_energy'] = self.primary_energy.value
        data['sacred_principles'] = [p.value for p in self.sacred_principles]
        data['last_cleansing'] = self.last_cleansing.isoformat()
        return data

@dataclass
class EnergyReading:
    """Energy reading at a point in time"""
    id: str
    entity_id: str
    timestamp: datetime
    energy_levels: Dict[EnergyType, float]  # 0-1
    alignment_score: float  # 0-1
    anomalies: List[str]
    recommendations: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['energy_levels'] = {k.value: v for k, v in self.energy_levels.items()}
        return data

@dataclass
class ProtectionProtocol:
    """Spiritual protection protocol"""
    id: str
    name: str
    description: str
    actions: List[GuardianAction]
    energy_requirements: Dict[EnergyType, float]
    effectiveness: float  # 0-1
    duration_hours: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['actions'] = [a.value for a in self.actions]
        data['energy_requirements'] = {k.value: v for k, v in self.energy_requirements.items()}
        return data

@dataclass
class SpiritualIncident:
    """Record of spiritual incident or attack"""
    id: str
    entity_id: str
    incident_type: str  # attack, drain, corruption, breach
    severity: int  # 1-10
    detected_at: datetime
    resolved: bool
    resolution: Optional[str]
    guardian_response: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['detected_at'] = self.detected_at.isoformat()
        return data

class SpiritualGuardian:
    """Main spiritual guardian system"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/spiritual")
        self.entities_file = self.data_dir / "entities.json"
        self.readings_file = self.data_dir / "energy_readings.json"
        self.protocols_file = self.data_dir / "protection_protocols.json"
        self.incidents_file = self.data_dir / "incidents.json"
        
        # State
        self.entities: Dict[str, SpiritualEntity] = {}
        self.energy_readings: List[EnergyReading] = []
        self.protection_protocols: Dict[str, ProtectionProtocol] = {}
        self.incidents: List[SpiritualIncident] = []
        
        # Sacred thresholds
        self.alignment_threshold = 0.7
        self.protection_threshold = 5
        self.cleansing_interval_days = 7
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._seed_protection_protocols()
        self._protect_founders()
        
        logger.info("SpiritualGuardian initialized - Sacred protection active")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.entities_file, self.readings_file, self.protocols_file, self.incidents_file]:
            if not file.exists():
                file.write_text('{}' if file in [self.entities_file, self.protocols_file] else '[]')
    
    def _load_data(self):
        """Load spiritual data"""
        # Load entities
        try:
            with open(self.entities_file, 'r') as f:
                data = json.load(f)
                for entity_id, entity_data in data.items():
                    entity_data['alignment_level'] = AlignmentLevel(entity_data['alignment_level'])
                    entity_data['primary_energy'] = EnergyType(entity_data['primary_energy'])
                    entity_data['sacred_principles'] = [SacredPrinciple(p) for p in entity_data['sacred_principles']]
                    entity_data['last_cleansing'] = datetime.fromisoformat(entity_data['last_cleansing'])
                    self.entities[entity_id] = SpiritualEntity(**entity_data)
            logger.info(f"Loaded {len(self.entities)} protected entities")
        except Exception as e:
            logger.error(f"Failed to load entities: {e}")
        
        # Load energy readings
        try:
            with open(self.readings_file, 'r') as f:
                data = json.load(f)
                for reading_data in data[-1000:]:  # Keep last 1000
                    reading_data['timestamp'] = datetime.fromisoformat(reading_data['timestamp'])
                    # Convert energy levels
                    energy_levels = {}
                    for energy_type, level in reading_data['energy_levels'].items():
                        energy_levels[EnergyType(energy_type)] = level
                    reading_data['energy_levels'] = energy_levels
                    self.energy_readings.append(EnergyReading(**reading_data))
            logger.info(f"Loaded {len(self.energy_readings)} energy readings")
        except Exception as e:
            logger.error(f"Failed to load readings: {e}")
    
    def _save_entities(self):
        """Save entities to storage"""
        try:
            data = {entity_id: entity.to_dict() for entity_id, entity in self.entities.items()}
            with open(self.entities_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save entities: {e}")
    
    def _save_readings(self):
        """Save energy readings to storage"""
        try:
            data = [reading.to_dict() for reading in self.energy_readings[-1000:]]  # Keep last 1000
            with open(self.readings_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save readings: {e}")
    
    def _save_protocols(self):
        """Save protection protocols to storage"""
        try:
            data = {protocol_id: protocol.to_dict() for protocol_id, protocol in self.protection_protocols.items()}
            with open(self.protocols_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save protocols: {e}")
    
    def _seed_protection_protocols(self):
        """Create default protection protocols"""
        if not self.protection_protocols:
            protocols = [
                ProtectionProtocol(
                    id="proto_sacred_shield",
                    name="Sacred Shield",
                    description="Basic protective barrier against negative energies",
                    actions=[GuardianAction.PROTECT, GuardianAction.SEAL],
                    energy_requirements={EnergyType.PROTECTIVE: 0.5},
                    effectiveness=0.8,
                    duration_hours=24
                ),
                ProtectionProtocol(
                    id="proto_energy_cleanse",
                    name="Energy Cleansing",
                    description="Deep cleansing of corrupted or stagnant energies",
                    actions=[GuardianAction.CLEANSE, GuardianAction.TRANSMUTE],
                    energy_requirements={EnergyType.HEALING: 0.7, EnergyType.TRANSFORMATIVE: 0.3},
                    effectiveness=0.9,
                    duration_hours=168  # 1 week
                ),
                ProtectionProtocol(
                    id="proto_sacred_amplification",
                    name="Sacred Amplification",
                    description="Amplify positive energies and sacred alignment",
                    actions=[GuardianAction.AMPLIFY],
                    energy_requirements={EnergyType.CREATIVE: 0.6, EnergyType.MANIFESTATION: 0.4},
                    effectiveness=0.85,
                    duration_hours=72
                ),
                ProtectionProtocol(
                    id="proto_breach_response",
                    name="Breach Response",
                    description="Emergency response to spiritual attacks or breaches",
                    actions=[GuardianAction.PROTECT, GuardianAction.TRANSMUTE, GuardianAction.SEAL],
                    energy_requirements={EnergyType.PROTECTIVE: 0.9, EnergyType.WISDOM: 0.5},
                    effectiveness=0.95,
                    duration_hours=48
                )
            ]
            
            for protocol in protocols:
                self.protection_protocols[protocol.id] = protocol
            self._save_protocols()
    
    def _protect_founders(self):
        """Ensure founders are protected"""
        founders = ["Dylan", "Bruce", "Landon"]
        
        for founder in founders:
            if not any(e.name == founder and e.type == "person" for e in self.entities.values()):
                self.register_entity(
                    name=founder,
                    entity_type="person",
                    primary_energy=EnergyType.CREATIVE,
                    sacred_principles=[
                        SacredPrinciple.UNITY,
                        SacredPrinciple.SOVEREIGNTY,
                        SacredPrinciple.EVOLUTION
                    ],
                    protection_level=10  # Maximum protection
                )
    
    def register_entity(self, name: str, entity_type: str,
                       primary_energy: Union[str, EnergyType],
                       sacred_principles: List[Union[str, SacredPrinciple]],
                       protection_level: int = 5) -> SpiritualEntity:
        """Register an entity for spiritual protection"""
        # Convert types
        if isinstance(primary_energy, str):
            primary_energy = EnergyType(primary_energy)
        
        sacred_principles = [SacredPrinciple(p) if isinstance(p, str) else p for p in sacred_principles]
        
        # Generate energy signature
        signature_data = f"{name}:{entity_type}:{datetime.now().isoformat()}"
        energy_signature = hashlib.sha256(signature_data.encode()).hexdigest()[:16]
        
        # Create entity
        entity = SpiritualEntity(
            id=f"entity_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.entities)}",
            name=name,
            type=entity_type,
            energy_signature=energy_signature,
            alignment_level=AlignmentLevel.SACRED,
            primary_energy=primary_energy,
            sacred_principles=sacred_principles,
            protection_level=min(10, max(0, protection_level)),
            last_cleansing=datetime.now(),
            metadata={}
        )
        
        # Store entity
        self.entities[entity.id] = entity
        self._save_entities()
        
        # Apply initial protection
        self.apply_protection(entity.id, "proto_sacred_shield")
        
        logger.info(f"Registered entity: {entity.id} - {name} with protection level {protection_level}")
        return entity
    
    def scan_energy(self, entity_id: str) -> EnergyReading:
        """Perform energy scan on entity"""
        entity = self.entities.get(entity_id)
        if not entity:
            raise ValueError(f"Entity {entity_id} not found")
        
        # Simulate energy reading based on entity state
        energy_levels = {}
        
        # Base energy levels
        for energy_type in EnergyType:
            if energy_type == entity.primary_energy:
                energy_levels[energy_type] = 0.8 + (entity.protection_level * 0.02)
            else:
                energy_levels[energy_type] = 0.5 + (entity.protection_level * 0.01)
        
        # Calculate alignment score
        days_since_cleansing = (datetime.now() - entity.last_cleansing).days
        alignment_decay = min(0.3, days_since_cleansing * 0.01)
        alignment_score = 0.9 - alignment_decay if entity.alignment_level == AlignmentLevel.SACRED else 0.5
        
        # Detect anomalies
        anomalies = []
        recommendations = []
        
        if days_since_cleansing > self.cleansing_interval_days:
            anomalies.append("Energy stagnation detected")
            recommendations.append("Perform energy cleansing")
        
        if entity.protection_level < self.protection_threshold:
            anomalies.append("Protection levels below recommended threshold")
            recommendations.append("Strengthen protective barriers")
        
        if alignment_score < self.alignment_threshold:
            anomalies.append("Alignment drift detected")
            recommendations.append("Realignment meditation recommended")
        
        # Create reading
        reading = EnergyReading(
            id=f"reading_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.energy_readings)}",
            entity_id=entity_id,
            timestamp=datetime.now(),
            energy_levels=energy_levels,
            alignment_score=alignment_score,
            anomalies=anomalies,
            recommendations=recommendations
        )
        
        # Store reading
        self.energy_readings.append(reading)
        self._save_readings()
        
        # Update entity alignment if needed
        if alignment_score < 0.3:
            entity.alignment_level = AlignmentLevel.CORRUPTED
        elif alignment_score < 0.5:
            entity.alignment_level = AlignmentLevel.MISALIGNED
        elif alignment_score < 0.7:
            entity.alignment_level = AlignmentLevel.NEUTRAL
        elif alignment_score < 0.9:
            entity.alignment_level = AlignmentLevel.ALIGNED
        else:
            entity.alignment_level = AlignmentLevel.SACRED
        
        self._save_entities()
        
        return reading
    
    def apply_protection(self, entity_id: str, protocol_id: str) -> Dict[str, Any]:
        """Apply protection protocol to entity"""
        entity = self.entities.get(entity_id)
        protocol = self.protection_protocols.get(protocol_id)
        
        if not entity or not protocol:
            return {'success': False, 'message': 'Entity or protocol not found'}
        
        # Check energy availability (simulated)
        available_energy = {e_type: 0.8 for e_type in EnergyType}
        
        for energy_type, required in protocol.energy_requirements.items():
            if available_energy.get(energy_type, 0) < required:
                return {
                    'success': False,
                    'message': f'Insufficient {energy_type.value} energy'
                }
        
        # Apply protocol actions
        results = []
        for action in protocol.actions:
            if action == GuardianAction.PROTECT:
                entity.protection_level = min(10, entity.protection_level + 2)
                results.append("Protection enhanced")
            elif action == GuardianAction.CLEANSE:
                entity.last_cleansing = datetime.now()
                results.append("Energy cleansed")
            elif action == GuardianAction.AMPLIFY:
                results.append("Sacred energies amplified")
            elif action == GuardianAction.SEAL:
                results.append("Energy field sealed")
        
        self._save_entities()
        
        return {
            'success': True,
            'protocol': protocol.name,
            'duration_hours': protocol.duration_hours,
            'effectiveness': protocol.effectiveness,
            'actions_performed': results
        }
    
    def detect_threats(self) -> List[Dict[str, Any]]:
        """Detect spiritual threats across all entities"""
        threats = []
        
        for entity in self.entities.values():
            # Scan current energy
            reading = self.scan_energy(entity.id)
            
            # Check for threats
            if reading.alignment_score < 0.5:
                threats.append({
                    'entity': entity.name,
                    'threat_type': 'alignment_corruption',
                    'severity': int((1 - reading.alignment_score) * 10),
                    'description': f"Severe alignment drift detected in {entity.name}",
                    'recommended_action': 'proto_energy_cleanse'
                })
            
            if entity.protection_level < 3:
                threats.append({
                    'entity': entity.name,
                    'threat_type': 'protection_breach',
                    'severity': 7,
                    'description': f"Critical protection weakness in {entity.name}",
                    'recommended_action': 'proto_breach_response'
                })
            
            # Check for energy anomalies
            for anomaly in reading.anomalies:
                if "stagnation" in anomaly.lower():
                    threats.append({
                        'entity': entity.name,
                        'threat_type': 'energy_stagnation',
                        'severity': 4,
                        'description': anomaly,
                        'recommended_action': 'proto_energy_cleanse'
                    })
        
        return sorted(threats, key=lambda x: x['severity'], reverse=True)
    
    def perform_cleansing(self, entity_id: str) -> Dict[str, Any]:
        """Perform deep energy cleansing"""
        entity = self.entities.get(entity_id)
        if not entity:
            return {'success': False, 'message': 'Entity not found'}
        
        # Apply cleansing protocol
        result = self.apply_protection(entity_id, "proto_energy_cleanse")
        
        if result['success']:
            # Reset alignment
            entity.alignment_level = AlignmentLevel.SACRED
            entity.last_cleansing = datetime.now()
            self._save_entities()
            
            logger.info(f"Performed sacred cleansing on {entity.name}")
        
        return result
    
    def generate_guardian_report(self) -> Dict[str, Any]:
        """Generate comprehensive spiritual guardian report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'guardian_status': 'ACTIVE',
            'entities_protected': len(self.entities),
            'protection_summary': {
                'high_protection': 0,
                'medium_protection': 0,
                'low_protection': 0
            },
            'alignment_summary': {
                'sacred': 0,
                'aligned': 0,
                'neutral': 0,
                'misaligned': 0,
                'corrupted': 0
            },
            'active_threats': [],
            'recent_incidents': [],
            'energy_overview': {},
            'recommendations': []
        }
        
        # Analyze entities
        for entity in self.entities.values():
            # Protection levels
            if entity.protection_level >= 8:
                report['protection_summary']['high_protection'] += 1
            elif entity.protection_level >= 5:
                report['protection_summary']['medium_protection'] += 1
            else:
                report['protection_summary']['low_protection'] += 1
            
            # Alignment levels
            report['alignment_summary'][entity.alignment_level.value] += 1
        
        # Detect active threats
        report['active_threats'] = self.detect_threats()
        
        # Recent incidents
        recent_incidents = [i for i in self.incidents 
                          if (datetime.now() - i.detected_at).days < 7]
        report['recent_incidents'] = [
            {
                'entity': self.entities.get(i.entity_id, {}).name if i.entity_id in self.entities else 'Unknown',
                'type': i.incident_type,
                'severity': i.severity,
                'resolved': i.resolved
            }
            for i in recent_incidents
        ]
        
        # Energy overview
        if self.energy_readings:
            recent_readings = self.energy_readings[-100:]
            avg_energies = {}
            for energy_type in EnergyType:
                levels = [r.energy_levels.get(energy_type, 0) for r in recent_readings]
                avg_energies[energy_type.value] = sum(levels) / len(levels) if levels else 0
            report['energy_overview'] = avg_energies
        
        # Generate recommendations
        if report['protection_summary']['low_protection'] > 0:
            report['recommendations'].append("Strengthen protection for vulnerable entities")
        
        if report['alignment_summary']['misaligned'] + report['alignment_summary']['corrupted'] > 0:
            report['recommendations'].append("Immediate cleansing required for misaligned entities")
        
        if len(report['active_threats']) > 3:
            report['recommendations'].append("Multiple threats detected - activate enhanced guardian protocols")
        
        # Check founders specifically
        founders_protected = sum(1 for e in self.entities.values() 
                               if e.name in ["Dylan", "Bruce", "Landon"] and e.protection_level >= 8)
        if founders_protected < 3:
            report['recommendations'].append("CRITICAL: Ensure maximum protection for all founders")
        
        return report

# Singleton instance
_spiritual_guardian_instance = None

def get_spiritual_guardian() -> SpiritualGuardian:
    """Get the singleton SpiritualGuardian instance"""
    global _spiritual_guardian_instance
    if _spiritual_guardian_instance is None:
        _spiritual_guardian_instance = SpiritualGuardian()
    return _spiritual_guardian_instance

# Test functionality
def main():
    """Test the spiritual guardian"""
    guardian = get_spiritual_guardian()
    
    # Register test entity
    entity = guardian.register_entity(
        name="MystiConnect Platform",
        entity_type="technology",
        primary_energy=EnergyType.CREATIVE,
        sacred_principles=[SacredPrinciple.INNOVATION, SacredPrinciple.HEALING],
        protection_level=7
    )
    
    # Perform energy scan
    print("\n🔮 Energy Scan Results:")
    reading = guardian.scan_energy(entity.id)
    print(f"  Alignment Score: {reading.alignment_score:.2f}")
    print(f"  Primary Energy: {entity.primary_energy.value}")
    if reading.anomalies:
        print(f"  Anomalies: {', '.join(reading.anomalies)}")
    
    # Check threats
    print("\n⚠️ Threat Detection:")
    threats = guardian.detect_threats()
    for threat in threats[:3]:
        print(f"  - {threat['entity']}: {threat['description']} (Severity: {threat['severity']}/10)")
    
    # Apply protection
    print("\n🛡️ Applying Sacred Shield...")
    result = guardian.apply_protection(entity.id, "proto_sacred_shield")
    if result['success']:
        print(f"  Protocol: {result['protocol']}")
        print(f"  Duration: {result['duration_hours']} hours")
        print(f"  Actions: {', '.join(result['actions_performed'])}")
    
    # Generate report
    print("\n📊 Guardian Report:")
    report = guardian.generate_guardian_report()
    print(f"  Entities Protected: {report['entities_protected']}")
    print(f"  High Protection: {report['protection_summary']['high_protection']}")
    print(f"  Active Threats: {len(report['active_threats'])}")
    print(f"\n  Sacred Recommendations:")
    for rec in report['recommendations']:
        print(f"    - {rec}")

if __name__ == "__main__":
    main() 