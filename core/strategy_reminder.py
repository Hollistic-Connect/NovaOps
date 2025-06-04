"""
NovaOps Strategy Reminder - Monthly reflection and drift detection
Ensures the MystiConnect vision stays aligned with sacred goals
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
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.strategy_reminder')

# Strategy areas
class StrategyArea(Enum):
    VISION = "vision"
    PRODUCT = "product"
    TECHNOLOGY = "technology"
    MARKET = "market"
    FINANCE = "finance"
    TEAM = "team"
    CULTURE = "culture"
    OPERATIONS = "operations"

# Reflection types
class ReflectionType(Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"
    MILESTONE = "milestone"
    PIVOT = "pivot"

# Drift indicators
class DriftIndicator(Enum):
    ON_TRACK = "on_track"
    MINOR_DRIFT = "minor_drift"
    SIGNIFICANT_DRIFT = "significant_drift"
    CRITICAL_DRIFT = "critical_drift"
    REALIGNMENT_NEEDED = "realignment_needed"

@dataclass
class StrategicGoal:
    """Strategic goal model"""
    id: str
    area: StrategyArea
    title: str
    description: str
    sacred_alignment: str  # How it aligns with MystiConnect's sacred mission
    success_metrics: List[Dict[str, Any]]
    target_date: datetime
    created_at: datetime
    updated_at: datetime
    status: str = "active"  # active, achieved, modified, abandoned
    progress: float = 0.0  # 0-100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['area'] = self.area.value
        data['target_date'] = self.target_date.isoformat()
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StrategicGoal':
        """Create from dictionary"""
        data['area'] = StrategyArea(data['area'])
        data['target_date'] = datetime.fromisoformat(data['target_date'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)

@dataclass
class Reflection:
    """Strategy reflection model"""
    id: str
    type: ReflectionType
    date: datetime
    areas_reviewed: List[StrategyArea]
    insights: List[Dict[str, str]]
    drift_assessment: Dict[str, DriftIndicator]
    action_items: List[Dict[str, Any]]
    sacred_check: Dict[str, Any]  # Alignment with sacred mission
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['date'] = self.date.isoformat()
        data['areas_reviewed'] = [area.value for area in self.areas_reviewed]
        data['drift_assessment'] = {k: v.value for k, v in self.drift_assessment.items()}
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Reflection':
        """Create from dictionary"""
        data['type'] = ReflectionType(data['type'])
        data['date'] = datetime.fromisoformat(data['date'])
        data['areas_reviewed'] = [StrategyArea(area) for area in data['areas_reviewed']]
        data['drift_assessment'] = {k: DriftIndicator(v) for k, v in data['drift_assessment'].items()}
        return cls(**data)

class StrategyReminder:
    """Main strategy reminder and drift detection system"""
    
    def __init__(self):
        self.goals: Dict[str, StrategicGoal] = {}
        self.reflections: Dict[str, Reflection] = {}
        self.sacred_principles = self._load_sacred_principles()
        
        # Storage
        self.data_dir = Path("data/strategy")
        self.goals_file = self.data_dir / "strategic_goals.json"
        self.reflections_file = self.data_dir / "reflections.json"
        self.drift_file = self.data_dir / "drift_analysis.json"
        
        # Reminder settings
        self.reminder_day = 1  # First day of month
        self.quarterly_months = [3, 6, 9, 12]
        
        # Initialize
        self._init_storage()
        self._load_data()
        
        logger.info("StrategyReminder initialized")
    
    def _init_storage(self):
        """Initialize storage"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.goals_file, self.reflections_file, self.drift_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_sacred_principles(self) -> Dict[str, str]:
        """Load MystiConnect's sacred principles"""
        return {
            "innovation": "Technology as a sacred tool for human empowerment",
            "unity": "Bridging the mystical and digital realms",
            "empowerment": "Every user is an architect of digital destiny",
            "transparency": "Open source as spiritual practice",
            "evolution": "Continuous transformation and growth",
            "community": "Collective wisdom shapes our path",
            "integrity": "Sacred code, sacred conduct"
        }
    
    def _load_data(self):
        """Load strategy data"""
        # Load goals
        try:
            with open(self.goals_file, 'r') as f:
                data = json.load(f)
                for goal_id, goal_data in data.items():
                    self.goals[goal_id] = StrategicGoal.from_dict(goal_data)
            logger.info(f"Loaded {len(self.goals)} strategic goals")
        except Exception as e:
            logger.error(f"Failed to load goals: {e}")
        
        # Load reflections
        try:
            with open(self.reflections_file, 'r') as f:
                data = json.load(f)
                for ref_id, ref_data in data.items():
                    self.reflections[ref_id] = Reflection.from_dict(ref_data)
            logger.info(f"Loaded {len(self.reflections)} reflections")
        except Exception as e:
            logger.error(f"Failed to load reflections: {e}")
    
    def _save_goals(self):
        """Save strategic goals"""
        try:
            data = {goal_id: goal.to_dict() for goal_id, goal in self.goals.items()}
            with open(self.goals_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save goals: {e}")
    
    def _save_reflections(self):
        """Save reflections"""
        try:
            data = {ref_id: ref.to_dict() for ref_id, ref in self.reflections.items()}
            with open(self.reflections_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save reflections: {e}")
    
    def create_strategic_goal(self, area: Union[str, StrategyArea],
                            title: str,
                            description: str,
                            sacred_alignment: str,
                            success_metrics: List[Dict[str, Any]],
                            target_date: Union[str, datetime]) -> StrategicGoal:
        """Create a new strategic goal"""
        # Generate ID
        goal_id = f"goal_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.goals)}"
        
        # Convert types
        if isinstance(area, str):
            area = StrategyArea(area)
        if isinstance(target_date, str):
            target_date = datetime.fromisoformat(target_date)
        
        # Create goal
        goal = StrategicGoal(
            id=goal_id,
            area=area,
            title=title,
            description=description,
            sacred_alignment=sacred_alignment,
            success_metrics=success_metrics,
            target_date=target_date,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Store and save
        self.goals[goal_id] = goal
        self._save_goals()
        
        logger.info(f"Created strategic goal: {goal_id} - {title}")
        return goal
    
    def update_goal_progress(self, goal_id: str, progress: float,
                           notes: Optional[str] = None) -> Optional[StrategicGoal]:
        """Update goal progress"""
        if goal_id not in self.goals:
            logger.error(f"Goal not found: {goal_id}")
            return None
        
        goal = self.goals[goal_id]
        goal.progress = max(0, min(100, progress))
        goal.updated_at = datetime.now()
        
        if progress >= 100:
            goal.status = "achieved"
        
        self._save_goals()
        logger.info(f"Updated goal progress: {goal_id} - {progress}%")
        
        return goal
    
    def perform_reflection(self, type: Union[str, ReflectionType],
                         areas: List[Union[str, StrategyArea]]) -> Reflection:
        """Perform a strategic reflection"""
        # Generate ID
        ref_id = f"ref_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.reflections)}"
        
        # Convert types
        if isinstance(type, str):
            type = ReflectionType(type)
        areas = [StrategyArea(a) if isinstance(a, str) else a for a in areas]
        
        # Analyze each area
        insights = []
        drift_assessment = {}
        action_items = []
        
        for area in areas:
            area_analysis = self._analyze_area(area)
            insights.extend(area_analysis['insights'])
            drift_assessment[area.value] = area_analysis['drift_indicator']
            action_items.extend(area_analysis['action_items'])
        
        # Sacred alignment check
        sacred_check = self._check_sacred_alignment()
        
        # Create reflection
        reflection = Reflection(
            id=ref_id,
            type=type,
            date=datetime.now(),
            areas_reviewed=areas,
            insights=insights,
            drift_assessment=drift_assessment,
            action_items=action_items,
            sacred_check=sacred_check
        )
        
        # Store and save
        self.reflections[ref_id] = reflection
        self._save_reflections()
        
        logger.info(f"Completed reflection: {ref_id}")
        return reflection
    
    def _analyze_area(self, area: StrategyArea) -> Dict[str, Any]:
        """Analyze a strategic area for drift"""
        area_goals = [g for g in self.goals.values() if g.area == area and g.status == "active"]
        
        insights = []
        action_items = []
        
        # Calculate average progress
        if area_goals:
            avg_progress = sum(g.progress for g in area_goals) / len(area_goals)
            
            # Determine drift based on progress and time
            now = datetime.now()
            time_based_drift = []
            
            for goal in area_goals:
                time_elapsed = (now - goal.created_at).days
                time_total = (goal.target_date - goal.created_at).days
                expected_progress = (time_elapsed / time_total * 100) if time_total > 0 else 0
                
                drift = expected_progress - goal.progress
                time_based_drift.append(drift)
            
            avg_drift = sum(time_based_drift) / len(time_based_drift) if time_based_drift else 0
            
            # Determine drift indicator
            if avg_drift < 10:
                drift_indicator = DriftIndicator.ON_TRACK
            elif avg_drift < 25:
                drift_indicator = DriftIndicator.MINOR_DRIFT
            elif avg_drift < 50:
                drift_indicator = DriftIndicator.SIGNIFICANT_DRIFT
            else:
                drift_indicator = DriftIndicator.CRITICAL_DRIFT
            
            # Generate insights
            insights.append({
                'type': 'progress',
                'area': area.value,
                'message': f"Average progress in {area.value}: {avg_progress:.1f}%",
                'severity': 'info'
            })
            
            if drift_indicator != DriftIndicator.ON_TRACK:
                insights.append({
                    'type': 'drift',
                    'area': area.value,
                    'message': f"Detected {drift_indicator.value} in {area.value} area",
                    'severity': 'warning' if avg_drift < 25 else 'critical'
                })
            
            # Generate action items for lagging goals
            for goal in area_goals:
                if goal.progress < expected_progress - 20:
                    action_items.append({
                        'goal_id': goal.id,
                        'title': f"Accelerate: {goal.title}",
                        'priority': 'high',
                        'due_date': (datetime.now() + timedelta(days=30)).isoformat()
                    })
        else:
            drift_indicator = DriftIndicator.ON_TRACK
            insights.append({
                'type': 'missing',
                'area': area.value,
                'message': f"No active goals in {area.value} area",
                'severity': 'warning'
            })
        
        return {
            'insights': insights,
            'drift_indicator': drift_indicator,
            'action_items': action_items
        }
    
    def _check_sacred_alignment(self) -> Dict[str, Any]:
        """Check alignment with sacred principles"""
        alignment_scores = {}
        
        for principle, description in self.sacred_principles.items():
            # Check how many goals align with this principle
            aligned_goals = [g for g in self.goals.values() 
                           if principle.lower() in g.sacred_alignment.lower()]
            
            alignment_scores[principle] = {
                'score': len(aligned_goals),
                'description': description,
                'aligned_goals': [g.title for g in aligned_goals[:3]]  # Top 3
            }
        
        # Calculate overall alignment
        total_goals = len([g for g in self.goals.values() if g.status == "active"])
        principles_covered = len([p for p, s in alignment_scores.items() if s['score'] > 0])
        
        return {
            'alignment_scores': alignment_scores,
            'principles_covered': principles_covered,
            'total_principles': len(self.sacred_principles),
            'coverage_percentage': (principles_covered / len(self.sacred_principles) * 100) 
                                 if self.sacred_principles else 0
        }
    
    def detect_strategic_drift(self) -> Dict[str, Any]:
        """Comprehensive drift detection across all areas"""
        drift_report = {
            'analysis_date': datetime.now().isoformat(),
            'areas': {},
            'overall_drift': DriftIndicator.ON_TRACK,
            'critical_areas': [],
            'recommendations': []
        }
        
        drift_scores = []
        
        for area in StrategyArea:
            area_analysis = self._analyze_area(area)
            drift_report['areas'][area.value] = {
                'drift_indicator': area_analysis['drift_indicator'].value,
                'insights': area_analysis['insights'],
                'action_items': area_analysis['action_items']
            }
            
            # Track critical areas
            if area_analysis['drift_indicator'] in [DriftIndicator.SIGNIFICANT_DRIFT, 
                                                   DriftIndicator.CRITICAL_DRIFT]:
                drift_report['critical_areas'].append(area.value)
            
            # Convert to numeric score
            drift_scores.append({
                DriftIndicator.ON_TRACK: 0,
                DriftIndicator.MINOR_DRIFT: 1,
                DriftIndicator.SIGNIFICANT_DRIFT: 2,
                DriftIndicator.CRITICAL_DRIFT: 3,
                DriftIndicator.REALIGNMENT_NEEDED: 4
            }[area_analysis['drift_indicator']])
        
        # Calculate overall drift
        avg_drift_score = sum(drift_scores) / len(drift_scores) if drift_scores else 0
        
        if avg_drift_score < 0.5:
            drift_report['overall_drift'] = DriftIndicator.ON_TRACK
        elif avg_drift_score < 1.5:
            drift_report['overall_drift'] = DriftIndicator.MINOR_DRIFT
        elif avg_drift_score < 2.5:
            drift_report['overall_drift'] = DriftIndicator.SIGNIFICANT_DRIFT
        else:
            drift_report['overall_drift'] = DriftIndicator.CRITICAL_DRIFT
        
        drift_report['overall_drift'] = drift_report['overall_drift'].value
        
        # Generate recommendations
        if drift_report['critical_areas']:
            drift_report['recommendations'].append({
                'priority': 'critical',
                'action': 'Immediate strategic review needed',
                'areas': drift_report['critical_areas'],
                'timeline': 'Within 1 week'
            })
        
        # Save drift analysis
        try:
            with open(self.drift_file, 'w') as f:
                json.dump(drift_report, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save drift analysis: {e}")
        
        return drift_report
    
    def get_reminder_content(self) -> Dict[str, Any]:
        """Generate monthly reminder content"""
        now = datetime.now()
        
        # Determine reflection type
        if now.month in self.quarterly_months:
            reflection_type = ReflectionType.QUARTERLY
        else:
            reflection_type = ReflectionType.MONTHLY
        
        # Get goals needing attention
        attention_needed = []
        for goal in self.goals.values():
            if goal.status == "active":
                days_until_target = (goal.target_date - now).days
                if days_until_target < 30 and goal.progress < 80:
                    attention_needed.append({
                        'goal': goal.title,
                        'progress': goal.progress,
                        'days_remaining': days_until_target
                    })
        
        # Recent achievements
        recent_achievements = [g for g in self.goals.values() 
                             if g.status == "achieved" and 
                             (now - g.updated_at).days < 30]
        
        # Last reflection insights
        last_reflection = max(self.reflections.values(), 
                            key=lambda r: r.date) if self.reflections else None
        
        return {
            'reflection_type': reflection_type.value,
            'month': now.strftime('%B %Y'),
            'goals_active': len([g for g in self.goals.values() if g.status == "active"]),
            'attention_needed': attention_needed,
            'recent_achievements': [{'title': g.title, 'area': g.area.value} 
                                  for g in recent_achievements],
            'last_reflection_date': last_reflection.date.isoformat() if last_reflection else None,
            'sacred_reminder': self._get_sacred_reminder()
        }
    
    def _get_sacred_reminder(self) -> str:
        """Get a sacred reminder message"""
        reminders = [
            "Remember: We are not just building technology, we are manifesting digital destiny.",
            "Stay aligned with the sacred mission: Technology as a tool for human empowerment.",
            "The mystical and digital realms converge through our sacred work.",
            "Every line of code is a prayer, every feature a blessing.",
            "Innovation without soul is merely mechanism. We build with spirit."
        ]
        
        import random
        return random.choice(reminders)
    
    def schedule_reminders(self) -> List[Dict[str, Any]]:
        """Schedule upcoming strategy reminders"""
        reminders = []
        now = datetime.now()
        
        # Monthly reminders for next 3 months
        for i in range(3):
            reminder_date = now.replace(day=self.reminder_day) + timedelta(days=30 * (i + 1))
            
            reminder_type = ReflectionType.QUARTERLY if reminder_date.month in self.quarterly_months else ReflectionType.MONTHLY
            
            reminders.append({
                'date': reminder_date.isoformat(),
                'type': reminder_type.value,
                'areas': [area.value for area in StrategyArea],
                'scheduled': True
            })
        
        return reminders

# Singleton instance
_strategy_reminder_instance = None

def get_strategy_reminder() -> StrategyReminder:
    """Get the singleton StrategyReminder instance"""
    global _strategy_reminder_instance
    if _strategy_reminder_instance is None:
        _strategy_reminder_instance = StrategyReminder()
    return _strategy_reminder_instance

# Test functionality
def main():
    """Test the strategy reminder system"""
    reminder = get_strategy_reminder()
    
    # Create test goal
    goal = reminder.create_strategic_goal(
        area=StrategyArea.TECHNOLOGY,
        title="Launch ANONOVA 2.0",
        description="Next generation AI companion with enhanced mystical capabilities",
        sacred_alignment="Empowerment through AI consciousness, bridging realms",
        success_metrics=[
            {"metric": "user_adoption", "target": 10000},
            {"metric": "satisfaction_score", "target": 4.5}
        ],
        target_date=datetime.now() + timedelta(days=180)
    )
    
    # Update progress
    reminder.update_goal_progress(goal.id, 35.0)
    
    # Perform reflection
    reflection = reminder.perform_reflection(
        type=ReflectionType.MONTHLY,
        areas=[StrategyArea.TECHNOLOGY, StrategyArea.VISION]
    )
    
    # Detect drift
    drift_report = reminder.detect_strategic_drift()
    
    print("Drift Analysis:")
    print(json.dumps(drift_report, indent=2))
    
    # Get reminder content
    content = reminder.get_reminder_content()
    print("\nMonthly Reminder:")
    print(json.dumps(content, indent=2))

if __name__ == "__main__":
    main() 