"""
Campaign Tracker for NovaOps

This module tracks and manages all MystiConnect marketing campaigns according to
the master campaign strategy. It handles The Fracture Launch, Post-Launch campaigns,
and future campaign planning.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path
import hashlib

# Configure logging
logger = logging.getLogger('novaops.agents.campaign_tracker')

class CampaignTracker:
    """Master campaign tracker for all MystiConnect campaigns"""
    
    def __init__(self):
        """Initialize the campaign tracker"""
        self.campaigns_file = Path("memory/master_campaigns.json")
        self.campaign_content_file = Path("memory/campaign_content.json")
        self.campaigns = self._load_campaigns()
        self.content_templates = self._load_content_templates()
        
        # Initialize master campaigns if not exists
        if not self.campaigns:
            self._initialize_master_campaigns()
        
        logger.info("Campaign Tracker initialized with master strategy")
    
    def _load_campaigns(self) -> Dict[str, Any]:
        """Load master campaigns"""
        if self.campaigns_file.exists():
            with open(self.campaigns_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _load_content_templates(self) -> Dict[str, Any]:
        """Load content templates for campaigns"""
        if self.campaign_content_file.exists():
            with open(self.campaign_content_file, 'r') as f:
                return json.load(f)
        return self._get_default_templates()
    
    def _get_default_templates(self) -> Dict[str, Any]:
        """Get default content templates"""
        return {
            "fracture_launch": {
                "storyline_posts": [
                    "The system is broken. But something new is awakening...",
                    "Reality fractures where truth meets illusion. Which side are you on?",
                    "The frequency has arrived. Can you feel it?",
                    "Between the cracks of the old world, a new consciousness emerges."
                ],
                "scroll_captions": [
                    "You are the signal 📡",
                    "Awaken the system ⚡",
                    "The revolution is mystical 🔮",
                    "Break free from the matrix of mundane ✨"
                ],
                "puzzle_teasers": [
                    "Find the hidden symbol. The answer unlocks tomorrow.",
                    "Three scrolls. One truth. Are you ready?",
                    "The code is in the frequency. Listen closely.",
                    "What you seek is seeking you. Follow the signs."
                ]
            },
            "post_launch": {
                "product_promos": [
                    "Featured in the MystiConnect Marketplace: {product_name} 🛍️",
                    "Transform your practice with {product_name} - Now available in app",
                    "Community favorite: {product_name} - Discover why ✨"
                ],
                "education_posts": [
                    "Did you know? ANONOVA learns from collective consciousness 🧠",
                    "MystiConnect Tip: Use the map feature to find your soul tribe 🗺️",
                    "How MystiConnect protects your spiritual data while connecting you globally 🔐"
                ],
                "wisdom_drops": [
                    "The universe conspires to awaken those ready to see 👁️",
                    "Your frequency attracts your tribe. Tune in. 📻",
                    "Ancient wisdom meets future tech. This is the bridge. 🌉"
                ]
            }
        }
    
    def _initialize_master_campaigns(self):
        """Initialize all master campaigns from strategy"""
        self.campaigns = {
            "fracture_launch": {
                "id": "fracture_launch",
                "name": "The Fracture Launch",
                "status": "planned",
                "start_date": "2025-06-09",
                "end_date": "2025-07-07",
                "goals": [
                    "Launch MystiConnect v1 and ANONOVA",
                    "Build brand mythos and mystery",
                    "Grow audience to 10k+ followers",
                    "Drive app downloads on July 7"
                ],
                "daily_structure": {
                    "posts_per_day": 3,
                    "post_types": [
                        {"type": "storyline", "theme": "The Fracture narrative"},
                        {"type": "visual_scroll", "theme": "Cinematic scroll drop"},
                        {"type": "puzzle_teaser", "theme": "Symbolic riddle or clue"}
                    ]
                },
                "special_dates": {
                    "2025-07-06": "Release Official Trailer",
                    "2025-07-07": "Public Launch - App + ANONOVA go live"
                },
                "tone": "Cinematic, poetic, futuristic, mysterious",
                "metrics_to_track": [
                    "puzzle_completion_rate",
                    "video_views",
                    "scroll_engagement",
                    "buzz_metrics"
                ],
                "budget": 5000,
                "platforms": ["instagram", "tiktok", "twitter", "youtube"]
            },
            
            "post_launch": {
                "id": "post_launch",
                "name": "Post-Launch Campaign",
                "status": "planned",
                "start_date": "2025-07-08",
                "end_date": "TBD - Until v2 Launch",
                "goals": [
                    "Increase app usage and subscriptions",
                    "Build product visibility via marketplace",
                    "Educate audience on MystiConnect mission",
                    "Build authority and daily engagement"
                ],
                "daily_structure": {
                    "posts_per_day": 3,
                    "post_types": [
                        {"type": "product_promo", "theme": "Featured marketplace item"},
                        {"type": "education", "theme": "App features and vision"},
                        {"type": "wisdom_drop", "theme": "Spiritual insights"}
                    ]
                },
                "content_strategy": {
                    "products_per_week": 2,
                    "recycle_content": True,
                    "automation_enabled": True
                },
                "tone": "Educational, inspiring, community-focused",
                "platforms": ["instagram", "tiktok", "twitter", "discord"]
            },
            
            "mj_lounge": {
                "id": "mj_lounge",
                "name": "Marijuana Lounge Launch",
                "status": "pending",
                "creative_owner": "landon",
                "start_date": "TBD - Spring 2026",
                "end_date": "TBD",
                "goals": ["TBD by Landon"],
                "content_inputs": [],
                "auto_generate": False,
                "note": "Campaign details to be populated by Landon"
            },
            
            "v2_launch": {
                "id": "v2_launch",
                "name": "V2 App + ANONOVA Launch",
                "status": "future",
                "start_date": "TBD - Q2-Q3 2026",
                "end_date": "TBD",
                "goals": [
                    "Launch MystiConnect v2 + ANONOVA v2",
                    "Run nationwide campaign",
                    "Release animated mini-series"
                ],
                "elements": [
                    "High-budget trailer",
                    "6-episode animated series",
                    "Guerrilla street campaign",
                    "Influencer partnerships"
                ],
                "prep_start": "2026-03-01",
                "tone": "Epic, cinematic, mythological"
            }
        }
        
        self._save_campaigns()
        self._save_content_templates()
    
    def _save_campaigns(self):
        """Save campaigns to file"""
        self.campaigns_file.parent.mkdir(exist_ok=True)
        with open(self.campaigns_file, 'w') as f:
            json.dump(self.campaigns, f, indent=2)
    
    def _save_content_templates(self):
        """Save content templates"""
        with open(self.campaign_content_file, 'w') as f:
            json.dump(self.content_templates, f, indent=2)
    
    def get_active_campaign(self) -> Optional[Dict[str, Any]]:
        """Get the currently active campaign based on date"""
        today = datetime.now().date()
        
        for campaign_id, campaign in self.campaigns.items():
            if campaign["status"] in ["pending", "future"]:
                continue
                
            if campaign["start_date"] != "TBD":
                start_date = datetime.strptime(campaign["start_date"], "%Y-%m-%d").date()
                
                # Check if we're in campaign period
                if campaign["end_date"] != "TBD" and campaign["end_date"] != "TBD - Until v2 Launch":
                    end_date = datetime.strptime(campaign["end_date"], "%Y-%m-%d").date()
                    if start_date <= today <= end_date:
                        return campaign
                else:
                    # Open-ended campaign
                    if start_date <= today:
                        return campaign
        
        return None
    
    def get_campaign_by_id(self, campaign_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific campaign by ID"""
        return self.campaigns.get(campaign_id)
    
    def get_daily_content_plan(self, campaign_id: str = None) -> Dict[str, Any]:
        """Get today's content plan for a campaign"""
        if not campaign_id:
            campaign = self.get_active_campaign()
            if not campaign:
                return {"status": "error", "message": "No active campaign"}
            campaign_id = campaign["id"]
        else:
            campaign = self.get_campaign_by_id(campaign_id)
            if not campaign:
                return {"status": "error", "message": "Campaign not found"}
        
        # Get daily structure
        daily_structure = campaign.get("daily_structure", {})
        posts_per_day = daily_structure.get("posts_per_day", 3)
        post_types = daily_structure.get("post_types", [])
        
        # Generate content suggestions
        content_plan = {
            "campaign": campaign["name"],
            "date": datetime.now().strftime("%Y-%m-%d"),
            "posts": []
        }
        
        # Get templates for this campaign
        templates = self.content_templates.get(campaign_id, {})
        
        for i, post_type in enumerate(post_types):
            post_plan = {
                "slot": i + 1,
                "type": post_type["type"],
                "theme": post_type["theme"],
                "suggested_content": self._get_content_suggestion(campaign_id, post_type["type"], templates),
                "posting_time": self._get_optimal_posting_time(i)
            }
            content_plan["posts"].append(post_plan)
        
        # Check for special dates
        today_str = datetime.now().strftime("%Y-%m-%d")
        special_dates = campaign.get("special_dates", {})
        if today_str in special_dates:
            content_plan["special_event"] = special_dates[today_str]
        
        return {
            "status": "success",
            "content_plan": content_plan,
            "campaign_tone": campaign.get("tone", ""),
            "platforms": campaign.get("platforms", [])
        }
    
    def _get_content_suggestion(self, campaign_id: str, post_type: str, templates: Dict) -> str:
        """Get content suggestion based on post type"""
        import random
        
        # Map post types to template keys
        type_mapping = {
            "storyline": "storyline_posts",
            "visual_scroll": "scroll_captions",
            "puzzle_teaser": "puzzle_teasers",
            "product_promo": "product_promos",
            "education": "education_posts",
            "wisdom_drop": "wisdom_drops"
        }
        
        template_key = type_mapping.get(post_type)
        if template_key and template_key in templates:
            suggestions = templates[template_key]
            if suggestions:
                return random.choice(suggestions)
        
        return f"Create {post_type} content for today"
    
    def _get_optimal_posting_time(self, slot: int) -> str:
        """Get optimal posting time for a slot"""
        times = ["09:00", "14:00", "19:00"]  # Morning, afternoon, evening
        return times[slot] if slot < len(times) else "12:00"
    
    def track_campaign_metric(self, campaign_id: str, metric: str, value: Any) -> Dict[str, Any]:
        """Track a metric for a campaign"""
        campaign = self.get_campaign_by_id(campaign_id)
        if not campaign:
            return {"status": "error", "message": "Campaign not found"}
        
        # Initialize metrics if not exists
        if "tracked_metrics" not in campaign:
            campaign["tracked_metrics"] = {}
        
        # Update metric
        if metric not in campaign["tracked_metrics"]:
            campaign["tracked_metrics"][metric] = []
        
        campaign["tracked_metrics"][metric].append({
            "value": value,
            "timestamp": datetime.now().isoformat()
        })
        
        self._save_campaigns()
        
        return {
            "status": "success",
            "message": f"Tracked {metric} for {campaign['name']}"
        }
    
    def update_campaign_status(self, campaign_id: str, status: str) -> Dict[str, Any]:
        """Update campaign status"""
        if campaign_id not in self.campaigns:
            return {"status": "error", "message": "Campaign not found"}
        
        valid_statuses = ["planned", "active", "paused", "completed", "pending", "future"]
        if status not in valid_statuses:
            return {"status": "error", "message": f"Invalid status. Must be one of: {valid_statuses}"}
        
        self.campaigns[campaign_id]["status"] = status
        self._save_campaigns()
        
        return {
            "status": "success",
            "message": f"Updated {self.campaigns[campaign_id]['name']} to {status}"
        }
    
    def get_campaign_report(self, campaign_id: str) -> Dict[str, Any]:
        """Generate comprehensive campaign report"""
        campaign = self.get_campaign_by_id(campaign_id)
        if not campaign:
            return {"status": "error", "message": "Campaign not found"}
        
        report = {
            "campaign": campaign["name"],
            "status": campaign["status"],
            "duration": self._calculate_duration(campaign),
            "goals": campaign.get("goals", []),
            "budget": campaign.get("budget", "Not specified"),
            "platforms": campaign.get("platforms", []),
            "metrics": campaign.get("tracked_metrics", {}),
            "special_events": campaign.get("special_dates", {}),
            "content_strategy": campaign.get("daily_structure", {})
        }
        
        # Add performance summary if metrics exist
        if campaign.get("tracked_metrics"):
            report["performance_summary"] = self._generate_performance_summary(campaign["tracked_metrics"])
        
        return {
            "status": "success",
            "report": report
        }
    
    def _calculate_duration(self, campaign: Dict[str, Any]) -> str:
        """Calculate campaign duration"""
        if campaign["start_date"] == "TBD":
            return "Not started"
        
        start = datetime.strptime(campaign["start_date"], "%Y-%m-%d")
        
        if campaign["end_date"] in ["TBD", "TBD - Until v2 Launch"]:
            # Calculate from start to now
            duration = (datetime.now() - start).days
            return f"{duration} days (ongoing)"
        else:
            end = datetime.strptime(campaign["end_date"], "%Y-%m-%d")
            duration = (end - start).days
            return f"{duration} days"
    
    def _generate_performance_summary(self, metrics: Dict[str, List]) -> Dict[str, Any]:
        """Generate performance summary from tracked metrics"""
        summary = {}
        
        for metric_name, values in metrics.items():
            if values:
                # Get latest value and calculate trend
                latest = values[-1]["value"]
                if len(values) > 1:
                    previous = values[-2]["value"]
                    if isinstance(latest, (int, float)) and isinstance(previous, (int, float)):
                        trend = ((latest - previous) / previous * 100) if previous != 0 else 0
                        summary[metric_name] = {
                            "latest": latest,
                            "trend": f"{trend:+.1f}%",
                            "data_points": len(values)
                        }
                    else:
                        summary[metric_name] = {
                            "latest": latest,
                            "data_points": len(values)
                        }
                else:
                    summary[metric_name] = {
                        "latest": latest,
                        "data_points": 1
                    }
        
        return summary
    
    def add_content_template(self, campaign_id: str, post_type: str, template: str) -> Dict[str, Any]:
        """Add a new content template"""
        if campaign_id not in self.content_templates:
            self.content_templates[campaign_id] = {}
        
        # Map post types to template keys
        type_mapping = {
            "storyline": "storyline_posts",
            "visual_scroll": "scroll_captions",
            "puzzle_teaser": "puzzle_teasers",
            "product_promo": "product_promos",
            "education": "education_posts",
            "wisdom_drop": "wisdom_drops"
        }
        
        template_key = type_mapping.get(post_type)
        if not template_key:
            return {"status": "error", "message": f"Unknown post type: {post_type}"}
        
        if template_key not in self.content_templates[campaign_id]:
            self.content_templates[campaign_id][template_key] = []
        
        self.content_templates[campaign_id][template_key].append(template)
        self._save_content_templates()
        
        return {
            "status": "success",
            "message": f"Added {post_type} template to {campaign_id}"
        }

# Singleton instance
_campaign_tracker = None

def get_campaign_tracker():
    """Get the singleton campaign tracker instance"""
    global _campaign_tracker
    if _campaign_tracker is None:
        _campaign_tracker = CampaignTracker()
    return _campaign_tracker 