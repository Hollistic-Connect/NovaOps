"""
AI Monitor Agent for NovaOps

This agent is responsible for monitoring AI services used by MystiConnect, including:
- OpenAI API status, latency, and errors
- ANONOVA (alternative AI providers) status
- Cost tracking and optimization
- Service disruption alerts
"""

import os
import time
import json
import logging
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('ai_monitor')

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI SDK not installed. Run: pip install openai")

# Constants
OPENAI_API_URL = "https://api.openai.com/v1"
ANONOVA_API_URL = "https://api.anonova.com/v1"  # Example alternative AI provider
HISTORY_FILE = Path(__file__).parent.parent / "memory" / "ai_service_history.json"
MAX_HISTORY_ENTRIES = 1000

# MystiConnect-specific thresholds based on our knowledge base
CRITICAL_LATENCY_MS = 2000  # Critical threshold for API response time
WARNING_LATENCY_MS = 1000   # Warning threshold for API response time
CRITICAL_ERROR_RATE = 0.05  # 5% error rate is critical
WARNING_ERROR_RATE = 0.02   # 2% error rate triggers warning
CONSECUTIVE_ERRORS_THRESHOLD = 5  # Number of consecutive errors before critical alert

# Initialize history storage
os.makedirs(Path(HISTORY_FILE).parent, exist_ok=True)
if not HISTORY_FILE.exists():
    with open(HISTORY_FILE, 'w') as f:
        json.dump({"openai": [], "anonova": []}, f)

def load_history():
    """Load historical performance data"""
    try:
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        logger.warning("History file not found or corrupted. Creating new history.")
        return {"openai": [], "anonova": []}

def save_history(history):
    """Save updated history data"""
    # Trim history to prevent file from growing too large
    for provider in history:
        if len(history[provider]) > MAX_HISTORY_ENTRIES:
            history[provider] = history[provider][-MAX_HISTORY_ENTRIES:]
    
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f)

def check_openai_status(api_key=None):
    """Check OpenAI API status and performance"""
    if not api_key:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return {
                "status": "unknown",
                "error": "API key not provided",
                "latency_ms": None,
                "timestamp": datetime.now().isoformat()
            }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    start_time = time.time()
    try:
        # Simple models endpoint check - fast and inexpensive
        response = requests.get(
            f"{OPENAI_API_URL}/models",
            headers=headers,
            timeout=10
        )
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        
        result = {
            "status": "operational" if response.status_code == 200 else "degraded",
            "status_code": response.status_code,
            "latency_ms": latency_ms,
            "models_available": len(response.json()["data"]) if response.status_code == 200 else 0,
            "timestamp": datetime.now().isoformat()
        }
        
        # Add MystiConnect-specific status assessment
        if latency_ms > CRITICAL_LATENCY_MS:
            result["service_impact"] = "critical"
            result["affected_services"] = ["customer_support", "content_moderation", "recommendations"]
            result["recommended_action"] = "Switch to ANONOVA backup and alert engineering team"
        elif latency_ms > WARNING_LATENCY_MS:
            result["service_impact"] = "warning"
            result["affected_services"] = ["recommendations"]
            result["recommended_action"] = "Monitor closely and prepare fallback options"
        else:
            result["service_impact"] = "normal"
            result["recommended_action"] = "Continue normal operations"
            
    except Exception as e:
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        result = {
            "status": "down",
            "error": str(e),
            "latency_ms": latency_ms,
            "timestamp": datetime.now().isoformat(),
            "service_impact": "critical",
            "affected_services": ["customer_support", "content_moderation", "recommendations"],
            "recommended_action": "Activate emergency fallback and notify on-call engineer"
        }
    
    # Update history
    history = load_history()
    history["openai"].append(result)
    save_history(history)
    
    return result

def check_anonova_status(api_key=None):
    """
    Check ANONOVA (alternative AI provider) status
    
    This is a placeholder implementation - in production, this would connect
    to your alternative AI provider's actual API
    """
    if not api_key:
        api_key = os.getenv("ANONOVA_API_KEY")
        if not api_key:
            return {
                "status": "unknown",
                "error": "API key not provided",
                "latency_ms": None,
                "timestamp": datetime.now().isoformat()
            }
    
    # Simulate API check with randomized response
    # In production, replace with actual API call
    import random
    
    start_time = time.time()
    
    # Simulate occasional errors for testing
    if random.random() < 0.05:  # 5% chance of error
        time.sleep(random.uniform(0.1, 0.5))  # Simulate network delay
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        result = {
            "status": "degraded",
            "error": "Simulated error for testing",
            "latency_ms": latency_ms,
            "timestamp": datetime.now().isoformat(),
            "service_impact": "warning",
            "affected_services": ["content_moderation"],
            "recommended_action": "Monitor and retry requests"
        }
    else:
        # Simulate normal operation
        time.sleep(random.uniform(0.05, 0.2))  # Simulate typical latency
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        result = {
            "status": "operational",
            "latency_ms": latency_ms,
            "models_available": 8,  # Example value
            "timestamp": datetime.now().isoformat(),
            "service_impact": "normal",
            "recommended_action": "Continue normal operations"
        }
    
    # Update history
    history = load_history()
    history["anonova"].append(result)
    save_history(history)
    
    return result

def analyze_recent_performance(provider="openai", timespan_hours=24):
    """Analyze recent performance metrics for the specified provider"""
    history = load_history()
    provider_history = history.get(provider, [])
    
    # Filter for recent entries
    cutoff_time = (datetime.now() - timedelta(hours=timespan_hours)).isoformat()
    recent_entries = [entry for entry in provider_history if entry.get("timestamp", "") >= cutoff_time]
    
    if not recent_entries:
        return {
            "provider": provider,
            "timespan_hours": timespan_hours,
            "data_points": 0,
            "status": "unknown",
            "message": "No recent data available"
        }
    
    # Calculate metrics
    total_entries = len(recent_entries)
    operational_entries = sum(1 for entry in recent_entries if entry.get("status") == "operational")
    latencies = [entry.get("latency_ms") for entry in recent_entries if entry.get("latency_ms") is not None]
    
    # Detect potential issues
    recent_consecutive_errors = 0
    max_consecutive_errors = 0
    for entry in recent_entries:
        if entry.get("status") != "operational":
            recent_consecutive_errors += 1
            max_consecutive_errors = max(max_consecutive_errors, recent_consecutive_errors)
        else:
            recent_consecutive_errors = 0
    
    result = {
        "provider": provider,
        "timespan_hours": timespan_hours,
        "data_points": total_entries,
        "availability": operational_entries / total_entries if total_entries > 0 else 0,
        "avg_latency_ms": sum(latencies) / len(latencies) if latencies else None,
        "min_latency_ms": min(latencies) if latencies else None,
        "max_latency_ms": max(latencies) if latencies else None,
        "error_rate": 1 - (operational_entries / total_entries) if total_entries > 0 else 0,
        "max_consecutive_errors": max_consecutive_errors,
        "timestamp": datetime.now().isoformat()
    }
    
    # Add MystiConnect-specific analysis
    if result["error_rate"] > CRITICAL_ERROR_RATE or max_consecutive_errors >= CONSECUTIVE_ERRORS_THRESHOLD:
        result["status"] = "critical"
        result["message"] = f"Critical service degradation detected. {provider} experiencing high error rate."
        result["affected_services"] = ["customer_support", "content_moderation", "recommendations"]
        result["recommended_action"] = "Activate fallback services and notify engineering team"
    elif result["error_rate"] > WARNING_ERROR_RATE:
        result["status"] = "warning"
        result["message"] = f"Service degradation warning. {provider} showing elevated error rate."
        result["affected_services"] = ["recommendations"]
        result["recommended_action"] = "Monitor closely and prepare fallback options"
    elif result.get("avg_latency_ms", 0) > CRITICAL_LATENCY_MS:
        result["status"] = "critical"
        result["message"] = f"Critical latency issues detected with {provider}."
        result["affected_services"] = ["customer_support", "content_moderation"]
        result["recommended_action"] = "Implement request throttling and optimize payloads"
    elif result.get("avg_latency_ms", 0) > WARNING_LATENCY_MS:
        result["status"] = "warning"
        result["message"] = f"Elevated latency detected with {provider}."
        result["recommended_action"] = "Monitor and optimize non-critical requests"
    else:
        result["status"] = "operational"
        result["message"] = f"{provider} services operating normally."
        result["recommended_action"] = "Continue normal operations"
    
    return result

def check_ai_status():
    """Comprehensive AI service status check - main entry point for Brain"""
    openai_status = check_openai_status()
    anonova_status = check_anonova_status()
    
    openai_analysis = analyze_recent_performance("openai", 24)
    anonova_analysis = analyze_recent_performance("anonova", 24)
    
    # Determine overall AI service status
    if openai_status["status"] == "operational" and anonova_status["status"] == "operational":
        overall_status = "operational"
        status_message = "All AI services operational"
        service_impact = "none"
    elif openai_status["status"] == "operational" or anonova_status["status"] == "operational":
        overall_status = "partially_degraded"
        status_message = "Some AI services degraded"
        service_impact = "minimal"
    else:
        overall_status = "critical"
        status_message = "Critical AI service disruption"
        service_impact = "severe"
    
    # Format response for MystiConnect Discord channel
    discord_message = f"**AI Services Status Update**\n"
    discord_message += f"Overall: {overall_status.upper()}\n"
    discord_message += f"OpenAI: {openai_status['status'].upper()} ({openai_status.get('latency_ms', 'N/A'):.0f}ms)\n"
    discord_message += f"ANONOVA: {anonova_status['status'].upper()} ({anonova_status.get('latency_ms', 'N/A'):.0f}ms)\n"
    
    if service_impact in ["minimal", "severe"]:
        discord_message += f"\n**Action Required**: {openai_analysis.get('recommended_action', '')}\n"
    
    return {
        "timestamp": datetime.now().isoformat(),
        "overall_status": overall_status,
        "status_message": status_message,
        "service_impact": service_impact,
        "providers": {
            "openai": openai_status,
            "anonova": anonova_status
        },
        "analysis": {
            "openai": openai_analysis,
            "anonova": anonova_analysis
        },
        "discord_message": discord_message
    }

def get_cost_analysis(days=30):
    """
    Analyze AI service costs and usage patterns
    
    This is a placeholder implementation - in production, this would calculate
    actual token usage and costs from API logs
    """
    return {
        "period": f"Last {days} days",
        "total_cost": "$1,245.67",
        "cost_breakdown": {
            "openai": "$987.45",
            "anonova": "$258.22"
        },
        "token_usage": {
            "total": "24.5M",
            "openai": {
                "total": "18.7M",
                "by_model": {
                    "gpt-4": "5.2M",
                    "gpt-3.5-turbo": "13.5M"
                }
            },
            "anonova": {
                "total": "5.8M"
            }
        },
        "cost_trend": "increasing",
        "recommendations": [
            "Consider caching common queries to reduce token usage",
            "Optimize prompt length for non-critical requests",
            "Evaluate migrating more traffic to ANONOVA for cost savings"
        ]
    }

def optimize_ai_usage():
    """
    Generate recommendations for optimizing AI service usage
    
    This is a placeholder implementation - in production, this would analyze
    actual usage patterns and generate targeted recommendations
    """
    analysis = analyze_recent_performance("openai", 24)
    cost_data = get_cost_analysis(30)
    
    recommendations = [
        "Cache common responses for customer support queries",
        "Implement tiered model selection based on query complexity",
        "Batch similar requests when possible to reduce API calls",
        "Set up alerting for unusual token usage spikes"
    ]
    
    if analysis.get("avg_latency_ms", 0) > WARNING_LATENCY_MS:
        recommendations.append("Implement request throttling during high latency periods")
    
    if float(cost_data["token_usage"]["total"].rstrip("M")) > 20:
        recommendations.append("Review token usage for optimization opportunities")
        recommendations.append("Consider implementing token budget by feature")
    
    return {
        "timestamp": datetime.now().isoformat(),
        "current_status": analysis["status"],
        "cost_trend": cost_data["cost_trend"],
        "recommendations": recommendations,
        "estimated_savings": "15-20% potential reduction in token usage"
    }

class Agent:
    """AI Monitor Agent for NovaOps"""
    
    def __init__(self):
        """Initialize the AI Monitor agent"""
        self.name = "ai_monitor"
        self.openai_client = None
        self.api_key = os.environ.get("OPENAI_API_KEY")
        self.last_check = None
        self.status_cache = {}
        self.latency_history = []
        
        # Initialize OpenAI client if available
        if OPENAI_AVAILABLE and self.api_key:
            self.openai_client = OpenAI(api_key=self.api_key)
            logger.info("AI Monitor initialized with OpenAI client")
        else:
            logger.warning("AI Monitor initialized without OpenAI client")
    
    def process(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a command related to AI services
        
        Args:
            command: Command string to process
            context: Additional context
            
        Returns:
            Response data
        """
        command = command.lower().strip()
        
        if "status" in command or "health" in command:
            return self.check_status()
            
        if "latency" in command or "speed" in command:
            return self.check_latency()
            
        if "credit" in command or "usage" in command or "quota" in command:
            return self.check_usage()
            
        # Default action is to check status
        return self.check_status()
    
    def check_status(self) -> Dict[str, Any]:
        """Check the status of AI services
        
        Returns:
            Status data for AI services
        """
        result = {
            "timestamp": str(datetime.now()),
            "services": {}
        }
        
        # Check OpenAI status
        openai_status = self._check_openai_status()
        result["services"]["openai"] = openai_status
        
        # Cache the result
        self.status_cache = result
        self.last_check = datetime.now()
        
        return result
    
    def _check_openai_status(self) -> Dict[str, Any]:
        """Check OpenAI API status
        
        Returns:
            Status data for OpenAI
        """
        status = {
            "status": "unknown",
            "latency_ms": None,
            "api_available": False
        }
        
        # Check if we have a client
        if not self.openai_client:
            status["status"] = "unavailable"
            status["error"] = "OpenAI client not configured"
            return status
        
        # Try to make a simple API call to check status
        try:
            start_time = time.time()
            # Simple models list request
            self.openai_client.models.list()
            end_time = time.time()
            
            # Calculate latency
            latency_ms = int((end_time - start_time) * 1000)
            
            status["status"] = "operational"
            status["latency_ms"] = latency_ms
            status["api_available"] = True
            
            # Store in latency history
            self.latency_history.append({
                "timestamp": str(datetime.now()),
                "latency_ms": latency_ms
            })
            
            # Keep only last 100 entries
            if len(self.latency_history) > 100:
                self.latency_history = self.latency_history[-100:]
                
        except Exception as e:
            status["status"] = "error"
            status["error"] = str(e)
            status["api_available"] = False
        
        return status
    
    def check_latency(self) -> Dict[str, Any]:
        """Check API latency for AI services
        
        Returns:
            Latency data for AI services
        """
        # First make sure we have recent data
        if not self.last_check or (datetime.now() - self.last_check) > timedelta(minutes=5):
            self.check_status()
        
        result = {
            "timestamp": str(datetime.now()),
            "current": {},
            "history": self.latency_history[-10:] if self.latency_history else []
        }
        
        # Add current latency from cache
        for service, data in self.status_cache.get("services", {}).items():
            result["current"][service] = {
                "latency_ms": data.get("latency_ms"),
                "status": data.get("status")
            }
        
        # Calculate average latency if we have history
        if self.latency_history:
            latencies = [entry["latency_ms"] for entry in self.latency_history if entry["latency_ms"]]
            if latencies:
                result["average_latency_ms"] = sum(latencies) / len(latencies)
        
        return result
    
    def check_usage(self) -> Dict[str, Any]:
        """Check API usage and credits
        
        Returns:
            Usage data for AI services
        """
        result = {
            "timestamp": str(datetime.now()),
            "services": {}
        }
        
        # OpenAI usage is not directly accessible via API in a simple way
        # This would require billing API access
        result["services"]["openai"] = {
            "status": "unknown",
            "note": "Usage data requires billing API access"
        }
        
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the agent
        
        Returns:
            Agent status data
        """
        return {
            "name": self.name,
            "type": "ai_monitor",
            "openai_available": OPENAI_AVAILABLE and self.openai_client is not None,
            "last_check": str(self.last_check) if self.last_check else None,
            "services_monitored": ["openai"]
        }
    
    def get_tools(self) -> Dict[str, callable]:
        """Get tools provided by this agent
        
        Returns:
            Dictionary of tool name to function
        """
        return {
            "check_status": self.check_status,
            "check_latency": self.check_latency,
            "check_usage": self.check_usage
        }


# Create global instance
_agent = Agent()

def check_status() -> Dict[str, Any]:
    """Check AI services status using the global agent"""
    return _agent.check_status()

def check_latency() -> Dict[str, Any]:
    """Check AI services latency using the global agent"""
    return _agent.check_latency()

def check_usage() -> Dict[str, Any]:
    """Check AI services usage using the global agent"""
    return _agent.check_usage()

def get_agent() -> Agent:
    """Get the global agent instance"""
    return _agent 