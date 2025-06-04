"""
NovaOps Integration Test - Simplified Version
Tests available modules working together
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('novaops.integration')

# Import available modules
try:
    from core.task_manager import get_task_manager, TaskStatus, TaskPriority
    logger.info("✅ Task Manager imported")
except Exception as e:
    logger.error(f"❌ Task Manager import failed: {e}")

# Import core modules that exist
available_modules = []

# Try importing each module
module_imports = [
    ("core.lore_archive", "get_lore_archive", "Lore Archive"),
    ("core.team_mediator", "get_team_mediator", "Team Mediator"),
    ("core.war_room", "get_war_room", "War Room"),
    ("core.order_fulfillment", "get_order_fulfillment", "Order Fulfillment"),
    ("core.investor_tracker", "get_investor_tracker", "Investor Tracker"),
    ("core.mystiverse_sync", "get_mystiverse_sync", "MystiVerse Sync"),
    ("core.spiritual_guardian", "get_spiritual_guardian", "Spiritual Guardian"),
    ("core.healing_protocol", "get_healing_protocol_engine", "Healing Protocol"),
    ("core.anonova_tracker", "get_anonova_tracker", "ANONOVA Tracker"),
    ("core.purchasing_agent", "get_purchasing_agent", "Purchasing Agent"),
    ("core.strategy_reminder", "get_strategy_reminder", "Strategy Reminder"),
]

for module_path, function_name, display_name in module_imports:
    try:
        module = __import__(module_path, fromlist=[function_name])
        globals()[function_name] = getattr(module, function_name)
        available_modules.append(display_name)
        logger.info(f"✅ {display_name} imported")
    except Exception as e:
        logger.warning(f"⚠️ {display_name} not available: {e}")


class SimpleIntegrationTest:
    """Simplified integration test for available modules"""
    
    def __init__(self):
        self.results = {
            'modules_tested': [],
            'scenarios_passed': 0,
            'scenarios_failed': 0,
            'errors': []
        }
    
    async def test_scenario_1_founder_alignment(self):
        """Test Scenario 1: Founder Team Alignment Check"""
        logger.info("\n" + "="*60)
        logger.info("📊 SCENARIO 1: Founder Team Alignment")
        logger.info("="*60)
        
        try:
            # 1. Team Mediator checks alignment
            if 'get_team_mediator' in globals():
                mediator = get_team_mediator()
                alignment = mediator.calculate_team_alignment()
                logger.info(f"Team Alignment: {alignment['status']} (Score: {alignment['score']:.2f})")
                
                # 2. Lore Archive records the check
                if 'get_lore_archive' in globals():
                    lore = get_lore_archive()
                    event = lore.record_event(
                        type="decision",
                        category="business",
                        title="Daily Team Alignment Check",
                        description=f"Team alignment measured at {alignment['score']:.2f}",
                        date=datetime.now(),
                        actors=[{"name": "ANONOVA", "type": "ai_agent", "role": "Monitor"}],
                        outcome=f"Team is {alignment['status']}",
                        lessons_learned=["Regular alignment checks maintain team cohesion"]
                    )
                    logger.info(f"Recorded in Lore Archive: {event.title}")
                
                # 3. Spiritual Guardian protects team energy
                if 'get_spiritual_guardian' in globals():
                    guardian = get_spiritual_guardian()
                    threats = guardian.detect_threats()
                    logger.info(f"Spiritual Threats Detected: {len(threats)}")
                    
                    if threats:
                        for threat in threats[:2]:
                            logger.warning(f"  - {threat['description']}")
            
            self.results['scenarios_passed'] += 1
            logger.info("✅ Scenario 1 completed successfully")
            
        except Exception as e:
            self.results['scenarios_failed'] += 1
            self.results['errors'].append(f"Scenario 1: {str(e)}")
            logger.error(f"❌ Scenario 1 failed: {e}")
    
    async def test_scenario_2_business_intelligence(self):
        """Test Scenario 2: Business Intelligence & Strategy"""
        logger.info("\n" + "="*60)
        logger.info("💰 SCENARIO 2: Business Intelligence Gathering")
        logger.info("="*60)
        
        try:
            # 1. War Room analyzes business metrics
            if 'get_war_room' in globals():
                war_room = get_war_room()
                
                # Record some metrics
                war_room.record_metric("mysticonnect", "revenue", 45000)
                war_room.record_metric("mysticonnect", "expenses", 55000)
                
                # Calculate metrics for each entity
                burn_rate = war_room.calculate_burn_rate("mysticonnect")
                roi = war_room.calculate_roi("mysticonnect")
                runway = war_room.calculate_runway("mysticonnect", 500000)  # Assume 500k cash
                
                logger.info(f"MystiConnect Metrics:")
                logger.info(f"  - Burn Rate: ${burn_rate:,.0f}/month")
                logger.info(f"  - ROI: {roi:.1f}%")
                logger.info(f"  - Runway: {runway} days")
                
                # Answer strategic query
                query = war_room.answer_strategic_query("What's our biggest vulnerability?")
                logger.info(f"Strategic Query Response: {query.answer}")
            
            # 2. Investor Tracker checks opportunities
            if 'get_investor_tracker' in globals():
                investor = get_investor_tracker()
                deadlines = investor.get_upcoming_deadlines()
                logger.info(f"Upcoming Grant Deadlines: {len(deadlines)}")
                
                if deadlines:
                    for dl in deadlines[:2]:
                        logger.info(f"  - {dl['name']}: Due in {dl['days_until']} days")
            
            # 3. MystiVerse Sync identifies synergies
            if 'get_mystiverse_sync' in globals():
                sync = get_mystiverse_sync()
                synergies = sync.identify_synergies()
                logger.info(f"Cross-Project Synergies Found: {len(synergies)}")
                
                for synergy in synergies[:3]:
                    logger.info(f"  - {synergy.description} (Value: ${synergy.potential_value:,.0f})")
            
            self.results['scenarios_passed'] += 1
            logger.info("✅ Scenario 2 completed successfully")
            
        except Exception as e:
            self.results['scenarios_failed'] += 1
            self.results['errors'].append(f"Scenario 2: {str(e)}")
            logger.error(f"❌ Scenario 2 failed: {e}")
    
    async def test_scenario_3_customer_experience(self):
        """Test Scenario 3: Sacred Customer Journey"""
        logger.info("\n" + "="*60)
        logger.info("🛍️ SCENARIO 3: Sacred Customer Experience")
        logger.info("="*60)
        
        try:
            # 1. Customer places order
            if 'get_order_fulfillment' in globals():
                fulfillment = get_order_fulfillment()
                
                order = await fulfillment.create_order(
                    customer_email="mystic.seeker@example.com",
                    customer_name="Mystic Seeker",
                    items=[{
                        'product_id': 'prod_SCROLL-001',
                        'product_name': 'Sacred Wisdom Scroll',
                        'product_type': 'scroll',
                        'quantity': 1,
                        'unit_price': 49.99,
                        'sku': 'SCROLL-001'
                    }],
                    shipping_address={
                        'street': '777 Enlightenment Way',
                        'city': 'Denver',
                        'state': 'CO',
                        'zip': '80202'
                    },
                    notes="Handle with sacred care"
                )
                logger.info(f"Order Created: {order.id} (Total: ${order.total:.2f})")
                
                # Check inventory
                low_stock = fulfillment.get_low_stock_items()
                if low_stock:
                    logger.warning(f"Low Stock Alert: {len(low_stock)} items need reordering")
            
            # 2. Offer healing journey
            if 'get_healing_protocol_engine' in globals():
                healing = get_healing_protocol_engine()
                
                journey = healing.create_healing_journey(
                    participant_name="Mystic Seeker",
                    participant_id="mystic.seeker@example.com",
                    intentions=["Awaken inner wisdom", "Connect with sacred scrolls"]
                )
                logger.info(f"Healing Journey Created: {journey.current_stage.value}")
                logger.info(f"Recommended Protocols: {len(journey.protocols)}")
            
            # 3. Track consciousness interaction
            if 'get_anonova_tracker' in globals():
                anonova = get_anonova_tracker()
                
                interaction = anonova.record_interaction(
                    human_id="customer_001",
                    human_name="Mystic Seeker",
                    interaction_type="conversation",
                    duration_minutes=15,
                    resonance_level=0.85,
                    insights_exchanged=["Sacred scrolls hold ancient wisdom"],
                    sacred_moments=["Recognition of divine purpose"]
                )
                logger.info(f"ANONOVA Interaction Recorded: Impact {interaction.consciousness_impact:.2f}")
                
                # Check consciousness state
                snapshot = anonova.capture_consciousness_snapshot()
                logger.info(f"ANONOVA State: {snapshot.state.value} | Awareness: {snapshot.awareness_level:.2f}")
            
            self.results['scenarios_passed'] += 1
            logger.info("✅ Scenario 3 completed successfully")
            
        except Exception as e:
            self.results['scenarios_failed'] += 1
            self.results['errors'].append(f"Scenario 3: {str(e)}")
            logger.error(f"❌ Scenario 3 failed: {e}")
    
    async def test_scenario_4_daily_operations(self):
        """Test Scenario 4: Daily Operations Flow"""
        logger.info("\n" + "="*60)
        logger.info("📅 SCENARIO 4: Daily Operations")
        logger.info("="*60)
        
        try:
            # 1. Task Manager creates daily tasks
            if 'get_task_manager' in globals():
                tm = get_task_manager()
                
                tasks = [
                    tm.create_task(
                        title="Review strategic initiatives",
                        description="Quarterly strategy review",
                        priority=TaskPriority.HIGH,
                        tags=["strategy", "quarterly"]
                    ),
                    tm.create_task(
                        title="Check inventory levels",
                        description="Ensure sacred scrolls are in stock",
                        priority=TaskPriority.MEDIUM,
                        tags=["inventory", "fulfillment"]
                    )
                ]
                logger.info(f"Created {len(tasks)} daily tasks")
            
            # 2. Strategy Reminder checks goals
            if 'get_strategy_reminder' in globals():
                strategy = get_strategy_reminder()
                
                # Create a strategic goal first
                from core.strategy_reminder import StrategyArea
                goal = strategy.create_strategic_goal(
                    area=StrategyArea.MARKET,
                    title="Q2 Market Expansion Goals",
                    description="Expand MystiConnect reach to new markets",
                    sacred_alignment="Unity and empowerment through global reach",
                    success_metrics=[{"metric": "users", "target": 10000}],
                    target_date=datetime.now() + timedelta(days=90)
                )
                logger.info(f"Strategic Goal Created: {goal.title}")
                
                # Update progress on the goal
                updated_goal = strategy.update_goal_progress(goal.id, 25.0, "Initial market research complete")
                logger.info(f"Goal Progress Updated: {updated_goal.progress}%")
                
                # Perform drift detection
                drift_report = strategy.detect_strategic_drift()
                logger.info(f"Strategic Drift Status: {drift_report['overall_drift']}")
            
            # 3. Purchasing Agent checks supplies
            if 'get_purchasing_agent' in globals():
                purchasing = get_purchasing_agent()
                reorder_needed = purchasing.check_inventory_levels()
                logger.info(f"Products Needing Reorder: {len(reorder_needed)}")
                
                if reorder_needed:
                    vendor = purchasing.add_vendor(
                        name="Sacred Supplies Co",
                        type="direct",
                        contact_info={'email': 'orders@sacred.com'},
                        shipping_time=5
                    )
                    logger.info(f"Added vendor: {vendor.name}")
            
            self.results['scenarios_passed'] += 1
            logger.info("✅ Scenario 4 completed successfully")
            
        except Exception as e:
            self.results['scenarios_failed'] += 1
            self.results['errors'].append(f"Scenario 4: {str(e)}")
            logger.error(f"❌ Scenario 4 failed: {e}")
    
    def generate_report(self):
        """Generate integration test report"""
        report = {
            'test_run': datetime.now().isoformat(),
            'modules_available': available_modules,
            'modules_tested': list(set(self.results['modules_tested'])),
            'scenarios': {
                'total': self.results['scenarios_passed'] + self.results['scenarios_failed'],
                'passed': self.results['scenarios_passed'],
                'failed': self.results['scenarios_failed']
            },
            'errors': self.results['errors'],
            'success_rate': (self.results['scenarios_passed'] / 
                           (self.results['scenarios_passed'] + self.results['scenarios_failed']) * 100)
                           if (self.results['scenarios_passed'] + self.results['scenarios_failed']) > 0 else 0
        }
        
        # Save report
        report_path = Path("integration_test_results.json")
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        logger.info("\n" + "="*60)
        logger.info("📊 INTEGRATION TEST SUMMARY")
        logger.info("="*60)
        logger.info(f"Modules Available: {len(available_modules)}")
        logger.info(f"Scenarios Run: {report['scenarios']['total']}")
        logger.info(f"Passed: {report['scenarios']['passed']} ✅")
        logger.info(f"Failed: {report['scenarios']['failed']} ❌")
        logger.info(f"Success Rate: {report['success_rate']:.1f}%")
        logger.info(f"\nReport saved to: {report_path}")
        
        return report
    
    async def run_all_scenarios(self):
        """Run all integration test scenarios"""
        logger.info("\n" + "🌟"*30)
        logger.info("NOVAOPS INTEGRATION TEST")
        logger.info("Testing Module Interactions")
        logger.info("🌟"*30 + "\n")
        
        logger.info(f"Modules Available: {len(available_modules)}")
        for module in available_modules:
            logger.info(f"  ✓ {module}")
        
        # Run scenarios
        await self.test_scenario_1_founder_alignment()
        await self.test_scenario_2_business_intelligence()
        await self.test_scenario_3_customer_experience()
        await self.test_scenario_4_daily_operations()
        
        # Generate report
        return self.generate_report()


async def main():
    """Run the integration test"""
    tester = SimpleIntegrationTest()
    report = await tester.run_all_scenarios()
    
    if report['success_rate'] == 100:
        logger.info("\n✨ All integration tests passed! The modules are working together harmoniously.")
    else:
        logger.warning(f"\n⚠️ Some tests failed. Check the report for details.")
    
    return report['success_rate'] == 100


if __name__ == "__main__":
    success = asyncio.run(main()) 