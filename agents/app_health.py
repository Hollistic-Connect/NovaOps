"""
NovaOps App Health Agent

This agent monitors application infrastructure:
- API endpoint health and response times
- Database connections (Firebase/Supabase)
- Service uptime and errors
- Traffic patterns and anomalies
"""

import os
import time
import json
import logging
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

# Configure logging
logger = logging.getLogger('novaops.agents.app_health')

class Agent:
    """App Health Agent for NovaOps"""
    
    def __init__(self):
        """Initialize the App Health agent"""
        self.name = "app_health"
        self.endpoints = []
        self.last_check = None
        self.status_cache = {}
        self.response_history = {}
        
        # Load endpoints from environment or settings
        self._load_endpoints()
        
        logger.info(f"App Health agent initialized with {len(self.endpoints)} endpoints")
    
    def _load_endpoints(self):
        """Load endpoints to monitor from environment or settings"""
        # Default endpoints (should be loaded from config)
        default_endpoints = [
            {
                "name": "mysticonnect_api",
                "url": os.environ.get("API_URL", "https://api.example.com/health"),
                "method": "GET",
                "headers": {},
                "expected_status": 200,
                "timeout": 5
            }
        ]
        
        # Try to load from environment or config
        # For now, use default endpoints
        self.endpoints = default_endpoints
    
    def process(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a command related to app health
        
        Args:
            command: Command string to process
            context: Additional context
            
        Returns:
            Response data
        """
        command = command.lower().strip()
        
        if "status" in command or "health" in command:
            return self.check_health()
            
        if "traffic" in command or "usage" in command:
            return self.check_traffic()
            
        if "errors" in command or "issues" in command:
            return self.check_errors()
            
        # Default action is to check health
        return self.check_health()
    
    def check_health(self) -> Dict[str, Any]:
        """Check the health of all endpoints
        
        Returns:
            Health status data for all endpoints
        """
        result = {
            "timestamp": str(datetime.now()),
            "endpoints": {},
            "overall_status": "unknown"
        }
        
        all_healthy = True
        any_checked = False
        
        # Check each endpoint
        for endpoint in self.endpoints:
            status = self._check_endpoint(endpoint)
            result["endpoints"][endpoint["name"]] = status
            
            # Track overall status
            if status["status"] != "healthy":
                all_healthy = False
            any_checked = True
        
        # Set overall status
        if any_checked:
            result["overall_status"] = "healthy" if all_healthy else "degraded"
        
        # Cache the result
        self.status_cache = result
        self.last_check = datetime.now()
        
        return result
    
    def _check_endpoint(self, endpoint: Dict[str, Any]) -> Dict[str, Any]:
        """Check a single endpoint's health
        
        Args:
            endpoint: Endpoint configuration
            
        Returns:
            Status data for endpoint
        """
        status = {
            "status": "unknown",
            "response_time_ms": None,
            "last_checked": str(datetime.now())
        }
        
        url = endpoint["url"]
        method = endpoint["method"]
        headers = endpoint["headers"]
        timeout = endpoint.get("timeout", 5)
        expected_status = endpoint.get("expected_status", 200)
        
        try:
            # Make the request with timing
            start_time = time.time()
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                timeout=timeout
            )
            end_time = time.time()
            
            # Calculate response time
            response_time_ms = int((end_time - start_time) * 1000)
            
            # Store in history
            if endpoint["name"] not in self.response_history:
                self.response_history[endpoint["name"]] = []
                
            self.response_history[endpoint["name"]].append({
                "timestamp": str(datetime.now()),
                "response_time_ms": response_time_ms,
                "status_code": response.status_code
            })
            
            # Keep only last 100 entries
            if len(self.response_history[endpoint["name"]]) > 100:
                self.response_history[endpoint["name"]] = self.response_history[endpoint["name"]][-100:]
                
            # Check if status code matches expected
            if response.status_code == expected_status:
                status["status"] = "healthy"
            else:
                status["status"] = "unhealthy"
                status["error"] = f"Unexpected status code: {response.status_code}"
            
            status["response_time_ms"] = response_time_ms
            status["status_code"] = response.status_code
            
        except requests.RequestException as e:
            status["status"] = "error"
            status["error"] = str(e)
            
            # Store error in history
            if endpoint["name"] not in self.response_history:
                self.response_history[endpoint["name"]] = []
                
            self.response_history[endpoint["name"]].append({
                "timestamp": str(datetime.now()),
                "error": str(e)
            })
        
        return status
    
    def check_traffic(self) -> Dict[str, Any]:
        """Check traffic patterns
        
        Returns:
            Traffic data for endpoints
        """
        # For now, just return response time history
        result = {
            "timestamp": str(datetime.now()),
            "endpoints": {}
        }
        
        for name, history in self.response_history.items():
            # Calculate average response time
            response_times = [entry.get("response_time_ms") for entry in history 
                             if "response_time_ms" in entry]
            
            if response_times:
                avg_response_time = sum(response_times) / len(response_times)
                result["endpoints"][name] = {
                    "average_response_time_ms": avg_response_time,
                    "requests_tracked": len(history),
                    "recent_history": history[-5:] if len(history) >= 5 else history
                }
            else:
                result["endpoints"][name] = {
                    "note": "No response time data available"
                }
        
        return result
    
    def check_errors(self) -> Dict[str, Any]:
        """Check for errors across endpoints
        
        Returns:
            Error data for endpoints
        """
        result = {
            "timestamp": str(datetime.now()),
            "endpoints": {},
            "total_errors": 0
        }
        
        for name, history in self.response_history.items():
            # Find entries with errors
            errors = [entry for entry in history if "error" in entry]
            error_count = len(errors)
            
            result["endpoints"][name] = {
                "error_count": error_count,
                "recent_errors": errors[-3:] if error_count > 0 else []
            }
            
            result["total_errors"] += error_count
        
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the agent
        
        Returns:
            Agent status data
        """
        return {
            "name": self.name,
            "type": "app_health",
            "endpoints_monitored": len(self.endpoints),
            "last_check": str(self.last_check) if self.last_check else None,
            "overall_status": self.status_cache.get("overall_status", "unknown")
        }
    
    def get_tools(self) -> Dict[str, callable]:
        """Get tools provided by this agent
        
        Returns:
            Dictionary of tool name to function
        """
        return {
            "check_health": self.check_health,
            "check_traffic": self.check_traffic,
            "check_errors": self.check_errors
        }


# Create global instance
_agent = Agent()

def check_health() -> Dict[str, Any]:
    """Check application health using the global agent"""
    return _agent.check_health()

def check_traffic() -> Dict[str, Any]:
    """Check application traffic using the global agent"""
    return _agent.check_traffic()

def check_errors() -> Dict[str, Any]:
    """Check application errors using the global agent"""
    return _agent.check_errors()

def get_agent() -> Agent:
    """Get the global agent instance"""
    return _agent 