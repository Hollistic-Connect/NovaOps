"""
NovaOps IP Defense Core
Handles DMCA generation, trademark monitoring, and IP protection
"""

import os
import json
import logging
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Set
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import asyncio
import requests
from bs4 import BeautifulSoup
import aiohttp

# Add project root to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.llm import LLMProcessor
from utils.logger import setup_logging

# Configure logging
logger = setup_logging(name='novaops.ip_defense')

# IP violation types
class ViolationType(Enum):
    """Types of IP violations"""
    TRADEMARK = "trademark"
    COPYRIGHT = "copyright"
    PATENT = "patent"
    TRADE_SECRET = "trade_secret"
    BRAND_IMPERSONATION = "brand_impersonation"
    COUNTERFEIT = "counterfeit"

@dataclass
class IPViolation:
    """Represents an IP violation incident"""
    id: str
    violation_type: ViolationType
    discovery_date: datetime
    source_url: str
    platform: str
    severity: int  # 1-5 scale
    description: str
    evidence_urls: List[str]
    status: str  # "new", "investigating", "confirmed", "addressed", "resolved"
    assigned_to: Optional[str] = None
    resolution_date: Optional[datetime] = None
    resolution_notes: Optional[str] = None

@dataclass
class TrademarkEntry:
    """Represents a trademark in the company's portfolio"""
    name: str
    registration_number: Optional[str]
    filing_date: datetime
    registration_date: Optional[datetime] = None
    status: str = "active"  # "applied", "active", "pending", "expired"
    jurisdictions: List[str] = None
    classes: List[str] = None  # Nice Classification
    description: Optional[str] = None
    renewal_date: Optional[datetime] = None
    owner: str = "MystiConnect LLC"

class IPDefenseCore:
    """Core module for IP defense and monitoring"""
    
    def __init__(self):
        """Initialize the IP Defense Core"""
        self.database_dir = Path("data/legal/ip_defense")
        self.database_dir.mkdir(exist_ok=True, parents=True)
        
        # Database files
        self.violations_file = self.database_dir / "violations.json"
        self.trademarks_file = self.database_dir / "trademarks.json"
        self.dmca_templates_file = self.database_dir / "dmca_templates.json"
        self.monitoring_config_file = self.database_dir / "monitoring_config.json"
        
        # Load databases
        self.violations = self._load_violations()
        self.trademarks = self._load_trademarks()
        self.dmca_templates = self._load_dmca_templates()
        self.monitoring_config = self._load_monitoring_config()
        
        # Initialize LLM for document generation
        self.llm = LLMProcessor()
        
    def _load_violations(self) -> List[IPViolation]:
        """Load IP violations from database"""
        if not self.violations_file.exists():
            return []
        
        try:
            with open(self.violations_file, 'r') as f:
                data = json.load(f)
                return [
                    IPViolation(
                        id=item["id"],
                        violation_type=ViolationType(item["violation_type"]),
                        discovery_date=datetime.fromisoformat(item["discovery_date"]),
                        source_url=item["source_url"],
                        platform=item["platform"],
                        severity=item["severity"],
                        description=item["description"],
                        evidence_urls=item["evidence_urls"],
                        status=item["status"],
                        assigned_to=item.get("assigned_to"),
                        resolution_date=datetime.fromisoformat(item["resolution_date"]) if item.get("resolution_date") else None,
                        resolution_notes=item.get("resolution_notes")
                    )
                    for item in data
                ]
        except Exception as e:
            logger.error(f"Failed to load IP violations: {str(e)}")
            return []
    
    def _load_trademarks(self) -> List[TrademarkEntry]:
        """Load trademark database"""
        if not self.trademarks_file.exists():
            return []
        
        try:
            with open(self.trademarks_file, 'r') as f:
                data = json.load(f)
                return [
                    TrademarkEntry(
                        name=item["name"],
                        registration_number=item.get("registration_number"),
                        filing_date=datetime.fromisoformat(item["filing_date"]),
                        registration_date=datetime.fromisoformat(item["registration_date"]) if item.get("registration_date") else None,
                        status=item["status"],
                        jurisdictions=item.get("jurisdictions", []),
                        classes=item.get("classes", []),
                        description=item.get("description"),
                        renewal_date=datetime.fromisoformat(item["renewal_date"]) if item.get("renewal_date") else None,
                        owner=item.get("owner", "MystiConnect LLC")
                    )
                    for item in data
                ]
        except Exception as e:
            logger.error(f"Failed to load trademark database: {str(e)}")
            return []
    
    def _load_dmca_templates(self) -> Dict[str, str]:
        """Load DMCA notification templates"""
        if not self.dmca_templates_file.exists():
            return {
                "standard": self._get_default_dmca_template(),
                "youtube": self._get_youtube_dmca_template(),
                "shopify": self._get_shopify_dmca_template()
            }
        
        try:
            with open(self.dmca_templates_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load DMCA templates: {str(e)}")
            return {"standard": self._get_default_dmca_template()}
    
    def _load_monitoring_config(self) -> Dict[str, Any]:
        """Load monitoring configuration"""
        if not self.monitoring_config_file.exists():
            return {
                "keywords": [
                    "MystiConnect",
                    "MystiLounge",
                    "MystiFestival",
                    "MystiVerse"
                ],
                "platforms": [
                    {"name": "Google", "enabled": True},
                    {"name": "Amazon", "enabled": True},
                    {"name": "Shopify", "enabled": True},
                    {"name": "Etsy", "enabled": True},
                    {"name": "TikTok", "enabled": True},
                    {"name": "Instagram", "enabled": True}
                ],
                "scan_frequency": {
                    "days": 7
                }
            }
        
        try:
            with open(self.monitoring_config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load monitoring config: {str(e)}")
            return {"keywords": ["MystiConnect"], "platforms": [], "scan_frequency": {"days": 7}}
    
    def _save_violations(self):
        """Save IP violations to database"""
        try:
            data = [
                {
                    "id": v.id,
                    "violation_type": v.violation_type.value,
                    "discovery_date": v.discovery_date.isoformat(),
                    "source_url": v.source_url,
                    "platform": v.platform,
                    "severity": v.severity,
                    "description": v.description,
                    "evidence_urls": v.evidence_urls,
                    "status": v.status,
                    "assigned_to": v.assigned_to,
                    "resolution_date": v.resolution_date.isoformat() if v.resolution_date else None,
                    "resolution_notes": v.resolution_notes
                }
                for v in self.violations
            ]
            with open(self.violations_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save IP violations: {str(e)}")
    
    def _save_trademarks(self):
        """Save trademark database"""
        try:
            data = [
                {
                    "name": t.name,
                    "registration_number": t.registration_number,
                    "filing_date": t.filing_date.isoformat(),
                    "registration_date": t.registration_date.isoformat() if t.registration_date else None,
                    "status": t.status,
                    "jurisdictions": t.jurisdictions,
                    "classes": t.classes,
                    "description": t.description,
                    "renewal_date": t.renewal_date.isoformat() if t.renewal_date else None,
                    "owner": t.owner
                }
                for t in self.trademarks
            ]
            with open(self.trademarks_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save trademark database: {str(e)}")
    
    def _save_dmca_templates(self):
        """Save DMCA templates"""
        try:
            with open(self.dmca_templates_file, 'w') as f:
                json.dump(self.dmca_templates, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save DMCA templates: {str(e)}")
    
    def _save_monitoring_config(self):
        """Save monitoring configuration"""
        try:
            with open(self.monitoring_config_file, 'w') as f:
                json.dump(self.monitoring_config, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save monitoring config: {str(e)}")
    
    def _get_default_dmca_template(self) -> str:
        """Return default DMCA template"""
        return """
Subject: DMCA Takedown Notice - Copyright Infringement

Dear Sir/Madam,

I am writing to you on behalf of {owner}, the copyright owner of {content_description}.

I have a good faith belief that the content available at the following URL(s) is not authorized by the copyright owner, its agent, or the law:

{infringing_urls}

The original copyrighted work can be found at:

{original_urls}

This letter is an official notification under Section 512(c) of the Digital Millennium Copyright Act ("DMCA"). I request that you immediately remove or disable access to the infringing material as it appears on your service.

I certify under penalty of perjury that:
1. I am the owner or authorized to act on behalf of the owner of the exclusive rights that are allegedly infringed.
2. The information in this notice is accurate.
3. I have a good faith belief that use of the material in the manner complained of is not authorized by the copyright owner, its agent, or the law.

My contact information is as follows:

Name: {contact_name}
Company: {owner}
Address: {address}
Email: {email}
Phone: {phone}

By providing this notice, I am requesting the expeditious removal of the infringing material or disabled access to it, and request that you inform the infringer of this notice and their right to counter-notify pursuant to 17 U.S.C. § 512(g)(3).

Thank you for your prompt attention to this matter.

Sincerely,
{contact_name}
{owner}
{current_date}
"""
    
    def _get_youtube_dmca_template(self) -> str:
        """Return YouTube-specific DMCA template"""
        return """
DMCA Copyright Infringement Notification

Attention: YouTube Legal Support

My name is {contact_name} and I am the {position} of {owner}.

A website hosted on your platform is infringing on copyright-protected work owned by my company.

Original work: {content_description}
Located at: {original_urls}

The unauthorized and infringing copy can be found at: {infringing_urls}

This letter is official notification under the provisions of Section 512(c) of the Digital Millennium Copyright Act ("DMCA") to effect removal of the above-reported infringements. I request that YouTube expeditiously remove or disable access to the infringing material as set forth in this letter.

I have a good faith belief that use of the material in the manner complained of is not authorized by the copyright owner, its agent, or the law. The information in this notification is accurate, and under penalty of perjury, I am authorized to act on behalf of the owner of an exclusive right that is allegedly infringed.

Please send me a prompt response indicating the actions you have taken to resolve this matter.

Sincerely,

{contact_name}
{owner}
{address}
{email}
{phone}

{current_date}
"""
    
    def _get_shopify_dmca_template(self) -> str:
        """Return Shopify-specific DMCA template"""
        return """
SUBJECT: DMCA Copyright Infringement Notification

ATTN: Shopify Legal Department

My name is {contact_name} and I am the {position} of {owner}.

I am contacting you as the authorized representative of the copyright holder, {owner}.

It has come to my attention that a Shopify store is offering counterfeit products and/or using copyrighted images without authorization.

The original copyrighted work is: {content_description}
Located at: {original_urls}

The infringing material is located at: {infringing_urls}

This email serves as official notice under Section 512(c) of the Digital Millennium Copyright Act (DMCA).

I have a good faith belief that the disputed use is not authorized by the copyright owner, its agent, or the law. The information in this notification is accurate, and under penalty of perjury, I am authorized to act on behalf of the owner of an exclusive right that is allegedly infringed.

I request that Shopify expeditiously remove or disable access to the infringing material.

My contact information is:
{contact_name}
{owner}
{address}
{email}
{phone}

Thank you for your prompt attention to this matter.

Sincerely,
{contact_name}
{current_date}
"""

    async def add_trademark(self, trademark_data: Dict[str, Any]) -> TrademarkEntry:
        """
        Add a new trademark to the database
        
        Args:
            trademark_data: Dictionary with trademark information
            
        Returns:
            The created TrademarkEntry object
        """
        # Create trademark entry
        new_trademark = TrademarkEntry(
            name=trademark_data["name"],
            registration_number=trademark_data.get("registration_number"),
            filing_date=datetime.fromisoformat(trademark_data["filing_date"]) if isinstance(trademark_data["filing_date"], str) else trademark_data["filing_date"],
            registration_date=datetime.fromisoformat(trademark_data["registration_date"]) if isinstance(trademark_data.get("registration_date"), str) else trademark_data.get("registration_date"),
            status=trademark_data.get("status", "active"),
            jurisdictions=trademark_data.get("jurisdictions", []),
            classes=trademark_data.get("classes", []),
            description=trademark_data.get("description"),
            renewal_date=datetime.fromisoformat(trademark_data["renewal_date"]) if isinstance(trademark_data.get("renewal_date"), str) else trademark_data.get("renewal_date"),
            owner=trademark_data.get("owner", "MystiConnect LLC")
        )
        
        # Add to database
        self.trademarks.append(new_trademark)
        self._save_trademarks()
        
        logger.info(f"Added trademark: {new_trademark.name}")
        return new_trademark
    
    async def report_violation(self, violation_data: Dict[str, Any]) -> IPViolation:
        """
        Report a new IP violation
        
        Args:
            violation_data: Dictionary with violation information
            
        Returns:
            The created IPViolation object
        """
        # Generate ID
        violation_id = f"V{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Create violation entry
        new_violation = IPViolation(
            id=violation_id,
            violation_type=ViolationType(violation_data["violation_type"]),
            discovery_date=datetime.fromisoformat(violation_data["discovery_date"]) if isinstance(violation_data.get("discovery_date"), str) else violation_data.get("discovery_date", datetime.now()),
            source_url=violation_data["source_url"],
            platform=violation_data["platform"],
            severity=violation_data["severity"],
            description=violation_data["description"],
            evidence_urls=violation_data.get("evidence_urls", []),
            status=violation_data.get("status", "new"),
            assigned_to=violation_data.get("assigned_to"),
            resolution_date=None,
            resolution_notes=None
        )
        
        # Add to database
        self.violations.append(new_violation)
        self._save_violations()
        
        logger.info(f"Reported violation: {violation_id} - {new_violation.description[:50]}...")
        return new_violation
    
    async def generate_dmca_notice(self, 
                                  violation_id: str, 
                                  template_type: str = "standard",
                                  contact_info: Optional[Dict[str, str]] = None) -> str:
        """
        Generate a DMCA takedown notice for a violation
        
        Args:
            violation_id: ID of the violation
            template_type: Template to use (standard, youtube, shopify, etc.)
            contact_info: Contact information to use in the notice
            
        Returns:
            Generated DMCA notice text
        """
        # Find violation
        violation = next((v for v in self.violations if v.id == violation_id), None)
        if not violation:
            raise ValueError(f"Violation not found: {violation_id}")
        
        # Get template
        template = self.dmca_templates.get(template_type, self.dmca_templates["standard"])
        
        # Default contact info
        if contact_info is None:
            contact_info = {
                "contact_name": "Legal Department",
                "position": "Legal Representative",
                "owner": "MystiConnect LLC",
                "address": "123 MystiConnect Way, Business District, State 12345",
                "email": "legal@mysticonnect.com",
                "phone": "555-123-4567"
            }
        
        # Fill in template
        dmca_notice = template.format(
            content_description="MystiConnect content and intellectual property",
            infringing_urls="\n".join(f"- {violation.source_url}" + 
                                     ("" if not violation.evidence_urls else "\n" + 
                                      "\n".join(f"- {url}" for url in violation.evidence_urls))),
            original_urls="https://mysticonnect.com/ip-portfolio",
            current_date=datetime.now().strftime("%B %d, %Y"),
            **contact_info
        )
        
        return dmca_notice
    
    async def scan_for_violations(self, platforms: Optional[List[str]] = None) -> List[IPViolation]:
        """
        Scan for potential IP violations across platforms
        
        Args:
            platforms: List of platforms to scan (None for all configured platforms)
            
        Returns:
            List of detected violations
        """
        if platforms is None:
            platforms = [p["name"] for p in self.monitoring_config["platforms"] if p["enabled"]]
        
        logger.info(f"Starting IP violation scan on platforms: {', '.join(platforms)}")
        
        # Keywords to scan for
        keywords = self.monitoring_config["keywords"]
        trademarks = [t.name for t in self.trademarks]
        search_terms = list(set(keywords + trademarks))
        
        detected_violations = []
        
        # This is a simplified implementation
        # In a real system, you would use platform-specific APIs or web scraping
        
        for platform in platforms:
            for term in search_terms:
                logger.info(f"Scanning {platform} for term: {term}")
                
                try:
                    # Simulate finding violations
                    # In a real implementation, this would use proper APIs or web scraping
                    
                    if platform == "Google":
                        # Simulate Google search
                        await asyncio.sleep(1)
                    elif platform == "Amazon":
                        # Simulate Amazon search
                        await asyncio.sleep(1)
                    elif platform == "Shopify":
                        # Simulate Shopify search
                        await asyncio.sleep(1)
                    # Other platforms...
                    
                    # For the demo, let's add a simulated violation every 5 scans
                    import random
                    if random.random() < 0.2:
                        violation_data = {
                            "violation_type": random.choice([t.value for t in ViolationType]),
                            "source_url": f"https://{platform.lower()}.com/product/{term.lower().replace(' ', '-')}-{random.randint(1000,9999)}",
                            "platform": platform,
                            "severity": random.randint(1, 5),
                            "description": f"Potential unauthorized use of '{term}' trademark on {platform}",
                            "evidence_urls": [f"https://{platform.lower()}.com/img/{random.randint(1000,9999)}.jpg"],
                            "status": "new"
                        }
                        
                        violation = await self.report_violation(violation_data)
                        detected_violations.append(violation)
                
                except Exception as e:
                    logger.error(f"Error scanning {platform} for '{term}': {str(e)}")
        
        logger.info(f"Scan complete. Detected {len(detected_violations)} potential violations.")
        return detected_violations
    
    async def update_violation_status(self, violation_id: str, status: str, notes: Optional[str] = None) -> IPViolation:
        """
        Update the status of a violation
        
        Args:
            violation_id: ID of the violation
            status: New status
            notes: Optional notes about the status change
            
        Returns:
            Updated violation object
        """
        # Find violation
        violation = next((v for v in self.violations if v.id == violation_id), None)
        if not violation:
            raise ValueError(f"Violation not found: {violation_id}")
        
        # Update status
        old_status = violation.status
        violation.status = status
        
        # Add resolution info if resolved
        if status in ["addressed", "resolved"]:
            violation.resolution_date = datetime.now()
            violation.resolution_notes = notes or f"Marked as {status} on {datetime.now().strftime('%Y-%m-%d')}"
        
        # Save changes
        self._save_violations()
        
        logger.info(f"Updated violation {violation_id} status: {old_status} -> {status}")
        return violation
    
    async def get_trademark_report(self) -> str:
        """
        Generate a trademark status report
        
        Returns:
            Markdown formatted report
        """
        if not self.trademarks:
            return "No trademarks registered in the system."
        
        report = "# MystiConnect Trademark Portfolio Report\n\n"
        report += f"*Generated on {datetime.now().strftime('%Y-%m-%d')}*\n\n"
        
        report += "## Active Trademarks\n\n"
        active_trademarks = [t for t in self.trademarks if t.status == "active"]
        if active_trademarks:
            report += "| Name | Registration # | Filing Date | Registration Date | Renewal Date |\n"
            report += "|------|---------------|-------------|-------------------|-------------|\n"
            for tm in active_trademarks:
                report += f"| {tm.name} | {tm.registration_number or 'N/A'} | "
                report += f"{tm.filing_date.strftime('%Y-%m-%d')} | "
                report += f"{tm.registration_date.strftime('%Y-%m-%d') if tm.registration_date else 'Pending'} | "
                report += f"{tm.renewal_date.strftime('%Y-%m-%d') if tm.renewal_date else 'N/A'} |\n"
        else:
            report += "*No active trademarks.*\n\n"
        
        report += "\n## Pending Applications\n\n"
        pending_trademarks = [t for t in self.trademarks if t.status == "applied" or t.status == "pending"]
        if pending_trademarks:
            report += "| Name | Filing Date | Status | Jurisdictions |\n"
            report += "|------|-------------|--------|---------------|\n"
            for tm in pending_trademarks:
                report += f"| {tm.name} | {tm.filing_date.strftime('%Y-%m-%d')} | "
                report += f"{tm.status.capitalize()} | {', '.join(tm.jurisdictions) if tm.jurisdictions else 'N/A'} |\n"
        else:
            report += "*No pending trademark applications.*\n\n"
        
        report += "\n## Renewal Deadlines\n\n"
        now = datetime.now()
        upcoming_renewals = [t for t in self.trademarks if t.renewal_date and t.renewal_date > now and t.renewal_date < now + timedelta(days=365)]
        if upcoming_renewals:
            report += "| Name | Registration # | Renewal Date | Days Left |\n"
            report += "|------|---------------|--------------|----------|\n"
            for tm in upcoming_renewals:
                days_left = (tm.renewal_date - now).days
                report += f"| {tm.name} | {tm.registration_number or 'N/A'} | "
                report += f"{tm.renewal_date.strftime('%Y-%m-%d')} | {days_left} |\n"
        else:
            report += "*No trademark renewals due within the next year.*\n\n"
        
        return report
    
    async def get_violation_report(self, status: Optional[str] = None) -> str:
        """
        Generate a report of IP violations
        
        Args:
            status: Filter by status (None for all)
            
        Returns:
            Markdown formatted report
        """
        if not self.violations:
            return "No IP violations recorded in the system."
        
        # Filter by status if provided
        violations_list = self.violations
        if status:
            violations_list = [v for v in violations_list if v.status == status]
            
        if not violations_list:
            return f"No IP violations with status '{status}' found."
        
        report = "# MystiConnect IP Violation Report\n\n"
        report += f"*Generated on {datetime.now().strftime('%Y-%m-%d')}*\n\n"
        
        if status:
            report += f"*Filtered by status: {status}*\n\n"
        
        report += "| ID | Type | Platform | Severity | Status | Discovery Date |\n"
        report += "|-----|------|----------|----------|--------|---------------|\n"
        
        for violation in sorted(violations_list, key=lambda v: v.discovery_date, reverse=True):
            report += f"| {violation.id} | {violation.violation_type.value} | {violation.platform} | "
            report += f"{'⚠️' * violation.severity} | {violation.status} | {violation.discovery_date.strftime('%Y-%m-%d')} |\n"
        
        return report
