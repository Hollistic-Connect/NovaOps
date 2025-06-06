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
import aioschedule as schedule
import aiofiles
import sys
from contextlib import asynccontextmanager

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
from core.external_validation import get_service_validator, ServiceStatus
from core.investor_tracker import get_investor_tracker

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

class DummyModule:
    """Placeholder module for failed initializations"""
    
    def __init__(self, name: str):
        self.name = name
        self.error_logged = False
    
    def __getattr__(self, name):
        """Log error on any method call"""
        if not self.error_logged:
            logger.error(f"Attempted to use failed module: {self.name}")
            self.error_logged = True
        
        def dummy_method(*args, **kwargs):
            raise NotImplementedError(f"Module {self.name} failed to initialize")
        
        return dummy_method

class NovaOpsBrain:
    """Central brain for NovaOps orchestration"""
    
    def __init__(self):
        # Initialize service validator first
        self.service_validator = None
        
        # Module references (will be populated after validation)
        self.modules = {}
        
        # Storage
        self.data_dir = Path("data/brain")
        self.events_file = self.data_dir / "brain_events.json"
        self.automations_file = self.data_dir / "automations.json"
        self.config_file = self.data_dir / "brain_config.json"
        
        # State (async-safe)
        self._events_lock = asyncio.Lock()
        self.events: List[BrainEvent] = []
        self.automations: Dict[str, Dict[str, Any]] = {}
        self.config: Dict[str, Any] = {}
        self.scheduler_task = None
        self.running = False
        
        # Command routing (will be populated after validation)
        self.command_routes = {}
        
        # Initialize
        self._init_storage()
        asyncio.create_task(self._init_modules())
        self._setup_default_automations()
        
        logger.info("NovaOps Brain initialized")
    
    async def _init_modules(self):
        """Initialize and validate all modules"""
        try:
            # Initialize service validator
            self.service_validator = await get_service_validator()
            
            # Initialize modules based on service availability
            modules_config = {
                'task_manager': {
                    'factory': get_task_manager,
                    'required_services': ['supabase', 'notion']
                },
                'finance_controller': {
                    'factory': get_finance_controller,
                    'required_services': ['stripe', 'supabase']
                },
                'diagnostics_engine': {
                    'factory': get_diagnostics_engine,
                    'required_services': []
                },
                'legal_tracker': {
                    'factory': get_legal_tracker,
                    'required_services': ['supabase']
                },
                'comms_assistant': {
                    'factory': get_comms_assistant,
                    'required_services': ['openai']
                },
                'gmail_api': {
                    'factory': get_gmail_api,
                    'required_services': ['gmail']
                },
                'strategy_reminder': {
                    'factory': get_strategy_reminder,
                    'required_services': []
                },
                'global_scanner': {
                    'factory': get_global_scanner,
                    'required_services': ['openai']
                },
                'brand_ai': {
                    'factory': get_brand_ai,
                    'required_services': ['openai']
                },
                'investor_tracker': {
                    'factory': get_investor_tracker,
                    'required_services': ['supabase']
                }
            }
            
            # Initialize each module
            for module_name, config in modules_config.items():
                try:
                    # Check if required services are available
                    services_ready = all(
                        self.service_validator.is_service_ready(service)
                        for service in config['required_services']
                    )
                    
                    if services_ready:
                        # Initialize module
                        module = await config['factory']()
                        self.modules[module_name] = module
                        logger.info(f"Initialized {module_name} with all required services")
                    else:
                        # Initialize in degraded mode if possible
                        module = await config['factory']()
                        self.modules[module_name] = module
                        logger.warning(f"Initialized {module_name} in degraded mode - some services unavailable")
                        
                except Exception as e:
                    logger.error(f"Failed to initialize {module_name}: {e}")
                    # Add a dummy module that logs errors
                    self.modules[module_name] = DummyModule(module_name)
            
            # Setup command routes
            self.command_routes = {
                'task': self._handle_task_command,
                'finance': self._handle_finance_command,
                'legal': self._handle_legal_command,
                'comms': self._handle_comms_command,
                'strategy': self._handle_strategy_command,
                'intel': self._handle_intel_command,
                'brand': self._handle_brand_command,
                'health': self._handle_health_command,
                'investor': self._handle_investor_command
            }
            
            # Load data after modules are initialized
            await self._load_data()
            
        except Exception as e:
            logger.error(f"Failed to initialize modules: {e}")
            raise

    async def _handle_investor_command(self, action: str, params: Dict[str, Any]) -> Any:
        """Handle investor tracking commands"""
        it = self.modules['investor_tracker']
        
        if action == 'list':
            return await it.list_investors()
        elif action == 'details':
            investor_id = params.get('investor_id')
            if not investor_id:
                raise ValueError("investor_id required")
            return await it.get_investor_details(investor_id)
        elif action == 'track':
            return await it.track_investor(**params)
        elif action == 'update':
            investor_id = params.get('investor_id')
            if not investor_id:
                raise ValueError("investor_id required")
            return await it.update_investor(investor_id, **params)
        elif action == 'metrics':
            return await it.get_investment_metrics()
        elif action == 'report':
            return await it.generate_investor_report()
        elif action == 'alerts':
            return await it.get_investor_alerts()
        else:
            raise ValueError(f"Unknown investor action: {action}")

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
            },
            'healing_protocol': {
                'schedule': 'every 4 hours',
                'enabled': True,
                'actions': [
                    'perform_system_healing',
                    'check_module_health',
                    'repair_degraded_services',
                    'optimize_performance'
                ]
            },
            'spiritual_guidance': {
                'schedule': 'daily 07:00',
                'enabled': True,
                'actions': [
                    'align_spiritual_values',
                    'check_ethical_alignment',
                    'maintain_sacred_balance',
                    'guide_decision_making'
                ]
            },
            'investor_tracking': {
                'schedule': 'daily 16:00',  # End of trading day
                'enabled': True,
                'actions': [
                    'track_investments',
                    'update_metrics',
                    'generate_alerts',
                    'sync_investor_data'
                ]
            }
        }
        
        # Merge with existing automations
        for auto_type, config in default_automations.items():
            if auto_type not in self.automations:
                self.automations[auto_type] = config
        
        asyncio.create_task(self._save_automations())
    
    async def _log_event(self, module: str, action: str, data: Dict[str, Any], 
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
        
        async with self._events_lock:
            self.events.append(event)
        await self._save_events()
        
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
                await self._log_event(module, action, params, "completed", result)
                return {
                    'success': True,
                    'module': module,
                    'action': action,
                    'result': result
                }
            except Exception as e:
                await self._log_event(module, action, params, "failed", None, str(e))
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
            task = tm.create_task(**params)
            # Schedule task if it has a due date
            if task.due_date:
                await self._schedule_task(task)
            return task
        elif action == 'update':
            task = tm.update_task(**params)
            # Update task schedule if due date changed
            if task.due_date:
                await self._schedule_task(task, reschedule=True)
            return task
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
    
    async def get_module_status(self) -> Dict[str, ModuleStatus]:
        """Get status of all modules"""
        statuses = {}
        
        async with self._events_lock:
            local_events = list(self.events)

        for name, module in self.modules.items():
            # Get last event for this module
            module_events = [e for e in local_events if e.module == name]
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
                    'pending_tasks': stats.get('by_status', {}).get('pending', 0),
                    'completed_tasks': stats.get('by_status', {}).get('completed', 0)
                }
            elif name == 'finance_controller':
                metrics = {
                    'total_balance': module.get_total_balance(),
                    'pending_transactions': len(module.get_pending_transactions())
                }
            elif name == 'legal_tracker':
                compliance = module.check_compliance_status()
                metrics = {
                    'compliance_score': compliance.get('compliance_percentage', 100),
                    'active_alerts': len(module.generate_compliance_alerts())
                }
            elif name == 'global_scanner':
                metrics = {
                    'active_scans': module.get_active_scan_count(),
                    'last_scan_items': module.get_last_scan_count()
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
        """Perform daily system check"""
        results = {
            'health': {},
            'tasks': {},
            'compliance': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Health check
        try:
            health_status = await self.modules['diagnostics_engine'].perform_health_check()
            results['health'] = health_status
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            results['health'] = {'error': str(e)}
        
        # Task review
        try:
            task_stats = self.modules['task_manager'].get_task_stats()
            results['tasks'] = task_stats
        except Exception as e:
            logger.error(f"Task review failed: {e}")
            results['tasks'] = {'error': str(e)}
        
        # Compliance check
        try:
            compliance_status = self.modules['legal_tracker'].check_compliance_status()
            results['compliance'] = compliance_status
        except Exception as e:
            logger.error(f"Compliance check failed: {e}")
            results['compliance'] = {'error': str(e)}
        
        # Log event
        await self._log_event('brain', 'daily_check', results)
        
        return results
    
    async def generate_unified_report(self) -> Dict[str, Any]:
        """Generate unified system report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'sections': {}
        }
        
        # Health section
        try:
            health_report = self.modules['diagnostics_engine'].generate_health_report()
            report['sections']['health'] = health_report
        except Exception as e:
            logger.error(f"Health report generation failed: {e}")
            report['sections']['health'] = {'error': str(e)}
        
        # Financial section
        try:
            financial_report = self.modules['finance_controller'].generate_financial_report()
            report['sections']['finance'] = financial_report
        except Exception as e:
            logger.error(f"Financial report generation failed: {e}")
            report['sections']['finance'] = {'error': str(e)}
        
        # Intelligence section
        try:
            intel_report = self.modules['global_scanner'].generate_intelligence_report()
            report['sections']['intelligence'] = intel_report
        except Exception as e:
            logger.error(f"Intelligence report generation failed: {e}")
            report['sections']['intelligence'] = {'error': str(e)}
        
        # Brand section
        try:
            brand_report = self.modules['brand_ai'].generate_brand_report()
            report['sections']['brand'] = brand_report
        except Exception as e:
            logger.error(f"Brand report generation failed: {e}")
            report['sections']['brand'] = {'error': str(e)}
        
        # Log event
        await self._log_event('brain', 'unified_report', report)
        
        return report
    
    async def start_automation_scheduler(self):
        """Start the automation scheduler"""
        if self.running:
            return
        
        self.running = True
        logger.info("Starting automation scheduler")
        
        async def run_job(job_type: str, job_fn: Callable):
            """Run a scheduled job"""
            try:
                logger.info(f"Running scheduled job: {job_type}")
                result = await job_fn()
                await self._log_event('scheduler', job_type, {'status': 'completed', 'result': result})
            except Exception as e:
                logger.error(f"Scheduled job failed - {job_type}: {e}")
                await self._log_event('scheduler', job_type, {'status': 'failed', 'error': str(e)})

        # Schedule all automations
        for auto_type, config in self.automations.items():
            if not config.get('enabled', False):
                continue
            
            schedule_time = config['schedule']
            
            if auto_type == AutomationType.DAILY_CHECK.value:
                schedule.every().day.at(schedule_time).do(
                    lambda: run_job(auto_type, self.perform_daily_check)
                )
            elif auto_type == AutomationType.WEEKLY_REPORT.value:
                schedule.every().monday.at(schedule_time).do(
                    lambda: run_job(auto_type, self.generate_unified_report)
                )
            elif auto_type == 'healing_protocol':
                schedule.every(4).hours.do(
                    lambda: run_job(auto_type, self._run_healing_protocol)
                )
            elif auto_type == 'spiritual_guidance':
                schedule.every().day.at(schedule_time).do(
                    lambda: run_job(auto_type, self._run_spiritual_guidance)
                )
            elif auto_type == AutomationType.INTELLIGENCE_SCAN.value:
                schedule.every().hour.do(
                    lambda: run_job(auto_type, self._run_intelligence_scan)
                )
            # Add other automation types here...

        async def run_scheduler():
            """Run the scheduler loop"""
            while self.running:
                await schedule.run_pending()
                await asyncio.sleep(1)

        # Start scheduler in background
        self.scheduler_task = asyncio.create_task(run_scheduler())
        logger.info("Automation scheduler started")

    async def stop_automation_scheduler(self):
        """Stop the automation scheduler"""
        if not self.running:
            return
        
        self.running = False
        if self.scheduler_task:
            self.scheduler_task.cancel()
            try:
                await self.scheduler_task
            except asyncio.CancelledError:
                pass
            self.scheduler_task = None
        
        logger.info("Automation scheduler stopped")

    async def get_brain_stats(self) -> Dict[str, Any]:
        """Get brain statistics"""
        stats = {
            'events_count': len(self.events),
            'automations_count': len(self.automations),
            'active_automations': sum(1 for auto in self.automations.values() if auto.get('enabled', False)),
            'modules': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Get module statuses
        module_statuses = await self.get_module_status()
        for name, status in module_statuses.items():
            stats['modules'][name] = status.to_dict()
        
        return stats

    async def _run_healing_protocol(self):
        """Run the healing protocol"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'healed_modules': [],
            'optimizations': [],
            'repairs': []
        }
        
        try:
            # Get healing protocol module
            healing = self.modules.get('healing_protocol')
            if not healing:
                logger.error("Healing protocol module not available")
                return results
            
            # Check and repair degraded services
            degraded_services = [
                name for name, status in self.service_validator.status.items()
                if status == ServiceStatus.DEGRADED
            ]
            
            for service in degraded_services:
                repair_result = await healing.repair_service(service)
                if repair_result.get('success'):
                    results['repairs'].append({
                        'service': service,
                        'action': repair_result.get('action'),
                        'outcome': repair_result.get('outcome')
                    })
            
            # Run system healing
            healing_result = await healing.perform_system_healing()
            results['healed_modules'].extend(healing_result.get('healed_modules', []))
            
            # Optimize performance
            optimization_result = await healing.optimize_performance()
            results['optimizations'].extend(optimization_result.get('optimizations', []))
            
            await self._log_event('healing', 'protocol_run', results)
            
        except Exception as e:
            logger.error(f"Error in healing protocol: {e}")
            results['error'] = str(e)
        
        return results

    async def _run_spiritual_guidance(self):
        """Run spiritual guidance protocol"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'alignments': [],
            'guidance': [],
            'balance': {}
        }
        
        try:
            # Get spiritual guardian module
            guardian = self.modules.get('spiritual_guardian')
            if not guardian:
                logger.error("Spiritual guardian module not available")
                return results
            
            # Align spiritual values
            alignment = await guardian.align_spiritual_values()
            results['alignments'] = alignment.get('alignments', [])
            
            # Check ethical alignment
            ethics = await guardian.check_ethical_alignment()
            results['guidance'].extend(ethics.get('recommendations', []))
            
            # Maintain sacred balance
            balance = await guardian.maintain_sacred_balance()
            results['balance'] = balance
            
            # Guide decision making
            guidance = await guardian.guide_decision_making()
            results['guidance'].extend(guidance.get('guidance', []))
            
            await self._log_event('spiritual', 'guidance_run', results)
            
        except Exception as e:
            logger.error(f"Error in spiritual guidance: {e}")
            results['error'] = str(e)
        
        return results

    async def _run_intelligence_scan(self):
        """Run intelligence scan"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'scan_results': []
        }
        
        try:
            # Get intelligence scanner module
            gs = self.modules['global_scanner']
            
            # Perform scan
            scan_results = await gs.perform_scan()
            results['scan_results'] = scan_results
            
            await self._log_event('intel', 'scan_run', results)
            
        except Exception as e:
            logger.error(f"Error in intelligence scan: {e}")
            results['error'] = str(e)
        
        return results

    async def _schedule_task(self, task: 'Task', reschedule: bool = False) -> None:
        """Schedule a task for execution"""
        if reschedule:
            # Remove existing schedule if any
            schedule.clear(str(task.id))
            
        # Schedule task reminder and status check
        schedule.every().day.at("09:00").do(
            lambda: self._check_task_status(task.id)
        ).tag(str(task.id))
        
        # Schedule additional check closer to due date
        if task.due_date:
            due_date = task.due_date
            reminder_date = due_date - timedelta(days=1)
            schedule.every().day.at(reminder_date.strftime("%H:%M")).do(
                lambda: self._send_task_reminder(task.id)
            ).tag(str(task.id))

    async def _check_task_status(self, task_id: str) -> None:
        """Check task status and take appropriate action"""
        tm = self.modules['task_manager']
        task = tm.get_task(task_id)
        
        if not task:
            return
            
        if task.status == TaskStatus.OVERDUE:
            await self._log_event('task_manager', 'status_check', {
                'task_id': task_id,
                'status': 'overdue',
                'action': 'escalated'
            })
            # Trigger escalation workflow
            await self._handle_task_escalation(task)

    async def _send_task_reminder(self, task_id: str) -> None:
        """Send reminder for approaching task deadline"""
        tm = self.modules['task_manager']
        task = tm.get_task(task_id)
        
        if not task:
            return
            
        await self._log_event('task_manager', 'reminder', {
            'task_id': task_id,
            'due_date': task.due_date.isoformat() if task.due_date else None
        })
        # Trigger reminder notification workflow
        await self._handle_task_reminder(task)

    async def _handle_task_escalation(self, task: 'Task') -> None:
        """Handle escalation of overdue tasks"""
        # Implement escalation logic here
        pass

    async def _handle_task_reminder(self, task: 'Task') -> None:
        """Handle task reminder notifications"""
        # Implement reminder logic here
        pass

async def get_novaops_brain() -> NovaOpsBrain:
    """Get or create NovaOps brain instance"""
    if not hasattr(get_novaops_brain, '_instance'):
        get_novaops_brain._instance = NovaOpsBrain()
        await get_novaops_brain._instance._load_data()
    return get_novaops_brain._instance

async def main():
    """Main entry point"""
    try:
        brain = await get_novaops_brain()
        await brain.start_automation_scheduler()
        
        # Keep running until interrupted
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Shutting down NovaOps Brain")
        brain = await get_novaops_brain()
        await brain.stop_automation_scheduler()

if __name__ == "__main__":
    asyncio.run(main())
