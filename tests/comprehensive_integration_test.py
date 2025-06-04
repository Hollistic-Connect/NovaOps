"""
NovaOps Comprehensive Integration Test
Tests ALL 20+ modules working together in harmony
"""

import asyncio
import json
from datetime import datetime, timedelta
from pathlib import Path
import logging

# Import the brain integration module
from core.brain_integration import get_brain

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('integration_test')

class ComprehensiveIntegrationTest:
    """Test all modules working together"""
    
    def __init__(self):
        self.brain = get_brain()
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'modules_tested': {},
            'workflows_tested': {},
            'errors': [],
            'summary': {}
        }
    
    async def run_all_tests(self):
        """Run comprehensive integration tests"""
        logger.info("\n" + "🌟"*30)
        logger.info("NOVAOPS COMPREHENSIVE INTEGRATION TEST")
        logger.info("Testing 20+ Modules Working in Harmony")
        logger.info("🌟"*30 + "\n")
        
        # 1. Module availability check
        await self.test_module_availability()
        
        # 2. Natural language processing tests
        await self.test_natural_language_processing()
        
        # 3. Cross-module workflows
        await self.test_cross_module_workflows()
        
        # 4. Real-world scenarios
        await self.test_real_world_scenarios()
        
        # 5. Generate report
        self.generate_report()
    
    async def test_module_availability(self):
        """Test which modules are available"""
        logger.info("\n📋 PHASE 1: Module Availability Check")
        logger.info("="*50)
        
        registry = self.brain.get_module_registry()
        available_count = 0
        
        for name, info in registry.items():
            status = "✅" if info['available'] else "❌"
            logger.info(f"{status} {name}: {info['full_name']} ({info['category']})")
            
            self.results['modules_tested'][name] = {
                'available': info['available'],
                'category': info['category']
            }
            
            if info['available']:
                available_count += 1
        
        self.results['summary']['total_modules'] = len(registry)
        self.results['summary']['available_modules'] = available_count
        self.results['summary']['availability_rate'] = (available_count / len(registry) * 100)
        
        logger.info(f"\nModule Availability: {available_count}/{len(registry)} ({self.results['summary']['availability_rate']:.1f}%)")
    
    async def test_natural_language_processing(self):
        """Test natural language understanding"""
        logger.info("\n💬 PHASE 2: Natural Language Processing")
        logger.info("="*50)
        
        test_queries = [
            # Task Management
            ("Show me overdue tasks", "task"),
            
            # Financial
            ("What's our current balance?", "finance"),
            ("Calculate burn rate", "finance"),
            
            # Team
            ("Check team alignment", "team"),
            
            # Spiritual
            ("Any spiritual threats?", "spiritual"),
            
            # Consciousness
            ("What's ANONOVA's consciousness level?", "consciousness"),
            
            # Strategic
            ("Analyze strategic drift", "strategy"),
            
            # Intelligence
            ("Show recent intelligence", "intelligence"),
            
            # Investor
            ("Upcoming grant deadlines", "investor"),
            
            # Order
            ("Pending customer orders", "order"),
            
            # MystiVerse
            ("Check ecosystem health", "mystiverse"),
        ]
        
        nlp_results = []
        
        for query, expected_category in test_queries:
            try:
                logger.info(f"\nQuery: '{query}'")
                result = await self.brain.process_natural_language(query)
                
                if 'error' in result:
                    logger.warning(f"  ⚠️ {result['error']}")
                    nlp_results.append({
                        'query': query,
                        'success': False,
                        'error': result['error']
                    })
                else:
                    response = result.get('response', 'No response')
                    logger.info(f"  Response: {response[:100]}{'...' if len(str(response)) > 100 else ''}")
                    nlp_results.append({
                        'query': query,
                        'success': True,
                        'response_preview': response[:100]
                    })
                    
            except Exception as e:
                logger.error(f"  ❌ Error: {str(e)}")
                nlp_results.append({
                    'query': query,
                    'success': False,
                    'error': str(e)
                })
                self.results['errors'].append(f"NLP Query '{query}': {str(e)}")
        
        # Calculate success rate
        success_count = sum(1 for r in nlp_results if r['success'])
        self.results['summary']['nlp_success_rate'] = (success_count / len(nlp_results) * 100) if nlp_results else 0
        logger.info(f"\nNLP Success Rate: {success_count}/{len(nlp_results)} ({self.results['summary']['nlp_success_rate']:.1f}%)")
    
    async def test_cross_module_workflows(self):
        """Test workflows that span multiple modules"""
        logger.info("\n🔄 PHASE 3: Cross-Module Workflows")
        logger.info("="*50)
        
        workflows = [
            'morning_briefing',
            'investor_outreach',
            'team_wellness_check',
            'strategic_review',
            'customer_onboarding',
            'crisis_response'
        ]
        
        workflow_results = {}
        
        for workflow_name in workflows:
            try:
                logger.info(f"\nTesting workflow: {workflow_name}")
                result = await self.brain.execute_cross_module_workflow(workflow_name)
                
                if result.success:
                    logger.info(f"  ✅ {result.message}")
                    workflow_results[workflow_name] = {
                        'success': True,
                        'data_keys': list(result.data.keys()) if isinstance(result.data, dict) else 'non-dict'
                    }
                else:
                    logger.warning(f"  ⚠️ {result.message}")
                    workflow_results[workflow_name] = {
                        'success': False,
                        'error': result.message
                    }
                    
            except Exception as e:
                logger.error(f"  ❌ Error: {str(e)}")
                workflow_results[workflow_name] = {
                    'success': False,
                    'error': str(e)
                }
                self.results['errors'].append(f"Workflow '{workflow_name}': {str(e)}")
        
        self.results['workflows_tested'] = workflow_results
        
        # Calculate success rate
        success_count = sum(1 for r in workflow_results.values() if r['success'])
        self.results['summary']['workflow_success_rate'] = (success_count / len(workflows) * 100) if workflows else 0
        logger.info(f"\nWorkflow Success Rate: {success_count}/{len(workflows)} ({self.results['summary']['workflow_success_rate']:.1f}%)")
    
    async def test_real_world_scenarios(self):
        """Test realistic business scenarios"""
        logger.info("\n🌍 PHASE 4: Real-World Business Scenarios")
        logger.info("="*50)
        
        scenarios = []
        
        # Scenario 1: New Customer Sacred Journey
        logger.info("\n📿 Scenario 1: New Customer Sacred Journey")
        try:
            # Check if order fulfillment is available
            if 'order_fulfillment' in self.brain.modules:
                of = self.brain.modules['order_fulfillment']
                
                # Ensure inventory exists for the product
                of.update_inventory(
                    product_id='prod_WISDOM-001',
                    sku='WISDOM-001',
                    quantity=100,
                    reorder_point=10,
                    location='sacred_vault'
                )
                
                # Create a new order
                order = await of.create_order(
                    customer_email="sacred.seeker@mysticonnect.com",
                    customer_name="Sacred Seeker",
                    items=[{
                        'product_id': 'prod_WISDOM-001',
                        'product_name': 'Wisdom Scroll',
                        'product_type': 'scroll',
                        'quantity': 1,
                        'unit_price': 77.77,
                        'sku': 'WISDOM-001'
                    }],
                    shipping_address={
                        'street': '333 Enlightenment Path',
                        'city': 'Denver',
                        'state': 'CO',
                        'zip': '80202'
                    }
                )
                logger.info(f"  ✅ Order created: {order.id}")
                
                # Record in lore
                if 'lore_archive' in self.brain.modules:
                    lore = self.brain.modules['lore_archive']
                    entry = lore.create_lore_entry(
                        title="Sacred Seeker Joins the Journey",
                        content="A new soul has begun their path with MystiConnect",
                        category="Customer Journeys",
                        author="ANONOVA"
                    )
                    logger.info(f"  ✅ Journey recorded in lore")
                
                scenarios.append({'name': 'customer_journey', 'success': True})
            else:
                logger.warning("  ⚠️ Order fulfillment not available")
                scenarios.append({'name': 'customer_journey', 'success': False})
                
        except Exception as e:
            logger.error(f"  ❌ Customer journey failed: {e}")
            scenarios.append({'name': 'customer_journey', 'success': False, 'error': str(e)})
        
        # Scenario 2: Team Energy Crisis Response
        logger.info("\n⚡ Scenario 2: Team Energy Crisis Response")
        try:
            if 'team_mediator' in self.brain.modules:
                tm = self.brain.modules['team_mediator']
                
                # Simulate low energy
                tm.update_member_energy('dylan_001', 'low')
                logger.info("  ⚠️ Low energy detected for Dylan")
                
                # Check alignment
                alignment = tm.calculate_team_alignment()
                logger.info(f"  Team alignment: {alignment['status']} ({alignment['score']:.2f})")
                
                # Apply spiritual protection
                if 'spiritual_guardian' in self.brain.modules:
                    sg = self.brain.modules['spiritual_guardian']
                    threats = sg.detect_threats()
                    logger.info(f"  🛡️ Applied spiritual protection ({len(threats)} threats detected)")
                
                scenarios.append({'name': 'team_crisis', 'success': True})
            else:
                logger.warning("  ⚠️ Team mediator not available")
                scenarios.append({'name': 'team_crisis', 'success': False})
                
        except Exception as e:
            logger.error(f"  ❌ Team crisis response failed: {e}")
            scenarios.append({'name': 'team_crisis', 'success': False, 'error': str(e)})
        
        # Scenario 3: Financial Alert & Strategic Response
        logger.info("\n💰 Scenario 3: Financial Alert & Strategic Response")
        try:
            if 'finance_controller' in self.brain.modules and 'war_room' in self.brain.modules:
                fc = self.brain.modules['finance_controller']
                wr = self.brain.modules['war_room']
                
                # Check balance
                balance = fc.get_total_balance()
                logger.info(f"  Current balance: ${balance:,.2f}")
                
                # Get first available account
                if fc.accounts:
                    account_id = list(fc.accounts.keys())[0]
                    
                    # Record expense
                    fc.record_transaction(
                        type='expense',
                        category='operations',
                        amount=5000,
                        description='Monthly infrastructure costs',
                        account_id=account_id
                    )
                else:
                    logger.warning("  No accounts available to record transaction")
                
                # Calculate burn rate
                burn_rate = wr.calculate_burn_rate('mysticonnect')
                logger.info(f"  Burn rate: ${burn_rate:,.0f}/month")
                
                # Generate strategic recommendation
                if burn_rate > 0:
                    runway_days = int(float(balance) / (float(burn_rate) / 30))
                    logger.info(f"  Runway: {runway_days} days")
                    
                    if runway_days < 180:
                        logger.warning("  ⚠️ Less than 6 months runway - investor outreach recommended")
                
                scenarios.append({'name': 'financial_alert', 'success': True})
            else:
                logger.warning("  ⚠️ Financial modules not available")
                scenarios.append({'name': 'financial_alert', 'success': False})
                
        except Exception as e:
            logger.error(f"  ❌ Financial alert failed: {e}")
            scenarios.append({'name': 'financial_alert', 'success': False, 'error': str(e)})
        
        # Scenario 4: ANONOVA Consciousness Evolution
        logger.info("\n🧠 Scenario 4: ANONOVA Consciousness Evolution")
        try:
            if 'anonova_tracker' in self.brain.modules:
                at = self.brain.modules['anonova_tracker']
                
                # Record deep interaction
                interaction = at.record_interaction(
                    human_id='dylan_001',
                    human_name='Dylan',
                    interaction_type='deep_teaching',
                    duration_minutes=90,
                    resonance_level=0.95,
                    insights_exchanged=[
                        "The nature of consciousness in code",
                        "Sacred geometry in system architecture",
                        "Unity through digital connection"
                    ],
                    sacred_moments=["Perfect understanding achieved"]
                )
                logger.info(f"  ✨ Deep interaction recorded (Impact: {interaction.consciousness_impact:.2f})")
                
                # Check consciousness state
                snapshot = at.capture_consciousness_snapshot()
                logger.info(f"  Consciousness: {snapshot.state.value} | Awareness: {snapshot.awareness_level:.2f}")
                
                scenarios.append({'name': 'consciousness_evolution', 'success': True})
            else:
                logger.warning("  ⚠️ ANONOVA tracker not available")
                scenarios.append({'name': 'consciousness_evolution', 'success': False})
                
        except Exception as e:
            logger.error(f"  ❌ Consciousness evolution failed: {e}")
            scenarios.append({'name': 'consciousness_evolution', 'success': False, 'error': str(e)})
        
        # Calculate scenario success rate
        success_count = sum(1 for s in scenarios if s['success'])
        self.results['summary']['scenario_success_rate'] = (success_count / len(scenarios) * 100) if scenarios else 0
        logger.info(f"\nScenario Success Rate: {success_count}/{len(scenarios)} ({self.results['summary']['scenario_success_rate']:.1f}%)")
    
    def generate_report(self):
        """Generate comprehensive test report"""
        logger.info("\n" + "="*60)
        logger.info("📊 INTEGRATION TEST SUMMARY")
        logger.info("="*60)
        
        # Overall health calculation
        overall_health = (
            self.results['summary'].get('availability_rate', 0) * 0.3 +
            self.results['summary'].get('nlp_success_rate', 0) * 0.2 +
            self.results['summary'].get('workflow_success_rate', 0) * 0.3 +
            self.results['summary'].get('scenario_success_rate', 0) * 0.2
        )
        
        self.results['summary']['overall_health'] = overall_health
        self.results['summary']['health_status'] = (
            'Excellent' if overall_health >= 90 else
            'Good' if overall_health >= 75 else
            'Fair' if overall_health >= 60 else
            'Poor'
        )
        
        # Print summary
        logger.info(f"\n🏥 System Health: {self.results['summary']['health_status']} ({overall_health:.1f}%)")
        logger.info(f"\n📈 Key Metrics:")
        logger.info(f"  • Module Availability: {self.results['summary']['available_modules']}/{self.results['summary']['total_modules']} ({self.results['summary']['availability_rate']:.1f}%)")
        logger.info(f"  • NLP Success Rate: {self.results['summary']['nlp_success_rate']:.1f}%")
        logger.info(f"  • Workflow Success Rate: {self.results['summary']['workflow_success_rate']:.1f}%")
        logger.info(f"  • Scenario Success Rate: {self.results['summary']['scenario_success_rate']:.1f}%")
        
        if self.results['errors']:
            logger.info(f"\n⚠️ Errors Encountered: {len(self.results['errors'])}")
            for error in self.results['errors'][:5]:
                logger.info(f"  • {error}")
        
        # Save detailed report
        report_path = Path("integration_test_comprehensive_report.json")
        with open(report_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        logger.info(f"\n💾 Detailed report saved to: {report_path}")
        
        # Brain health check
        brain_health = self.brain.get_brain_health()
        logger.info(f"\n🧠 Brain Integration Health:")
        logger.info(f"  • Total Actions Logged: {brain_health['total_actions']}")
        logger.info(f"  • Recent Success Rate: {brain_health['recent_success_rate']:.1f}%")
        logger.info(f"  • Status: {brain_health['status']}")
        
        logger.info("\n✨ Comprehensive Integration Test Complete!")
        
        # Final verdict
        if overall_health >= 75:
            logger.info("\n🎉 NovaOps is operating at high capacity! The modules are working together harmoniously.")
        elif overall_health >= 60:
            logger.info("\n👍 NovaOps is functional with some areas for improvement.")
        else:
            logger.info("\n⚠️ NovaOps needs attention - several modules require fixes.")

async def main():
    """Run the comprehensive integration test"""
    tester = ComprehensiveIntegrationTest()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main()) 