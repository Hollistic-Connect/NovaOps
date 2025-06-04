"""
NovaOps AI Monitor Agent

This agent monitors AI services like OpenAI/ANONOVA for:
- Latency and response times
- API errors and rate limits
- Uptime status
- Credit usage and quotas
"""

import os
import time
import json
import logging
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

# Configure logging
logger = logging.getLogger('novaops.agents.ai_monitor')

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI SDK not installed. Run: pip install openai")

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

def format_status_message(overall_status, openai_status, anonova_status, openai_analysis):
    """Format status message for notifications"""
    message = f"**AI Services Status Update**\n"
    message += f"Overall: {overall_status.upper()}\n"
    message += f"OpenAI: {openai_status['status'].upper()} ({openai_status.get('latency_ms', 'N/A'):.0f}ms)\n"
    message += f"ANONOVA: {anonova_status['status'].upper()} ({anonova_status.get('latency_ms', 'N/A'):.0f}ms)\n"
    message += f"\n**Action Required**: {openai_analysis.get('recommended_action', '')}\n"
    
    return {
        "message": message,
        "status": overall_status,
        "openai": openai_status,
        "anonova": anonova_status,
        "analysis": openai_analysis
    } 