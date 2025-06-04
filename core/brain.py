"""
NovaOps Brain - Central orchestration and intelligence system
Coordinates all NovaOps modules for unified autonomous operations
"""

import os
import json
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import schedule
import threading
import time
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.brain')

# Import all NovaOps modules
from .memory import Memory
from .permissions import PermissionsManager
from .knowledge_manager import KnowledgeManager
from .task_manager import get_task_manager, TaskStatus, TaskPriority
from core.finance_controller import get_finance_controller, TransactionType
from core.diagnostics_engine import get_diagnostics_engine, MetricType, HealthStatus
from core.legal_tracker import get_legal_tracker, ComplianceStatus
from core.comms_assistant import get_comms_assistant, EmailCategory, MystiTone
from integrations.gmail_api import get_gmail_api
from core.strategy_reminder import get_strategy_reminder, StrategyArea, DriftIndicator
from core.global_scanner import get_global_scanner, SourceType, Relevance
from core.brand_ai import get_brand_ai, ContentType, ComplianceLevel

# Command types
class CommandType(Enum):
    STATUS = "status"
    EXECUTE = "execute"
    SCHEDULE = "schedule"
    ANALYZE = "analyze"
    REPORT = "report"
    SYNC = "sync"
    ALERT = "alert"
    CONFIGURE = "configure"

# Automation types
class AutomationType(Enum):
    DAILY_CHECK = "daily_check"
    WEEKLY_REPORT = "weekly_report"
    MONTHLY_REFLECTION = "monthly_reflection"
    COMPLIANCE_SCAN = "compliance_scan"
    FINANCIAL_SYNC = "financial_sync"
    INTELLIGENCE_SCAN = "intelligence_scan"
    HEALTH_CHECK = "health_check"
    BRAND_AUDIT = "brand_audit"

@dataclass
class BrainEvent:
    """Event in the brain system"""
    id: str
    type: str
    module: str
    action: str
    data: Dict[str, Any]
    timestamp: datetime
    status: str = "pending"
    result: Optional[Any] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class ModuleStatus:
    """Status of a module"""
    name: str
    active: bool
    last_action: Optional[datetime]
    health: str
    metrics: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        if data['last_action']:
            data['last_action'] = data['last_action'].isoformat()
        return data

class NovaOpsBrain:
    """Central brain for NovaOps orchestration"""
    
    def __init__(self):
        # Module references
        self.modules = {
            'task_manager': get_task_manager(),
            'finance_controller': get_finance_controller(),
            'diagnostics_engine': get_diagnostics_engine(),
            'legal_tracker': get_legal_tracker(),
            'comms_assistant': get_comms_assistant(),
            'gmail_api': get_gmail_api(),
            'strategy_reminder': get_strategy_reminder(),
            'global_scanner': get_global_scanner(),
            'brand_ai': get_brand_ai()
        }
        
        # Storage
        self.data_dir = Path("data/brain")
        self.events_file = self.data_dir / "brain_events.json"
        self.automations_file = self.data_dir / "automations.json"
        self.config_file = self.data_dir / "brain_config.json"
        
        # State
        self.events: List[BrainEvent] = []
        self.automations: Dict[str, Dict[str, Any]] = {}
        self.config: Dict[str, Any] = {}
        self.scheduler_thread = None
        self.running = False
        
        # Command routing
        self.command_routes = {
            'task': self._handle_task_command,
            'finance': self._handle_finance_command,
            'legal': self._handle_legal_command,
            'comms': self._handle_comms_command,
            'strategy': self._handle_strategy_command,
            'intel': self._handle_intel_command,
            'brand': self._handle_brand_command,
            'health': self._handle_health_command
        }
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._setup_default_automations()
        
        logger.info("NovaOps Brain initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.events_file, self.automations_file, self.config_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_data(self):
        """Load brain data"""
        # Load events
        try:
            with open(self.events_file, 'r') as f:
                content = f.read()
                if content:
                    events_data = json.load(f)
                    for event_data in events_data[-1000:]:  # Keep last 1000 events
                        event_data['timestamp'] = datetime.fromisoformat(event_data['timestamp'])
                        self.events.append(BrainEvent(**event_data))
            logger.info(f"Loaded {len(self.events)} brain events")
        except Exception as e:
            logger.error(f"Failed to load events: {e}")
        
        # Load automations
        try:
            with open(self.automations_file, 'r') as f:
                content = f.read()
                if content:
                    self.automations = json.load(f)
            logger.info(f"Loaded {len(self.automations)} automations")
        except Exception as e:
            logger.error(f"Failed to load automations: {e}")
        
        # Load config
        try:
            with open(self.config_file, 'r') as f:
                content = f.read()
                if content:
                    self.config = json.load(f)
            logger.info("Loaded brain configuration")
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
    
    def _save_events(self):
        """Save brain events"""
        try:
            events_data = [event.to_dict() for event in self.events[-1000:]]
            with open(self.events_file, 'w') as f:
                json.dump(events_data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save events: {e}")
    
    def _save_automations(self):
        """Save automations"""
        try:
            with open(self.automations_file, 'w') as f:
                json.dump(self.automations, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save automations: {e}")
    
    def _save_config(self):
        """Save configuration"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
    
    def _setup_default_automations(self):
        """Setup default automation schedules"""
        default_automations = {
            AutomationType.DAILY_CHECK.value: {
                'schedule': '09:00',
                'enabled': True,
                'actions': ['health_check', 'task_review', 'compliance_check']
            },
            AutomationType.WEEKLY_REPORT.value: {
                'schedule': 'monday 10:00',
                'enabled': True,
                'actions': ['generate_weekly_report', 'send_report']
            },
            AutomationType.MONTHLY_REFLECTION.value: {
                'schedule': 'monthly 1st 11:00',
                'enabled': True,
                'actions': ['strategy_reflection', 'drift_analysis']
            },
            AutomationType.COMPLIANCE_SCAN.value: {
                'schedule': 'daily 08:00',
                'enabled': True,
                'actions': ['legal_compliance_check', 'generate_alerts']
            },
            AutomationType.INTELLIGENCE_SCAN.value: {
                'schedule': 'hourly',
                'enabled': True,
                'actions': ['scan_external_intel', 'process_critical']
            },
            AutomationType.BRAND_AUDIT.value: {
                'schedule': 'weekly',
                'enabled': True,
                'actions': ['audit_communications', 'brand_compliance']
            }
        }
        
        # Merge with existing automations
        for auto_type, config in default_automations.items():
            if auto_type not in self.automations:
                self.automations[auto_type] = config
        
        self._save_automations()
    
    def _log_event(self, module: str, action: str, data: Dict[str, Any], 
                   status: str = "completed", result: Any = None, error: str = None) -> BrainEvent:
        """Log a brain event"""
        event = BrainEvent(
            id=f"event_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.events)}",
            type="module_action",
            module=module,
            action=action,
            data=data,
            timestamp=datetime.now(),
            status=status,
            result=result,
            error=error
        )
        
        self.events.append(event)
        self._save_events()
        
        return event
    
    async def execute_command(self, command: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a brain command"""
        params = params or {}
        
        # Parse command
        parts = command.split('.')
        if len(parts) < 2:
            return {
                'success': False,
                'error': 'Invalid command format. Use: module.action'
            }
        
        module = parts[0]
        action = '.'.join(parts[1:])
        
        # Route to appropriate handler
        if module in self.command_routes:
            try:
                result = await self.command_routes[module](action, params)
                self._log_event(module, action, params, "completed", result)
                return {
                    'success': True,
                    'module': module,
                    'action': action,
                    'result': result
                }
            except Exception as e:
                self._log_event(module, action, params, "failed", None, str(e))
                return {
                    'success': False,
                    'error': str(e)
                }
        else:
            return {
                'success': False,
                'error': f'Unknown module: {module}'
            }
    
    async def _handle_task_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle task manager commands"""
        tm = self.modules['task_manager']
        
        if action == 'create':
            return tm.create_task(**params)
        elif action == 'update':
            return tm.update_task(**params)
        elif action == 'list':
            return tm.get_pending_tasks()
        elif action == 'stats':
            return tm.get_task_stats()
        elif action == 'overdue':
            return tm.get_overdue_tasks()
        else:
            raise ValueError(f"Unknown task action: {action}")
    
    async def _handle_finance_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle finance controller commands"""
        fc = self.modules['finance_controller']
        
        if action == 'balance':
            account_id = params.get('account_id')
            if account_id:
                return fc.get_account_balance(account_id)
            else:
                return fc.get_total_balance()
        elif action == 'report':
            return fc.generate_financial_report()
        elif action == 'cashflow':
            days = params.get('days', 30)
            return fc.analyze_cash_flow(days)
        elif action == 'sync':
            return await fc.sync_accounts()
        else:
            raise ValueError(f"Unknown finance action: {action}")
    
    async def _handle_legal_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle legal tracker commands"""
        lt = self.modules['legal_tracker']
        
        if action == 'compliance':
            return lt.check_compliance_status()
        elif action == 'alerts':
            return lt.generate_compliance_alerts()
        elif action == 'entities':
            return [e.to_dict() for e in lt.entities.values()]
        elif action == 'requirements':
            entity_id = params.get('entity_id')
            return lt.get_entity_requirements(entity_id) if entity_id else []
        else:
            raise ValueError(f"Unknown legal action: {action}")
    
    async def _handle_comms_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle communications commands"""
        ca = self.modules['comms_assistant']
        
        if action == 'create':
            return ca.create_email(**params)
        elif action == 'transform':
            content = params.get('content', '')
            tones = params.get('tones', [MystiTone.MYSTICAL])
            return ca.apply_mystidna_tone(content, tones)
        elif action == 'stats':
            return ca.get_communication_stats()
        elif action == 'send':
            comm_id = params.get('id')
            if comm_id:
                comm = ca.communications.get(comm_id)
                if comm:
                    gmail = self.modules['gmail_api']
                    return await gmail.send_email(
                        to=comm.recipient,
                        subject=comm.subject,
                        body=comm.body,
                        is_html=True
                    )
            raise ValueError("Communication not found")
        else:
            raise ValueError(f"Unknown comms action: {action}")
    
    async def _handle_strategy_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle strategy reminder commands"""
        sr = self.modules['strategy_reminder']
        
        if action == 'goals':
            area = params.get('area')
            if area:
                return sr.get_goals_by_area(StrategyArea(area))
            return list(sr.strategic_goals.values())
        elif action == 'drift':
            return sr.detect_strategic_drift()
        elif action == 'reflect':
            return sr.perform_reflection(**params)
        elif action == 'reminders':
            return sr.generate_reminders()
        else:
            raise ValueError(f"Unknown strategy action: {action}")
    
    async def _handle_intel_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle intelligence scanner commands"""
        gs = self.modules['global_scanner']
        
        if action == 'scan':
            source_types = params.get('types')
            return await gs.perform_scan(source_types)
        elif action == 'search':
            query = params.get('query', '')
            return gs.search_intelligence(query)
        elif action == 'grants':
            return gs.get_grant_opportunities()
        elif action == 'recent':
            hours = params.get('hours', 24)
            return gs.get_recent_intelligence(hours)
        elif action == 'report':
            return gs.generate_intelligence_report()
        else:
            raise ValueError(f"Unknown intel action: {action}")
    
    async def _handle_brand_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle brand AI commands"""
        ba = self.modules['brand_ai']
        
        if action == 'analyze':
            content = params.get('content', '')
            content_type = params.get('type', ContentType.INTERNAL)
            return ba.analyze_content(content, content_type)
        elif action == 'generate':
            return ba.generate_sacred_content(**params)
        elif action == 'improve':
            content = params.get('content', '')
            return ba.suggest_improvements(content)
        elif action == 'report':
            return ba.generate_brand_report()
        else:
            raise ValueError(f"Unknown brand action: {action}")
    
    async def _handle_health_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle diagnostics engine commands"""
        de = self.modules['diagnostics_engine']
        
        if action == 'check':
            component = params.get('component', 'system_overall')
            return await de.perform_health_check(component)
        elif action == 'alerts':
            return de.get_active_alerts()
        elif action == 'metrics':
            return de.get_recent_metrics()
        elif action == 'report':
            return de.generate_health_report()
        else:
            raise ValueError(f"Unknown health action: {action}")
    
    def get_module_status(self) -> Dict[str, ModuleStatus]:
        """Get status of all modules"""
        statuses = {}
        
        for name, module in self.modules.items():
            # Get last event for this module
            module_events = [e for e in self.events if e.module == name]
            last_action = module_events[-1].timestamp if module_events else None
            
            # Determine health
            health = "healthy"
            if module_events:
                recent_failures = sum(1 for e in module_events[-10:] if e.status == "failed")
                if recent_failures > 5:
                    health = "critical"
                elif recent_failures > 2:
                    health = "warning"
            
            # Get module-specific metrics
            metrics = {}
            if name == 'task_manager':
                stats = module.get_task_stats()
                metrics = {
                    'total_tasks': stats.get('total', 0),
                    'pending': stats.get('by_status', {}).get('pending', 0)
                }
            elif name == 'finance_controller':
                metrics = {
                    'total_balance': module.get_total_balance(),
                    'accounts': len(module.accounts)
                }
            elif name == 'legal_tracker':
                status = module.check_compliance_status()
                metrics = {
                    'entities': len(module.entities),
                    'requirements': status.get('total_requirements', 0),
                    'overdue': status.get('overdue', 0)
                }
            
            statuses[name] = ModuleStatus(
                name=name,
                active=True,
                last_action=last_action,
                health=health,
                metrics=metrics
            )
        
        return statuses
    
    async def perform_daily_check(self) -> Dict[str, Any]:
        """Perform comprehensive daily system check"""
        logger.info("Performing daily system check...")
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'checks': {}
        }
        
        # Check each module
        for module_name in self.modules:
            try:
                if module_name == 'task_manager':
                    overdue = self.modules[module_name].get_overdue_tasks()
                    results['checks'][module_name] = {
                        'status': 'ok',
                        'overdue_tasks': len(overdue)
                    }
                elif module_name == 'legal_tracker':
                    alerts = self.modules[module_name].generate_compliance_alerts()
                    results['checks'][module_name] = {
                        'status': 'ok',
                        'compliance_alerts': len(alerts)
                    }
                elif module_name == 'diagnostics_engine':
                    health = await self.modules[module_name].perform_health_check('system_overall')
                    results['checks'][module_name] = {
                        'status': health.status.value if health else 'unknown',
                        'health_score': health.metrics.get('overall_score', 0) if health else 0
                    }
                else:
                    results['checks'][module_name] = {'status': 'ok'}
                    
            except Exception as e:
                results['checks'][module_name] = {
                    'status': 'error',
                    'error': str(e)
                }
                logger.error(f"Error checking {module_name}: {e}")
        
        # Log event
        self._log_event('brain', 'daily_check', results)
        
        return results
    
    async def generate_unified_report(self) -> Dict[str, Any]:
        """Generate comprehensive system report"""
        logger.info("Generating unified system report...")
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'system_status': 'operational',
            'modules': {},
            'key_metrics': {},
            'recent_events': [],
            'alerts': []
        }
        
        # Get module statuses
        statuses = self.get_module_status()
        for name, status in statuses.items():
            report['modules'][name] = status.to_dict()
        
        # Collect key metrics
        try:
            # Financial metrics
            fc = self.modules['finance_controller']
            report['key_metrics']['total_balance'] = fc.get_total_balance()
            
            # Task metrics
            tm = self.modules['task_manager']
            task_stats = tm.get_task_stats()
            report['key_metrics']['pending_tasks'] = task_stats.get('by_status', {}).get('pending', 0)
            report['key_metrics']['overdue_tasks'] = len(tm.get_overdue_tasks())
            
            # Legal metrics
            lt = self.modules['legal_tracker']
            compliance = lt.check_compliance_status()
            report['key_metrics']['compliance_score'] = compliance.get('compliance_percentage', 100)
            
            # Strategic metrics
            sr = self.modules['strategy_reminder']
            drift = sr.detect_strategic_drift()
            report['key_metrics']['strategic_drift'] = drift.get('overall_drift', 'on_track')
            
            # Intelligence metrics
            gs = self.modules['global_scanner']
            intel_report = gs.generate_intelligence_report()
            report['key_metrics']['intelligence_items'] = intel_report.get('total_items', 0)
            report['key_metrics']['critical_intel'] = intel_report.get('last_24h', {}).get('critical', 0)
            
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}")
        
        # Recent events
        report['recent_events'] = [e.to_dict() for e in self.events[-20:]]
        
        # Collect all alerts
        try:
            # Diagnostics alerts
            de = self.modules['diagnostics_engine']
            health_alerts = de.get_active_alerts()
            report['alerts'].extend([{
                'type': 'health',
                'severity': a.severity.value,
                'message': a.message
            } for a in health_alerts])
            
            # Legal alerts
            legal_alerts = lt.generate_compliance_alerts()
            report['alerts'].extend([{
                'type': 'compliance',
                'severity': 'high',
                'message': alert
            } for alert in legal_alerts])
            
        except Exception as e:
            logger.error(f"Error collecting alerts: {e}")
        
        # Determine overall system status
        critical_modules = sum(1 for s in statuses.values() if s.health == 'critical')
        if critical_modules > 0:
            report['system_status'] = 'degraded'
        elif len(report['alerts']) > 5:
            report['system_status'] = 'warning'
        
        return report
    
    def start_automation_scheduler(self):
        """Start the automation scheduler"""
        if self.running:
            logger.warning("Scheduler already running")
            return
        
        self.running = True
        
        # Schedule automations
        for auto_type, config in self.automations.items():
            if not config.get('enabled', True):
                continue
            
            schedule_time = config.get('schedule', 'daily')
            
            if auto_type == AutomationType.DAILY_CHECK.value:
                schedule.every().day.at(schedule_time).do(
                    lambda: asyncio.run(self.perform_daily_check())
                )
            elif auto_type == AutomationType.INTELLIGENCE_SCAN.value and schedule_time == 'hourly':
                schedule.every().hour.do(
                    lambda: asyncio.run(self.modules['global_scanner'].perform_scan())
                )
        
        # Start scheduler thread
        def run_scheduler():
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        self.scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("Automation scheduler started")
    
    def stop_automation_scheduler(self):
        """Stop the automation scheduler"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Automation scheduler stopped")
    
    def get_brain_stats(self) -> Dict[str, Any]:
        """Get brain system statistics"""
        stats = {
            'total_events': len(self.events),
            'events_last_24h': sum(1 for e in self.events 
                                 if e.timestamp > datetime.now() - timedelta(hours=24)),
            'successful_events': sum(1 for e in self.events if e.status == 'completed'),
            'failed_events': sum(1 for e in self.events if e.status == 'failed'),
            'active_automations': sum(1 for a in self.automations.values() if a.get('enabled', True)),
            'modules_active': len(self.modules),
            'module_health': {}
        }
        
        # Module health summary
        statuses = self.get_module_status()
        for status in statuses.values():
            stats['module_health'][status.name] = status.health
        
        return stats

# Singleton instance
_brain_instance = None

def get_novaops_brain() -> NovaOpsBrain:
    """Get the singleton NovaOps Brain instance"""
    global _brain_instance
    if _brain_instance is None:
        _brain_instance = NovaOpsBrain()
    return _brain_instance

# Test functionality
async def main():
    """Test the NovaOps Brain"""
    brain = get_novaops_brain()
    
    print("🧠 NovaOps Brain Test")
    print("=" * 60)
    
    # Test module status
    print("\n📊 Module Status:")
    statuses = brain.get_module_status()
    for name, status in statuses.items():
        print(f"  {name}: {status.health} - Metrics: {status.metrics}")
    
    # Test commands
    print("\n🎮 Testing Commands:")
    
    # Task command
    result = await brain.execute_command('task.stats')
    print(f"  Task Stats: {result.get('result', {})}")
    
    # Finance command
    result = await brain.execute_command('finance.balance')
    print(f"  Total Balance: ${result.get('result', 0):,.2f}")
    
    # Legal command
    result = await brain.execute_command('legal.compliance')
    print(f"  Compliance Status: {result.get('result', {})}")
    
    # Health check
    result = await brain.execute_command('health.check')
    health = result.get('result', {})
    print(f"  System Health: {health.status.value if health and hasattr(health, 'status') else 'Unknown'}")
    
    # Daily check
    print("\n🌅 Performing Daily Check:")
    daily_results = await brain.perform_daily_check()
    for module, check in daily_results['checks'].items():
        print(f"  {module}: {check}")
    
    # Generate unified report
    print("\n📄 Unified System Report:")
    report = await brain.generate_unified_report()
    print(f"  System Status: {report['system_status']}")
    print(f"  Key Metrics: {report['key_metrics']}")
    print(f"  Active Alerts: {len(report['alerts'])}")
    
    # Brain stats
    print("\n🧠 Brain Statistics:")
    stats = brain.get_brain_stats()
    print(f"  Total Events: {stats['total_events']}")
    print(f"  Events (24h): {stats['events_last_24h']}")
    print(f"  Success Rate: {stats['successful_events'] / max(stats['total_events'], 1) * 100:.1f}%")
    print(f"  Active Automations: {stats['active_automations']}")

if __name__ == "__main__":
    asyncio.run(main())
