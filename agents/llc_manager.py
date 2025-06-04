"""
LLC Manager Agent for NovaOps

This agent manages all LLC entities, vesting schedules, equity tracking,
and financial monitoring for the MystiConnect ecosystem.

Based on the entity structure:
- Seybold Holdings LLC (100% Dylan)
- MystiConnect entities (65/20/15 split via trusts)
- Dylan-only entities (NovaOps, Real Estate, MystiGrow)
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pathlib import Path

# Configure logging
logger = logging.getLogger('novaops.agents.llc_manager')

class Agent:
    """LLC Manager Agent for NovaOps"""
    
    def __init__(self):
        """Initialize the LLC Manager agent"""
        self.name = "llc_manager"
        self.entities = self._load_entities()
        self.vesting_schedules = self._load_vesting()
        self.financial_data = self._load_financials()
        
        logger.info("LLC Manager initialized")
    
    def _load_entities(self) -> Dict[str, Any]:
        """Load entity structure"""
        return {
            "holding_company": {
                "name": "Seybold Holdings LLC",
                "type": "Anonymous Holding Company",
                "jurisdiction": "Wyoming",
                "owner": {"Dylan": 100},
                "purpose": "Holds equity in all subsidiaries"
            },
            "mysticonnect_entities": {
                "ownership_split": {
                    "Dylan": {"percentage": 65, "trust": "Seybold Sovereign Trust"},
                    "Landon": {"percentage": 20, "trust": "Landon Growth Trust"},
                    "Bruce": {"percentage": 15, "trust": "Bruce Legacy Trust"}
                },
                "entities": {
                    "MystiConnect Inc": {
                        "type": "C-Corp",
                        "jurisdiction": "Delaware",
                        "purpose": "App + ANONOVA AI",
                        "revenue_streams": ["subscriptions", "marketplace"]
                    },
                    "MystiLounge LLC": {
                        "type": "LLC",
                        "purpose": "Cannabis + Café",
                        "revenue_streams": ["lounge", "events", "coffee"]
                    },
                    "MystiFestival LLC": {
                        "type": "LLC",
                        "purpose": "Events + Ceremonies",
                        "revenue_streams": ["tickets", "merchandise"]
                    },
                    "MystiBrand LLC": {
                        "type": "LLC",
                        "purpose": "IP Holder",
                        "revenue_streams": ["licensing"]
                    },
                    "MystiFarm LLC": {
                        "type": "LLC",
                        "purpose": "Impact Arm",
                        "launch_date": "2026-01-01",
                        "revenue_streams": ["grants"]
                    }
                }
            },
            "dylan_only_entities": {
                "NovaOps LLC": {
                    "type": "LLC",
                    "owner": {"Dylan": 100},
                    "purpose": "Ops + Backend + AI Infrastructure",
                    "revenue_streams": ["service_fees"]
                },
                "Seybold Real Estate LLC": {
                    "type": "LLC",
                    "owner": {"Dylan": 100},
                    "purpose": "Physical Asset Holding",
                    "assets": ["Denver house", "17-acre property", "Lounge building", "Airbnb cabins"],
                    "revenue_streams": ["rent"]
                },
                "MystiGrow LLC": {
                    "type": "LLC",
                    "owner": {"Dylan": 100},
                    "purpose": "Mushroom Products + Grow Truck",
                    "revenue_streams": ["product_sales"]
                }
            }
        }
    
    def _load_vesting(self) -> Dict[str, Any]:
        """Load vesting schedules"""
        vesting_file = Path("memory/vesting_schedules.json")
        if vesting_file.exists():
            with open(vesting_file, 'r') as f:
                return json.load(f)
        
        # Default vesting schedules
        return {
            "Landon": {
                "total_percentage": 20,
                "vesting_start": None,  # Starts at marijuana lounge opening
                "vesting_period_years": 3,
                "cliff_years": 1,
                "vested_percentage": 0,
                "status": "not_started"
            },
            "Bruce": {
                "total_percentage": 15,
                "vesting_start": None,  # Starts after school completion
                "vesting_period_years": 3,
                "cliff_years": 2,
                "vested_percentage": 0,
                "status": "not_started"
            }
        }
    
    def _load_financials(self) -> Dict[str, Any]:
        """Load financial data"""
        financial_file = Path("memory/financial_data.json")
        if financial_file.exists():
            with open(financial_file, 'r') as f:
                return json.load(f)
        
        # Initialize comprehensive financial tracking
        return {
            "entities": {},
            "inter_entity_flows": [],
            "compliance_deadlines": [],
            "metrics": {
                "revenue_per_llc": {},
                "expenses_per_project": {},
                "monthly_burn_rate": 0,
                "net_profit_by_entity": {},
                "marketing_spend_per_campaign": {},
                "runway_months": 0,
                "customer_ltv": 45.0,  # $3.80/mo * 12 months average
                "customer_cac": 0,
                "bank_accounts": {}
            },
            "fiscal_year": {
                "start": "01-01",
                "end": "12-31"
            },
            "reporting": {
                "last_weekly": None,
                "last_monthly": None,
                "last_quarterly": None,
                "last_annual": None
            }
        }
    
    def _save_vesting(self):
        """Save vesting schedules"""
        vesting_file = Path("memory/vesting_schedules.json")
        with open(vesting_file, 'w') as f:
            json.dump(self.vesting_schedules, f, indent=2)
    
    def _save_financials(self):
        """Save financial data"""
        financial_file = Path("memory/financial_data.json")
        with open(financial_file, 'w') as f:
            json.dump(self.financial_data, f, indent=2)
    
    def process(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process LLC management commands"""
        command = command.lower().strip()
        
        if "entity" in command and "list" in command:
            return self.list_entities()
        
        if "vesting" in command:
            if "start" in command:
                return self.start_vesting(command, context)
            elif "check" in command or "status" in command:
                return self.check_vesting()
        
        if "financial" in command or "finance" in command:
            return self.get_financial_summary()
        
        if "compliance" in command:
            return self.check_compliance()
        
        if "ownership" in command:
            return self.get_ownership_breakdown()
        
        if "flow" in command or "transaction" in command:
            return self.track_inter_entity_flow(command, context)
        
        return {
            "status": "success",
            "message": "LLC Manager ready. Available commands: list entities, check vesting, financial summary, compliance, ownership breakdown"
        }
    
    def list_entities(self) -> Dict[str, Any]:
        """List all managed entities"""
        result = {
            "status": "success",
            "holding_company": self.entities["holding_company"],
            "mysticonnect_entities": self.entities["mysticonnect_entities"]["entities"],
            "dylan_only_entities": self.entities["dylan_only_entities"],
            "total_entities": len(self.entities["mysticonnect_entities"]["entities"]) + len(self.entities["dylan_only_entities"]) + 1
        }
        return result
    
    def start_vesting(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Start vesting for a founder"""
        if context and "founder" in context:
            founder = context["founder"]
            if founder in self.vesting_schedules:
                self.vesting_schedules[founder]["vesting_start"] = datetime.now().isoformat()
                self.vesting_schedules[founder]["status"] = "active"
                self._save_vesting()
                
                return {
                    "status": "success",
                    "message": f"Vesting started for {founder}",
                    "details": self.vesting_schedules[founder]
                }
        
        return {
            "status": "error",
            "message": "Please specify founder (Landon or Bruce)"
        }
    
    def check_vesting(self) -> Dict[str, Any]:
        """Check current vesting status"""
        vesting_status = {}
        
        for founder, schedule in self.vesting_schedules.items():
            if schedule["vesting_start"]:
                start_date = datetime.fromisoformat(schedule["vesting_start"])
                elapsed = datetime.now() - start_date
                years_elapsed = elapsed.days / 365.25
                
                # Check cliff
                if years_elapsed < schedule["cliff_years"]:
                    vested_pct = 0
                    status = f"In cliff period ({schedule['cliff_years']} years)"
                else:
                    # Linear vesting after cliff
                    vesting_years = schedule["vesting_period_years"] - schedule["cliff_years"]
                    years_after_cliff = years_elapsed - schedule["cliff_years"]
                    vested_pct = min(100, (years_after_cliff / vesting_years) * 100)
                    status = f"Vesting ({vested_pct:.1f}% vested)"
                
                vesting_status[founder] = {
                    "total_equity": schedule["total_percentage"],
                    "vested_percentage": vested_pct,
                    "vested_equity": schedule["total_percentage"] * (vested_pct / 100),
                    "status": status,
                    "years_elapsed": round(years_elapsed, 2)
                }
            else:
                vesting_status[founder] = {
                    "total_equity": schedule["total_percentage"],
                    "vested_percentage": 0,
                    "vested_equity": 0,
                    "status": schedule["status"]
                }
        
        return {
            "status": "success",
            "vesting_status": vesting_status,
            "dylan_equity": 65  # Dylan's equity is not subject to vesting
        }
    
    def get_financial_summary(self) -> Dict[str, Any]:
        """Get financial summary across all entities"""
        summary = {
            "total_revenue": 0,
            "total_expenses": 0,
            "by_entity": {},
            "inter_entity_flows": self.financial_data.get("inter_entity_flows", [])
        }
        
        for entity, data in self.financial_data.get("entities", {}).items():
            revenue = data.get("revenue", 0)
            expenses = data.get("expenses", 0)
            
            summary["total_revenue"] += revenue
            summary["total_expenses"] += expenses
            summary["by_entity"][entity] = {
                "revenue": revenue,
                "expenses": expenses,
                "profit": revenue - expenses
            }
        
        return {
            "status": "success",
            "financial_summary": summary,
            "net_profit": summary["total_revenue"] - summary["total_expenses"]
        }
    
    def check_compliance(self) -> Dict[str, Any]:
        """Check compliance deadlines"""
        upcoming_deadlines = []
        overdue = []
        
        for deadline in self.financial_data.get("compliance_deadlines", []):
            deadline_date = datetime.fromisoformat(deadline["date"])
            if deadline_date < datetime.now():
                overdue.append(deadline)
            elif deadline_date < datetime.now() + timedelta(days=30):
                upcoming_deadlines.append(deadline)
        
        return {
            "status": "success",
            "overdue": overdue,
            "upcoming_30_days": upcoming_deadlines,
            "total_deadlines": len(self.financial_data.get("compliance_deadlines", []))
        }
    
    def get_ownership_breakdown(self) -> Dict[str, Any]:
        """Get detailed ownership breakdown"""
        breakdown = {
            "holding_company": self.entities["holding_company"]["owner"],
            "mysticonnect_entities": {},
            "dylan_only_entities": {}
        }
        
        # Calculate actual ownership based on vesting
        vesting_status = self.check_vesting()["vesting_status"]
        
        for entity in self.entities["mysticonnect_entities"]["entities"]:
            breakdown["mysticonnect_entities"][entity] = {
                "Dylan": 65,
                "Landon": vesting_status["Landon"]["vested_equity"],
                "Bruce": vesting_status["Bruce"]["vested_equity"],
                "Unvested": (20 - vesting_status["Landon"]["vested_equity"]) + 
                           (15 - vesting_status["Bruce"]["vested_equity"])
            }
        
        for entity, data in self.entities["dylan_only_entities"].items():
            breakdown["dylan_only_entities"][entity] = data["owner"]
        
        return {
            "status": "success",
            "ownership_breakdown": breakdown
        }
    
    def track_inter_entity_flow(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Track money flow between entities"""
        if context and all(k in context for k in ["from_entity", "to_entity", "amount", "purpose"]):
            flow = {
                "date": datetime.now().isoformat(),
                "from": context["from_entity"],
                "to": context["to_entity"],
                "amount": context["amount"],
                "purpose": context["purpose"]
            }
            
            self.financial_data["inter_entity_flows"].append(flow)
            self._save_financials()
            
            return {
                "status": "success",
                "message": "Inter-entity flow recorded",
                "flow": flow
            }
        
        # Return recent flows
        recent_flows = self.financial_data.get("inter_entity_flows", [])[-10:]
        return {
            "status": "success",
            "recent_flows": recent_flows,
            "total_flows": len(self.financial_data.get("inter_entity_flows", []))
        }
    
    def track_revenue(self, entity: str, amount: float, source: str = "general") -> Dict[str, Any]:
        """Track revenue for an entity"""
        if entity not in self.financial_data["metrics"]["revenue_per_llc"]:
            self.financial_data["metrics"]["revenue_per_llc"][entity] = []
        
        revenue_entry = {
            "amount": amount,
            "source": source,
            "date": datetime.now().isoformat()
        }
        
        self.financial_data["metrics"]["revenue_per_llc"][entity].append(revenue_entry)
        
        # Update entity totals
        if entity not in self.financial_data["entities"]:
            self.financial_data["entities"][entity] = {"revenue": 0, "expenses": 0}
        
        self.financial_data["entities"][entity]["revenue"] += amount
        self._save_financials()
        
        return {
            "status": "success",
            "message": f"Tracked ${amount:,.2f} revenue for {entity}",
            "new_total": self.financial_data["entities"][entity]["revenue"]
        }
    
    def track_expense(self, entity: str, amount: float, project: str = "operations", category: str = "general") -> Dict[str, Any]:
        """Track expense for an entity and project"""
        # Track by entity
        if entity not in self.financial_data["entities"]:
            self.financial_data["entities"][entity] = {"revenue": 0, "expenses": 0}
        
        self.financial_data["entities"][entity]["expenses"] += amount
        
        # Track by project
        if project not in self.financial_data["metrics"]["expenses_per_project"]:
            self.financial_data["metrics"]["expenses_per_project"][project] = []
        
        expense_entry = {
            "entity": entity,
            "amount": amount,
            "category": category,
            "date": datetime.now().isoformat()
        }
        
        self.financial_data["metrics"]["expenses_per_project"][project].append(expense_entry)
        self._save_financials()
        
        return {
            "status": "success",
            "message": f"Tracked ${amount:,.2f} expense for {entity} - {project}",
            "new_total": self.financial_data["entities"][entity]["expenses"]
        }
    
    def calculate_runway(self) -> Dict[str, Any]:
        """Calculate runway based on current cash and burn rate"""
        # Calculate monthly burn rate
        total_monthly_expenses = 0
        for entity, data in self.financial_data["entities"].items():
            # Assume expenses are monthly for now
            total_monthly_expenses += data.get("expenses", 0) / 12
        
        self.financial_data["metrics"]["monthly_burn_rate"] = total_monthly_expenses
        
        # Get total cash (would need bank account integration)
        total_cash = sum(self.financial_data["metrics"]["bank_accounts"].values())
        
        # Calculate runway
        if total_monthly_expenses > 0:
            runway_months = total_cash / total_monthly_expenses
            self.financial_data["metrics"]["runway_months"] = runway_months
        else:
            runway_months = float('inf')
        
        self._save_financials()
        
        return {
            "status": "success",
            "monthly_burn_rate": total_monthly_expenses,
            "total_cash": total_cash,
            "runway_months": runway_months,
            "runway_date": (datetime.now() + timedelta(days=runway_months * 30)).strftime("%Y-%m-%d") if runway_months != float('inf') else "Indefinite"
        }
    
    def track_marketing_spend(self, campaign: str, amount: float, entity: str = "MystiConnect Inc") -> Dict[str, Any]:
        """Track marketing spend per campaign"""
        if campaign not in self.financial_data["metrics"]["marketing_spend_per_campaign"]:
            self.financial_data["metrics"]["marketing_spend_per_campaign"][campaign] = {
                "total": 0,
                "entries": []
            }
        
        entry = {
            "amount": amount,
            "entity": entity,
            "date": datetime.now().isoformat()
        }
        
        self.financial_data["metrics"]["marketing_spend_per_campaign"][campaign]["entries"].append(entry)
        self.financial_data["metrics"]["marketing_spend_per_campaign"][campaign]["total"] += amount
        
        # Also track as expense
        self.track_expense(entity, amount, "marketing", campaign)
        
        return {
            "status": "success",
            "message": f"Tracked ${amount:,.2f} marketing spend for {campaign}",
            "campaign_total": self.financial_data["metrics"]["marketing_spend_per_campaign"][campaign]["total"]
        }
    
    def update_bank_account(self, entity: str, account_name: str, balance: float) -> Dict[str, Any]:
        """Update bank account balance"""
        account_key = f"{entity}_{account_name}"
        self.financial_data["metrics"]["bank_accounts"][account_key] = balance
        self._save_financials()
        
        return {
            "status": "success",
            "message": f"Updated {entity} {account_name} balance to ${balance:,.2f}",
            "total_cash": sum(self.financial_data["metrics"]["bank_accounts"].values())
        }
    
    def generate_financial_report(self, report_type: str = "weekly") -> Dict[str, Any]:
        """Generate financial reports (weekly, monthly, quarterly, annual)"""
        report = {
            "type": report_type,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "entities": {},
            "totals": {
                "revenue": 0,
                "expenses": 0,
                "net_profit": 0,
                "marketing_spend": 0
            },
            "metrics": {
                "burn_rate": self.financial_data["metrics"]["monthly_burn_rate"],
                "runway_months": self.financial_data["metrics"]["runway_months"],
                "customer_ltv": self.financial_data["metrics"]["customer_ltv"],
                "customer_cac": self.financial_data["metrics"]["customer_cac"]
            }
        }
        
        # Compile entity data
        for entity, data in self.financial_data["entities"].items():
            revenue = data.get("revenue", 0)
            expenses = data.get("expenses", 0)
            profit = revenue - expenses
            
            report["entities"][entity] = {
                "revenue": revenue,
                "expenses": expenses,
                "net_profit": profit,
                "margin": (profit / revenue * 100) if revenue > 0 else 0
            }
            
            report["totals"]["revenue"] += revenue
            report["totals"]["expenses"] += expenses
            report["totals"]["net_profit"] += profit
        
        # Add marketing spend
        for campaign, data in self.financial_data["metrics"]["marketing_spend_per_campaign"].items():
            report["totals"]["marketing_spend"] += data["total"]
        
        # Update last report date
        self.financial_data["reporting"][f"last_{report_type}"] = datetime.now().isoformat()
        self._save_financials()
        
        return {
            "status": "success",
            "report": report,
            "summary": f"{report_type.capitalize()} report generated. Net profit: ${report['totals']['net_profit']:,.2f}"
        }
    
    def track_customer_metrics(self, new_customers: int, acquisition_cost: float) -> Dict[str, Any]:
        """Track customer acquisition metrics"""
        # Update CAC
        if new_customers > 0:
            self.financial_data["metrics"]["customer_cac"] = acquisition_cost / new_customers
        
        # Calculate total customer value
        total_customer_value = new_customers * self.financial_data["metrics"]["customer_ltv"]
        
        self._save_financials()
        
        return {
            "status": "success",
            "new_customers": new_customers,
            "cac": self.financial_data["metrics"]["customer_cac"],
            "ltv": self.financial_data["metrics"]["customer_ltv"],
            "ltv_cac_ratio": self.financial_data["metrics"]["customer_ltv"] / self.financial_data["metrics"]["customer_cac"] if self.financial_data["metrics"]["customer_cac"] > 0 else 0,
            "projected_value": total_customer_value
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            "status": "operational",
            "entities_managed": len(self.entities["mysticonnect_entities"]["entities"]) + 
                              len(self.entities["dylan_only_entities"]) + 1,
            "active_vesting": sum(1 for v in self.vesting_schedules.values() if v["status"] == "active"),
            "compliance_overdue": len([d for d in self.financial_data.get("compliance_deadlines", []) 
                                     if datetime.fromisoformat(d["date"]) < datetime.now()])
        }
    
    def get_tools(self) -> Dict[str, callable]:
        """Get available tools"""
        return {
            "list_entities": self.list_entities,
            "check_vesting": self.check_vesting,
            "get_financial_summary": self.get_financial_summary,
            "check_compliance": self.check_compliance,
            "get_ownership_breakdown": self.get_ownership_breakdown
        } 