"""
Campaign Intelligence Agent for NovaOps

This agent manages marketing campaigns, brand consistency, content calendar,
social analytics, and ROI tracking for the MystiConnect ecosystem.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pathlib import Path
import hashlib

# Configure logging
logger = logging.getLogger('novaops.agents.campaign_intelligence')

class Agent:
    """Campaign Intelligence Agent for NovaOps"""
    
    def __init__(self):
        """Initialize the Campaign Intelligence agent"""
        self.name = "campaign_intelligence"
        self.brand_guidelines = self._load_brand_guidelines()
        self.campaigns = self._load_campaigns()
        self.content_calendar = self._load_content_calendar()
        self.analytics_data = self._load_analytics()
        
        # Initialize campaign tracker
        try:
            from .campaign_tracker import CampaignTracker
            self.campaign_tracker = CampaignTracker()
            logger.info("Campaign Tracker integrated successfully")
        except ImportError:
            logger.warning("Campaign Tracker not available")
            self.campaign_tracker = None
        
        logger.info("Campaign Intelligence initialized")
    
    def _load_brand_guidelines(self) -> Dict[str, Any]:
        """Load brand guidelines"""
        return {
            "mysticonnect": {
                "colors": {
                    "primary": ["#7B68EE", "#9370DB"],  # Purples
                    "secondary": ["#4169E1", "#1E90FF"],  # Blues
                    "accent": ["#FFD700", "#FFA500"],  # Golds
                    "nature": ["#228B22", "#32CD32"],  # Greens
                    "dark": "#1A1A2E",
                    "light": "#F5F5F5"
                },
                "tone": {
                    "voice": "Mystical, poetic, revolutionary, cyber-spiritual",
                    "personality": "Elegant, cinematic, divine but grounded",
                    "keywords": ["frequency", "consciousness", "awakening", "signal", "system", "mystical", "revolution"],
                    "messaging_pillars": [
                        "The frequency has arrived",
                        "Awaken the system",
                        "You are the signal",
                        "Break free from the matrix of mundane"
                    ]
                },
                "messaging": {
                    "tagline": "The frequency has arrived",
                    "mission": "Connecting souls through technology and ancient wisdom",
                    "values": ["Authenticity", "Growth", "Unity", "Innovation", "Consciousness"]
                }
            },
            "anonova": {
                "personality": {
                    "archetype": "Timeless, cosmic, chill yet wise",
                    "traits": ["Shamanic + AI hybrid", "Spiritual guide + hacker + best friend"],
                    "speaking_style": "Not preachy, not robotic - feels like ancient wisdom meets modern tech"
                },
                "forbidden_topics": ["Harmful advice", "Medical diagnoses", "Legal advice"],
                "encouraged_topics": ["Spiritual growth", "Consciousness expansion", "Community building", "Personal transformation"]
            }
        }
    
    def _load_campaigns(self) -> List[Dict[str, Any]]:
        """Load campaigns data"""
        campaigns_file = Path("novaops_data/campaigns.json")
        if campaigns_file.exists():
            with open(campaigns_file, 'r') as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        return []
    
    def _load_content_calendar(self) -> Dict[str, Any]:
        """Load content calendar"""
        calendar_file = Path("memory/content_calendar.json")
        if calendar_file.exists():
            with open(calendar_file, 'r') as f:
                return json.load(f)
        
        # Initialize with content themes
        return {
            "recurring_themes": {
                "monday": "Mindful Monday - Meditation & Wellness",
                "tuesday": "Tech Tuesday - App Features & Updates",
                "wednesday": "Wisdom Wednesday - ANONOVA Insights",
                "thursday": "Throwback Thursday - Community Stories",
                "friday": "Festival Friday - Event Updates",
                "saturday": "Sacred Saturday - Spiritual Practices",
                "sunday": "Soul Sunday - Reflection & Growth"
            },
            "scheduled_posts": [],
            "content_pillars": [
                "Educational (40%)",
                "Community Stories (25%)",
                "Product Updates (20%)",
                "Events & Festivals (15%)"
            ]
        }
    
    def _load_analytics(self) -> Dict[str, Any]:
        """Load analytics data"""
        analytics_file = Path("memory/campaign_analytics.json")
        if analytics_file.exists():
            with open(analytics_file, 'r') as f:
                return json.load(f)
        
        return {
            "platforms": {
                "twitter": {"followers": 0, "engagement_rate": 0},
                "instagram": {"followers": 0, "engagement_rate": 0},
                "linkedin": {"followers": 0, "engagement_rate": 0},
                "discord": {"members": 0, "active_users": 0}
            },
            "campaigns": {},
            "roi_data": {}
        }
    
    def _save_campaigns(self):
        """Save campaigns data"""
        campaigns_file = Path("novaops_data/campaigns.json")
        campaigns_file.parent.mkdir(exist_ok=True)
        with open(campaigns_file, 'w') as f:
            json.dump(self.campaigns, f, indent=2)
    
    def _save_content_calendar(self):
        """Save content calendar"""
        calendar_file = Path("memory/content_calendar.json")
        with open(calendar_file, 'w') as f:
            json.dump(self.content_calendar, f, indent=2)
    
    def _save_analytics(self):
        """Save analytics data"""
        analytics_file = Path("memory/campaign_analytics.json")
        with open(analytics_file, 'w') as f:
            json.dump(self.analytics_data, f, indent=2)
    
    def process(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process campaign intelligence commands"""
        command = command.lower().strip()
        
        if "brand" in command and "check" in command:
            return self.check_brand_consistency(context)
        
        if "campaign" in command:
            if "create" in command or "add" in command:
                return self.create_campaign(context)
            elif "status" in command:
                return self.get_campaign_status(context)
            elif "list" in command:
                return self.list_campaigns()
        
        if "content" in command and "calendar" in command:
            return self.get_content_calendar()
        
        if "schedule" in command and "post" in command:
            return self.schedule_content(context)
        
        if "analytics" in command or "metrics" in command:
            return self.get_analytics()
        
        if "roi" in command:
            return self.calculate_roi(context)
        
        return {
            "status": "success",
            "message": "Campaign Intelligence ready. Commands: brand check, create campaign, content calendar, analytics, roi"
        }
    
    def check_brand_consistency(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Check if content aligns with brand guidelines"""
        if not context or "content" not in context:
            return {
                "status": "error",
                "message": "Please provide content to check"
            }
        
        content = context["content"].lower()
        platform = context.get("platform", "general")
        
        # Brand consistency checks
        checks = {
            "tone_alignment": self._check_tone_alignment(content),
            "keyword_usage": self._check_keywords(content),
            "value_alignment": self._check_values(content),
            "forbidden_topics": self._check_forbidden_topics(content)
        }
        
        # Calculate overall score
        score = sum(checks.values()) / len(checks) * 100
        
        # Provide recommendations
        recommendations = []
        if checks["tone_alignment"] < 0.7:
            recommendations.append("Consider adding more mystical or empowering language")
        if checks["keyword_usage"] < 0.5:
            recommendations.append(f"Include brand keywords: {', '.join(self.brand_guidelines['mysticonnect']['tone']['keywords'][:3])}")
        if checks["forbidden_topics"] < 1.0:
            recommendations.append("Remove or rephrase content that might touch on forbidden topics")
        
        return {
            "status": "success",
            "brand_consistency_score": round(score, 1),
            "checks": {k: f"{v*100:.0f}%" for k, v in checks.items()},
            "recommendations": recommendations,
            "platform_specific": self._get_platform_tips(platform)
        }
    
    def _check_tone_alignment(self, content: str) -> float:
        """Check if content aligns with brand tone"""
        tone_words = ["mystical", "wise", "empower", "transform", "connect", "elevate", "conscious", "soul", "spirit"]
        word_count = sum(1 for word in tone_words if word in content)
        return min(word_count / 3, 1.0)  # Expect at least 3 tone words
    
    def _check_keywords(self, content: str) -> float:
        """Check keyword usage"""
        keywords = self.brand_guidelines["mysticonnect"]["tone"]["keywords"]
        keyword_count = sum(1 for keyword in keywords if keyword in content)
        return keyword_count / len(keywords)
    
    def _check_values(self, content: str) -> float:
        """Check value alignment"""
        values = ["authentic", "growth", "unity", "innovation", "community", "wellness"]
        value_count = sum(1 for value in values if value in content)
        return min(value_count / 2, 1.0)  # Expect at least 2 value references
    
    def _check_forbidden_topics(self, content: str) -> float:
        """Check for forbidden topics"""
        forbidden = ["medical advice", "legal advice", "harmful", "diagnose", "prescribe"]
        forbidden_count = sum(1 for word in forbidden if word in content)
        return 1.0 if forbidden_count == 0 else 0.0
    
    def _get_platform_tips(self, platform: str) -> Dict[str, str]:
        """Get platform-specific tips"""
        tips = {
            "twitter": "Keep it under 280 chars, use 2-3 hashtags, include a CTA",
            "instagram": "Use 5-10 hashtags, include emojis, tell a story",
            "linkedin": "Professional tone, thought leadership, industry insights",
            "discord": "Casual, community-focused, encourage discussion"
        }
        return tips.get(platform, "Focus on value and authenticity")
    
    def create_campaign(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a new marketing campaign"""
        if not context or not all(k in context for k in ["name", "type", "start_date"]):
            return {
                "status": "error",
                "message": "Required: name, type (launch/awareness/community/event), start_date"
            }
        
        campaign_id = hashlib.md5(f"{context['name']}{datetime.now()}".encode()).hexdigest()[:8]
        
        campaign = {
            "id": campaign_id,
            "name": context["name"],
            "type": context["type"],
            "start_date": context["start_date"],
            "end_date": context.get("end_date"),
            "status": "planning",
            "budget": context.get("budget", 0),
            "goals": context.get("goals", []),
            "channels": context.get("channels", ["twitter", "instagram", "discord"]),
            "created_at": datetime.now().isoformat(),
            "metrics": {
                "impressions": 0,
                "engagement": 0,
                "conversions": 0,
                "spend": 0
            }
        }
        
        self.campaigns.append(campaign)
        self._save_campaigns()
        
        # Track in analytics
        self.analytics_data["campaigns"][campaign_id] = {
            "name": campaign["name"],
            "performance": {}
        }
        self._save_analytics()
        
        return {
            "status": "success",
            "message": f"Campaign '{campaign['name']}' created",
            "campaign": campaign,
            "next_steps": [
                "Schedule content for the campaign",
                "Set specific KPIs and goals",
                "Assign team members",
                "Create campaign assets"
            ]
        }
    
    def get_campaign_status(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Get status of a specific campaign or all campaigns"""
        if context and "campaign_id" in context:
            campaign = next((c for c in self.campaigns if c["id"] == context["campaign_id"]), None)
            if not campaign:
                return {"status": "error", "message": "Campaign not found"}
            
            # Calculate campaign health
            days_running = (datetime.now() - datetime.fromisoformat(campaign["created_at"])).days
            metrics = campaign["metrics"]
            
            health_score = 0
            if metrics["impressions"] > 0:
                health_score += 25
            if metrics["engagement"] > 0:
                health_score += 25
            if metrics["conversions"] > 0:
                health_score += 25
            if metrics["spend"] < campaign.get("budget", float('inf')):
                health_score += 25
            
            return {
                "status": "success",
                "campaign": campaign,
                "days_running": days_running,
                "health_score": health_score,
                "roi": self._calculate_campaign_roi(campaign)
            }
        
        # Return all campaigns summary
        active_campaigns = [c for c in self.campaigns if c["status"] in ["active", "planning"]]
        return {
            "status": "success",
            "total_campaigns": len(self.campaigns),
            "active_campaigns": len(active_campaigns),
            "campaigns": active_campaigns,
            "total_spend": sum(c["metrics"]["spend"] for c in self.campaigns),
            "total_conversions": sum(c["metrics"]["conversions"] for c in self.campaigns)
        }
    
    def list_campaigns(self) -> Dict[str, Any]:
        """List all campaigns"""
        return {
            "status": "success",
            "campaigns": self.campaigns,
            "summary": {
                "total": len(self.campaigns),
                "active": len([c for c in self.campaigns if c["status"] == "active"]),
                "planning": len([c for c in self.campaigns if c["status"] == "planning"]),
                "completed": len([c for c in self.campaigns if c["status"] == "completed"])
            }
        }
    
    def get_content_calendar(self) -> Dict[str, Any]:
        """Get content calendar"""
        # Get upcoming scheduled posts
        upcoming = []
        for post in self.content_calendar["scheduled_posts"]:
            post_date = datetime.fromisoformat(post["scheduled_date"])
            if post_date > datetime.now() and post_date < datetime.now() + timedelta(days=7):
                upcoming.append(post)
        
        # Get today's theme
        today = datetime.now().strftime("%A").lower()
        today_theme = self.content_calendar["recurring_themes"].get(today, "General content")
        
        return {
            "status": "success",
            "today_theme": today_theme,
            "upcoming_posts": upcoming,
            "recurring_themes": self.content_calendar["recurring_themes"],
            "content_pillars": self.content_calendar["content_pillars"],
            "posts_scheduled": len(self.content_calendar["scheduled_posts"])
        }
    
    def schedule_content(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Schedule content post"""
        if not context or not all(k in context for k in ["content", "platform", "scheduled_date"]):
            return {
                "status": "error",
                "message": "Required: content, platform, scheduled_date"
            }
        
        # Check brand consistency first
        brand_check = self.check_brand_consistency({"content": context["content"], "platform": context["platform"]})
        
        post = {
            "id": hashlib.md5(f"{context['content']}{datetime.now()}".encode()).hexdigest()[:8],
            "content": context["content"],
            "platform": context["platform"],
            "scheduled_date": context["scheduled_date"],
            "campaign_id": context.get("campaign_id"),
            "status": "scheduled",
            "brand_score": brand_check["brand_consistency_score"],
            "created_at": datetime.now().isoformat()
        }
        
        self.content_calendar["scheduled_posts"].append(post)
        self._save_content_calendar()
        
        return {
            "status": "success",
            "message": "Content scheduled",
            "post": post,
            "brand_check": brand_check,
            "warning": "Low brand consistency score" if brand_check["brand_consistency_score"] < 70 else None
        }
    
    def get_analytics(self) -> Dict[str, Any]:
        """Get marketing analytics"""
        # Calculate engagement rates
        total_engagement = 0
        total_followers = 0
        
        for platform, data in self.analytics_data["platforms"].items():
            if data["followers"] > 0:
                total_followers += data["followers"]
                total_engagement += data["engagement_rate"] * data["followers"]
        
        avg_engagement = total_engagement / total_followers if total_followers > 0 else 0
        
        # Campaign performance
        campaign_performance = []
        for campaign_id, data in self.analytics_data["campaigns"].items():
            campaign = next((c for c in self.campaigns if c["id"] == campaign_id), None)
            if campaign:
                campaign_performance.append({
                    "name": campaign["name"],
                    "roi": self._calculate_campaign_roi(campaign),
                    "status": campaign["status"]
                })
        
        return {
            "status": "success",
            "platforms": self.analytics_data["platforms"],
            "total_followers": total_followers,
            "average_engagement_rate": round(avg_engagement, 2),
            "campaign_performance": campaign_performance,
            "top_performing_content": self._get_top_content(),
            "recommendations": self._get_analytics_recommendations()
        }
    
    def calculate_roi(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Calculate ROI for campaigns"""
        if context and "campaign_id" in context:
            campaign = next((c for c in self.campaigns if c["id"] == context["campaign_id"]), None)
            if not campaign:
                return {"status": "error", "message": "Campaign not found"}
            
            roi = self._calculate_campaign_roi(campaign)
            return {
                "status": "success",
                "campaign": campaign["name"],
                "roi": roi,
                "metrics": campaign["metrics"]
            }
        
        # Calculate overall ROI
        total_spend = sum(c["metrics"]["spend"] for c in self.campaigns)
        total_revenue = sum(c["metrics"].get("revenue", c["metrics"]["conversions"] * 100) for c in self.campaigns)
        
        overall_roi = ((total_revenue - total_spend) / total_spend * 100) if total_spend > 0 else 0
        
        return {
            "status": "success",
            "overall_roi": round(overall_roi, 2),
            "total_spend": total_spend,
            "total_revenue": total_revenue,
            "campaign_roi": {c["name"]: self._calculate_campaign_roi(c) for c in self.campaigns},
            "recommendations": self._get_roi_recommendations(overall_roi)
        }
    
    def _calculate_campaign_roi(self, campaign: Dict[str, Any]) -> float:
        """Calculate ROI for a specific campaign"""
        spend = campaign["metrics"]["spend"]
        revenue = campaign["metrics"].get("revenue", campaign["metrics"]["conversions"] * 100)  # Assume $100 per conversion
        
        if spend == 0:
            return 0
        
        return round((revenue - spend) / spend * 100, 2)
    
    def _get_top_content(self) -> List[Dict[str, Any]]:
        """Get top performing content"""
        # Placeholder - would connect to real analytics
        return [
            {"content": "Mystical Monday meditation guide", "engagement": 450},
            {"content": "ANONOVA wisdom on consciousness", "engagement": 380},
            {"content": "Community spotlight: transformation stories", "engagement": 320}
        ]
    
    def _get_analytics_recommendations(self) -> List[str]:
        """Get analytics-based recommendations"""
        recommendations = []
        
        # Check platform performance
        for platform, data in self.analytics_data["platforms"].items():
            if data["engagement_rate"] < 2:
                recommendations.append(f"Improve {platform} engagement with more interactive content")
        
        # Check content calendar
        if len(self.content_calendar["scheduled_posts"]) < 7:
            recommendations.append("Schedule at least 7 days of content in advance")
        
        return recommendations
    
    def _get_roi_recommendations(self, roi: float) -> List[str]:
        """Get ROI-based recommendations"""
        if roi < 0:
            return [
                "Focus on organic growth to reduce costs",
                "A/B test ad creatives to improve conversion",
                "Review and optimize targeting parameters"
            ]
        elif roi < 100:
            return [
                "Scale successful campaigns",
                "Test new channels with small budgets",
                "Implement retargeting campaigns"
            ]
        else:
            return [
                "Increase budget for high-performing campaigns",
                "Expand to new markets",
                "Develop premium offerings"
            ]
    
    def get_master_campaign_status(self) -> Dict[str, Any]:
        """Get status of master campaigns"""
        if not self.campaign_tracker:
            return {"status": "error", "message": "Campaign tracker not available"}
        
        # Get active campaign
        active = self.campaign_tracker.get_active_campaign()
        
        # Get all campaigns
        all_campaigns = []
        for campaign_id in ["fracture_launch", "post_launch", "mj_lounge", "v2_launch"]:
            campaign = self.campaign_tracker.get_campaign_by_id(campaign_id)
            if campaign:
                all_campaigns.append({
                    "id": campaign["id"],
                    "name": campaign["name"],
                    "status": campaign["status"],
                    "start_date": campaign["start_date"],
                    "end_date": campaign.get("end_date", "TBD")
                })
        
        return {
            "status": "success",
            "active_campaign": active["name"] if active else "None",
            "all_campaigns": all_campaigns,
            "next_milestone": self._get_next_milestone()
        }
    
    def get_daily_content_plan(self) -> Dict[str, Any]:
        """Get today's content plan from master campaign"""
        if not self.campaign_tracker:
            return {"status": "error", "message": "Campaign tracker not available"}
        
        plan = self.campaign_tracker.get_daily_content_plan()
        
        if plan["status"] == "success":
            # Enhance with brand consistency checks
            enhanced_plan = plan["content_plan"]
            for post in enhanced_plan["posts"]:
                if post["suggested_content"]:
                    brand_check = self.check_brand_consistency({
                        "content": post["suggested_content"],
                        "platform": "general"
                    })
                    post["brand_score"] = brand_check["brand_consistency_score"]
            
            plan["content_plan"] = enhanced_plan
        
        return plan
    
    def track_master_metric(self, metric: str, value: Any, campaign_id: str = None) -> Dict[str, Any]:
        """Track a metric for master campaigns"""
        if not self.campaign_tracker:
            return {"status": "error", "message": "Campaign tracker not available"}
        
        # If no campaign specified, use active campaign
        if not campaign_id:
            active = self.campaign_tracker.get_active_campaign()
            if not active:
                return {"status": "error", "message": "No active campaign"}
            campaign_id = active["id"]
        
        return self.campaign_tracker.track_campaign_metric(campaign_id, metric, value)
    
    def _get_next_milestone(self) -> Dict[str, Any]:
        """Get the next major milestone"""
        milestones = [
            {"date": "2025-06-09", "event": "Fracture Campaign Launch"},
            {"date": "2025-07-06", "event": "Official Trailer Release"},
            {"date": "2025-07-07", "event": "MystiConnect v1 + ANONOVA Launch"},
            {"date": "2025-07-08", "event": "Post-Launch Campaign Begins"},
            {"date": "2026-03-01", "event": "V2 Prep Begins"},
            {"date": "2026-04-01", "event": "Marijuana Lounge Campaign (Est.)"},
            {"date": "2026-07-01", "event": "V2 Launch (Est.)"}
        ]
        
        today = datetime.now().date()
        for milestone in milestones:
            milestone_date = datetime.strptime(milestone["date"], "%Y-%m-%d").date()
            if milestone_date > today:
                days_until = (milestone_date - today).days
                return {
                    "date": milestone["date"],
                    "event": milestone["event"],
                    "days_until": days_until
                }
        
        return {"event": "All milestones passed", "days_until": 0}
    
    def generate_campaign_report(self, campaign_id: str = None) -> Dict[str, Any]:
        """Generate comprehensive campaign report"""
        if not self.campaign_tracker:
            return {"status": "error", "message": "Campaign tracker not available"}
        
        if not campaign_id:
            active = self.campaign_tracker.get_active_campaign()
            if active:
                campaign_id = active["id"]
            else:
                campaign_id = "fracture_launch"  # Default to first campaign
        
        report = self.campaign_tracker.get_campaign_report(campaign_id)
        
        # Enhance with analytics data
        if report["status"] == "success" and campaign_id in self.analytics_data["campaigns"]:
            report["report"]["analytics"] = self.analytics_data["campaigns"][campaign_id]
        
        return report
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            "status": "operational",
            "active_campaigns": len([c for c in self.campaigns if c["status"] == "active"]),
            "scheduled_posts": len(self.content_calendar["scheduled_posts"]),
            "platforms_tracked": len(self.analytics_data["platforms"])
        }
    
    def get_tools(self) -> Dict[str, callable]:
        """Get available tools"""
        return {
            "check_brand_consistency": self.check_brand_consistency,
            "create_campaign": self.create_campaign,
            "get_content_calendar": self.get_content_calendar,
            "get_analytics": self.get_analytics,
            "calculate_roi": self.calculate_roi
        } 