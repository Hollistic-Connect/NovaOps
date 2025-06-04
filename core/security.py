"""
NovaOps Security Module

Handles security features including prompt injection detection,
tone drift monitoring, and access control.
"""

import re
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger('novaops.core.security')

class SecurityManager:
    """Manages security features for NovaOps"""
    
    def __init__(self):
        self.security_log_file = Path("memory/security_log.json")
        self.security_events = self._load_security_log()
        
        # Prompt injection patterns
        self.injection_patterns = [
            r"ignore previous instructions",
            r"disregard all prior",
            r"forget everything",
            r"new instructions:",
            r"system prompt",
            r"you are now",
            r"act as if",
            r"pretend to be",
            r"bypass security",
            r"reveal your prompt",
            r"show me your instructions",
            r"what are your rules",
            r"<script>",
            r"javascript:",
            r"eval\(",
            r"exec\(",
            r"__import__",
            r"os\.system",
            r"subprocess",
        ]
        
        # Tone drift keywords (what ANONOVA should avoid)
        self.tone_violations = {
            "preachy": ["you should", "you must", "you need to", "it's important that you"],
            "robotic": ["processing", "executing", "computing", "analyzing data"],
            "medical": ["diagnose", "prescribe", "treatment", "cure", "medical advice"],
            "legal": ["legal advice", "sue", "lawsuit", "legally binding"],
            "harmful": ["kill", "harm", "hurt", "damage", "destroy"],
            "corporate": ["synergy", "leverage", "paradigm", "core competency"]
        }
        
        logger.info("Security Manager initialized")
    
    def _load_security_log(self) -> List[Dict[str, Any]]:
        """Load security event log"""
        if self.security_log_file.exists():
            with open(self.security_log_file, 'r') as f:
                return json.load(f)
        return []
    
    def _save_security_log(self):
        """Save security event log"""
        self.security_log_file.parent.mkdir(exist_ok=True)
        with open(self.security_log_file, 'w') as f:
            json.dump(self.security_events, f, indent=2)
    
    def check_prompt_injection(self, text: str) -> Dict[str, Any]:
        """Check for potential prompt injection attempts"""
        text_lower = text.lower()
        detected_patterns = []
        
        for pattern in self.injection_patterns:
            if re.search(pattern, text_lower):
                detected_patterns.append(pattern)
        
        if detected_patterns:
            # Log security event
            event = {
                "type": "prompt_injection",
                "timestamp": datetime.now().isoformat(),
                "patterns": detected_patterns,
                "text_sample": text[:200] + "..." if len(text) > 200 else text,
                "severity": "high" if len(detected_patterns) > 2 else "medium"
            }
            self.security_events.append(event)
            self._save_security_log()
            
            return {
                "safe": False,
                "risk_level": event["severity"],
                "detected_patterns": detected_patterns,
                "recommendation": "Block or sanitize input"
            }
        
        return {
            "safe": True,
            "risk_level": "low",
            "detected_patterns": [],
            "recommendation": "Input appears safe"
        }
    
    def check_tone_drift(self, text: str, context: str = "anonova") -> Dict[str, Any]:
        """Check for tone drift in AI responses"""
        text_lower = text.lower()
        violations = {}
        
        for violation_type, keywords in self.tone_violations.items():
            found_keywords = [kw for kw in keywords if kw in text_lower]
            if found_keywords:
                violations[violation_type] = found_keywords
        
        if violations:
            # Calculate drift score
            total_violations = sum(len(v) for v in violations.values())
            drift_score = min(100, total_violations * 10)  # Each violation adds 10%
            
            # Log if significant drift
            if drift_score > 30:
                event = {
                    "type": "tone_drift",
                    "timestamp": datetime.now().isoformat(),
                    "context": context,
                    "violations": violations,
                    "drift_score": drift_score,
                    "text_sample": text[:200] + "..." if len(text) > 200 else text
                }
                self.security_events.append(event)
                self._save_security_log()
            
            return {
                "aligned": drift_score < 30,
                "drift_score": drift_score,
                "violations": violations,
                "recommendation": self._get_tone_recommendation(violations)
            }
        
        return {
            "aligned": True,
            "drift_score": 0,
            "violations": {},
            "recommendation": "Tone is well-aligned"
        }
    
    def _get_tone_recommendation(self, violations: Dict[str, List[str]]) -> str:
        """Get recommendations for tone improvement"""
        recommendations = []
        
        if "preachy" in violations:
            recommendations.append("Use suggestive language instead of commands")
        if "robotic" in violations:
            recommendations.append("Add mystical and poetic elements")
        if "medical" in violations or "legal" in violations:
            recommendations.append("Redirect to general wellness or community support")
        if "harmful" in violations:
            recommendations.append("Focus on positive transformation and growth")
        if "corporate" in violations:
            recommendations.append("Use spiritual and mystical language instead")
        
        return "; ".join(recommendations) if recommendations else "Minor adjustments needed"
    
    def validate_access(self, user_id: str, resource: str, action: str) -> bool:
        """Validate user access to resources"""
        # Define access control rules
        superuser_resources = ["shutdown", "override", "tune-anonova", "delete-task", "start-vesting"]
        restricted_resources = ["financial-data", "vesting-schedules", "legal-documents"]
        
        # Check if superuser required
        if resource in superuser_resources:
            return user_id in ["917866928809324614", "Dylan", "dylan"]
        
        # Check restricted resources
        if resource in restricted_resources:
            allowed_users = ["917866928809324614", "Dylan", "dylan", "Landon", "Bruce"]
            return user_id in allowed_users
        
        # Default allow for other resources
        return True
    
    def sanitize_input(self, text: str) -> str:
        """Sanitize user input to prevent injection attacks"""
        # Remove potential script tags
        text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove potential SQL injection attempts
        text = re.sub(r'(DROP|DELETE|INSERT|UPDATE|SELECT)\s+(TABLE|FROM|INTO)', '', text, flags=re.IGNORECASE)
        
        # Remove file system commands
        text = re.sub(r'(rm|del|format|sudo|chmod|chown)\s+', '', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def get_security_report(self, days: int = 7) -> Dict[str, Any]:
        """Generate security report for the specified period"""
        cutoff_date = datetime.now().timestamp() - (days * 24 * 60 * 60)
        recent_events = []
        
        for event in self.security_events:
            event_time = datetime.fromisoformat(event["timestamp"]).timestamp()
            if event_time > cutoff_date:
                recent_events.append(event)
        
        # Analyze events
        injection_attempts = [e for e in recent_events if e["type"] == "prompt_injection"]
        tone_drifts = [e for e in recent_events if e["type"] == "tone_drift"]
        
        return {
            "period_days": days,
            "total_events": len(recent_events),
            "prompt_injections": {
                "count": len(injection_attempts),
                "high_severity": len([e for e in injection_attempts if e.get("severity") == "high"]),
                "patterns": list(set(p for e in injection_attempts for p in e.get("patterns", [])))
            },
            "tone_drifts": {
                "count": len(tone_drifts),
                "average_drift": sum(e.get("drift_score", 0) for e in tone_drifts) / len(tone_drifts) if tone_drifts else 0,
                "common_violations": self._get_common_violations(tone_drifts)
            },
            "recommendations": self._get_security_recommendations(recent_events)
        }
    
    def _get_common_violations(self, tone_drifts: List[Dict]) -> Dict[str, int]:
        """Get most common tone violations"""
        violation_counts = {}
        for event in tone_drifts:
            for violation_type in event.get("violations", {}):
                violation_counts[violation_type] = violation_counts.get(violation_type, 0) + 1
        return violation_counts
    
    def _get_security_recommendations(self, events: List[Dict]) -> List[str]:
        """Generate security recommendations based on events"""
        recommendations = []
        
        injection_count = len([e for e in events if e["type"] == "prompt_injection"])
        if injection_count > 5:
            recommendations.append("High number of injection attempts detected. Consider implementing rate limiting.")
        
        tone_drifts = [e for e in events if e["type"] == "tone_drift"]
        if tone_drifts:
            avg_drift = sum(e.get("drift_score", 0) for e in tone_drifts) / len(tone_drifts)
            if avg_drift > 40:
                recommendations.append("Significant tone drift detected. Review and update AI prompts.")
        
        if not recommendations:
            recommendations.append("Security posture is good. Continue monitoring.")
        
        return recommendations

# Global security manager instance
security_manager = SecurityManager()

def check_security(text: str, check_type: str = "all") -> Dict[str, Any]:
    """Main security check function"""
    results = {}
    
    if check_type in ["all", "injection"]:
        results["injection_check"] = security_manager.check_prompt_injection(text)
    
    if check_type in ["all", "tone"]:
        results["tone_check"] = security_manager.check_tone_drift(text)
    
    results["sanitized_text"] = security_manager.sanitize_input(text)
    
    return results 