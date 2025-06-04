"""
NovaOps Global Scanner - External intelligence gathering
Monitors news, grants, legal updates, and market trends for MystiConnect
"""

import os
import json
import logging
import asyncio
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Set
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import hashlib
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.global_scanner')

# Source types
class SourceType(Enum):
    NEWS = "news"
    GRANTS = "grants"
    LEGAL = "legal"
    MARKET = "market"
    TECHNOLOGY = "technology"
    COMPETITORS = "competitors"
    REGULATIONS = "regulations"
    RESEARCH = "research"

# Item relevance
class Relevance(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NOISE = "noise"

# Scan frequency
class ScanFrequency(Enum):
    REALTIME = "realtime"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"

@dataclass
class IntelligenceItem:
    """External intelligence item model"""
    id: str
    source_type: SourceType
    title: str
    summary: str
    url: Optional[str]
    relevance: Relevance
    keywords: List[str]
    detected_at: datetime
    published_at: Optional[datetime] = None
    author: Optional[str] = None
    metadata: Dict[str, Any] = None
    processed: bool = False
    actions_taken: List[str] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.actions_taken is None:
            self.actions_taken = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['source_type'] = self.source_type.value
        data['relevance'] = self.relevance.value
        data['detected_at'] = self.detected_at.isoformat()
        if self.published_at:
            data['published_at'] = self.published_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IntelligenceItem':
        """Create from dictionary"""
        data['source_type'] = SourceType(data['source_type'])
        data['relevance'] = Relevance(data['relevance'])
        data['detected_at'] = datetime.fromisoformat(data['detected_at'])
        if data.get('published_at'):
            data['published_at'] = datetime.fromisoformat(data['published_at'])
        return cls(**data)

@dataclass
class ScanSource:
    """Configuration for a scan source"""
    name: str
    type: SourceType
    url: Optional[str]
    frequency: ScanFrequency
    keywords: List[str]
    filters: Dict[str, Any] = None
    last_scan: Optional[datetime] = None
    enabled: bool = True
    
    def __post_init__(self):
        if self.filters is None:
            self.filters = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['frequency'] = self.frequency.value
        if self.last_scan:
            data['last_scan'] = self.last_scan.isoformat()
        return data

class GlobalScanner:
    """Main external intelligence scanner"""
    
    def __init__(self):
        self.intelligence_items: Dict[str, IntelligenceItem] = {}
        self.scan_sources: Dict[str, ScanSource] = {}
        self.rss_client = None
        self.news_api_client = None
        
        # Storage
        self.data_dir = Path("data/intelligence")
        self.items_file = self.data_dir / "intelligence_items.json"
        self.sources_file = self.data_dir / "scan_sources.json"
        self.alerts_file = self.data_dir / "intelligence_alerts.json"
        
        # Keywords and patterns
        self.critical_keywords = [
            "mysticonnect", "mystic connect", "anonova", "sacred tech",
            "mystical technology", "spiritual AI", "divine code"
        ]
        
        self.industry_keywords = [
            "AI assistant", "voice AI", "conversational AI", "AI companion",
            "personal AI", "AI ethics", "AI regulation", "AI funding",
            "spiritual technology", "consciousness tech", "metaphysical AI"
        ]
        
        self.grant_keywords = [
            "AI grant", "technology grant", "startup funding", "seed funding",
            "accelerator", "incubator", "SBIR", "STTR", "NSF grant",
            "innovation fund", "research grant"
        ]
        
        self.legal_keywords = [
            "AI regulation", "data privacy", "GDPR", "CCPA", "AI liability",
            "technology law", "intellectual property", "patent", "trademark",
            "terms of service", "privacy policy"
        ]
        
        # Initialize
        self._init_storage()
        self._init_clients()
        self._load_data()
        self._setup_default_sources()
        
        logger.info("GlobalScanner initialized")
    
    def _init_storage(self):
        """Initialize storage"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.items_file, self.sources_file, self.alerts_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _init_clients(self):
        """Initialize external API clients"""
        # RSS feed parsing
        try:
            import feedparser
            self.rss_available = True
        except ImportError:
            self.rss_available = False
            logger.warning("feedparser not installed - RSS scanning disabled. Install with: pip install feedparser")
        
        # News API
        news_api_key = os.getenv('NEWS_API_KEY')
        if news_api_key:
            try:
                from newsapi import NewsApiClient
                self.news_api_client = NewsApiClient(api_key=news_api_key)
                logger.info("News API client initialized")
            except ImportError:
                logger.warning("newsapi-python not installed. Install with: pip install newsapi-python")
        else:
            logger.warning("NEWS_API_KEY not found - News API scanning disabled")
    
    def _load_data(self):
        """Load intelligence data"""
        # Load items
        try:
            with open(self.items_file, 'r') as f:
                data = json.load(f)
                for item_id, item_data in data.items():
                    self.intelligence_items[item_id] = IntelligenceItem.from_dict(item_data)
            logger.info(f"Loaded {len(self.intelligence_items)} intelligence items")
        except Exception as e:
            logger.error(f"Failed to load intelligence items: {e}")
        
        # Load sources
        try:
            with open(self.sources_file, 'r') as f:
                data = json.load(f)
                for source_name, source_data in data.items():
                    source_data['type'] = SourceType(source_data['type'])
                    source_data['frequency'] = ScanFrequency(source_data['frequency'])
                    if source_data.get('last_scan'):
                        source_data['last_scan'] = datetime.fromisoformat(source_data['last_scan'])
                    self.scan_sources[source_name] = ScanSource(**source_data)
            logger.info(f"Loaded {len(self.scan_sources)} scan sources")
        except Exception as e:
            logger.error(f"Failed to load scan sources: {e}")
    
    def _save_items(self):
        """Save intelligence items"""
        try:
            data = {item_id: item.to_dict() for item_id, item in self.intelligence_items.items()}
            with open(self.items_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save intelligence items: {e}")
    
    def _save_sources(self):
        """Save scan sources"""
        try:
            data = {source_name: source.to_dict() for source_name, source in self.scan_sources.items()}
            with open(self.sources_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save scan sources: {e}")
    
    def _setup_default_sources(self):
        """Setup default scan sources"""
        default_sources = [
            # News sources
            ScanSource(
                name="TechCrunch AI",
                type=SourceType.NEWS,
                url="https://techcrunch.com/category/artificial-intelligence/feed/",
                frequency=ScanFrequency.HOURLY,
                keywords=self.industry_keywords
            ),
            ScanSource(
                name="VentureBeat AI",
                type=SourceType.NEWS,
                url="https://venturebeat.com/ai/feed/",
                frequency=ScanFrequency.HOURLY,
                keywords=self.industry_keywords
            ),
            # Grant sources
            ScanSource(
                name="Grants.gov",
                type=SourceType.GRANTS,
                url="https://www.grants.gov/rss/opportunity.xml",
                frequency=ScanFrequency.DAILY,
                keywords=self.grant_keywords
            ),
            ScanSource(
                name="NSF Funding",
                type=SourceType.GRANTS,
                url="https://www.nsf.gov/funding/rss.xml",
                frequency=ScanFrequency.DAILY,
                keywords=self.grant_keywords
            ),
            # Legal sources
            ScanSource(
                name="AI Legal News",
                type=SourceType.LEGAL,
                url=None,  # Would use API
                frequency=ScanFrequency.DAILY,
                keywords=self.legal_keywords
            ),
            # Market intelligence
            ScanSource(
                name="AI Market Trends",
                type=SourceType.MARKET,
                url=None,  # Would use multiple APIs
                frequency=ScanFrequency.DAILY,
                keywords=self.industry_keywords
            )
        ]
        
        # Add default sources if not already present
        for source in default_sources:
            if source.name not in self.scan_sources:
                self.scan_sources[source.name] = source
        
        self._save_sources()
    
    def add_scan_source(self, name: str, type: Union[str, SourceType],
                       url: Optional[str] = None,
                       frequency: Union[str, ScanFrequency] = ScanFrequency.DAILY,
                       keywords: Optional[List[str]] = None) -> ScanSource:
        """Add a new scan source"""
        # Convert types
        if isinstance(type, str):
            type = SourceType(type)
        if isinstance(frequency, str):
            frequency = ScanFrequency(frequency)
        
        # Create source
        source = ScanSource(
            name=name,
            type=type,
            url=url,
            frequency=frequency,
            keywords=keywords or []
        )
        
        # Store and save
        self.scan_sources[name] = source
        self._save_sources()
        
        logger.info(f"Added scan source: {name}")
        return source
    
    async def scan_rss_feed(self, source: ScanSource) -> List[IntelligenceItem]:
        """Scan an RSS feed for relevant items"""
        if not self.rss_available or not source.url:
            return []
        
        try:
            import feedparser
            feed = feedparser.parse(source.url)
            items = []
            
            for entry in feed.entries[:50]:  # Limit to recent 50
                # Check relevance
                relevance = self._calculate_relevance(
                    entry.get('title', '') + ' ' + entry.get('summary', ''),
                    source.keywords
                )
                
                if relevance != Relevance.NOISE:
                    # Generate unique ID
                    content = f"{entry.get('title', '')}{entry.get('link', '')}"
                    item_id = hashlib.md5(content.encode()).hexdigest()
                    
                    # Skip if already processed
                    if item_id in self.intelligence_items:
                        continue
                    
                    # Extract keywords
                    keywords = self._extract_keywords(
                        entry.get('title', '') + ' ' + entry.get('summary', '')
                    )
                    
                    # Create intelligence item
                    item = IntelligenceItem(
                        id=item_id,
                        source_type=source.type,
                        title=entry.get('title', 'No title'),
                        summary=entry.get('summary', '')[:500],
                        url=entry.get('link'),
                        relevance=relevance,
                        keywords=keywords,
                        detected_at=datetime.now(),
                        published_at=datetime.fromtimestamp(
                            time.mktime(entry.get('published_parsed', time.localtime()))
                        ) if entry.get('published_parsed') else None,
                        author=entry.get('author'),
                        metadata={'source': source.name}
                    )
                    
                    items.append(item)
                    self.intelligence_items[item_id] = item
            
            logger.info(f"Found {len(items)} relevant items from {source.name}")
            return items
            
        except Exception as e:
            logger.error(f"Failed to scan RSS feed {source.name}: {e}")
            return []
    
    async def scan_news_api(self, keywords: List[str]) -> List[IntelligenceItem]:
        """Scan news using News API"""
        if not self.news_api_client:
            return []
        
        try:
            items = []
            query = ' OR '.join(keywords[:5])  # API limit
            
            # Search news
            response = self.news_api_client.get_everything(
                q=query,
                language='en',
                sort_by='relevancy',
                page_size=50
            )
            
            for article in response.get('articles', []):
                # Calculate relevance
                relevance = self._calculate_relevance(
                    article.get('title', '') + ' ' + article.get('description', ''),
                    self.industry_keywords
                )
                
                if relevance != Relevance.NOISE:
                    # Generate unique ID
                    content = f"{article.get('title', '')}{article.get('url', '')}"
                    item_id = hashlib.md5(content.encode()).hexdigest()
                    
                    # Skip if already processed
                    if item_id in self.intelligence_items:
                        continue
                    
                    # Extract keywords
                    keywords = self._extract_keywords(
                        article.get('title', '') + ' ' + article.get('description', '')
                    )
                    
                    # Create intelligence item
                    item = IntelligenceItem(
                        id=item_id,
                        source_type=SourceType.NEWS,
                        title=article.get('title', 'No title'),
                        summary=article.get('description', '')[:500],
                        url=article.get('url'),
                        relevance=relevance,
                        keywords=keywords,
                        detected_at=datetime.now(),
                        published_at=datetime.fromisoformat(
                            article.get('publishedAt', '').replace('Z', '+00:00')
                        ) if article.get('publishedAt') else None,
                        author=article.get('author'),
                        metadata={'source': 'NewsAPI', 'source_name': article.get('source', {}).get('name')}
                    )
                    
                    items.append(item)
                    self.intelligence_items[item_id] = item
            
            logger.info(f"Found {len(items)} relevant news items")
            return items
            
        except Exception as e:
            logger.error(f"Failed to scan News API: {e}")
            return []
    
    def _calculate_relevance(self, content: str, keywords: List[str]) -> Relevance:
        """Calculate relevance of content"""
        content_lower = content.lower()
        
        # Check for critical keywords (our brand/product)
        for keyword in self.critical_keywords:
            if keyword.lower() in content_lower:
                return Relevance.CRITICAL
        
        # Count matching keywords
        match_count = sum(1 for keyword in keywords if keyword.lower() in content_lower)
        
        # Determine relevance based on matches
        if match_count >= 5:
            return Relevance.HIGH
        elif match_count >= 3:
            return Relevance.MEDIUM
        elif match_count >= 1:
            return Relevance.LOW
        else:
            return Relevance.NOISE
    
    def _extract_keywords(self, content: str) -> List[str]:
        """Extract relevant keywords from content"""
        content_lower = content.lower()
        found_keywords = []
        
        # Check all keyword lists
        all_keywords = (
            self.critical_keywords + 
            self.industry_keywords + 
            self.grant_keywords + 
            self.legal_keywords
        )
        
        for keyword in all_keywords:
            if keyword.lower() in content_lower:
                found_keywords.append(keyword)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_keywords = []
        for keyword in found_keywords:
            if keyword.lower() not in seen:
                seen.add(keyword.lower())
                unique_keywords.append(keyword)
        
        return unique_keywords[:10]  # Limit to top 10
    
    async def perform_scan(self, source_types: Optional[List[SourceType]] = None) -> Dict[str, Any]:
        """Perform intelligence scan"""
        scan_results = {
            'scan_time': datetime.now().isoformat(),
            'sources_scanned': 0,
            'items_found': 0,
            'critical_items': 0,
            'by_type': {},
            'new_items': []
        }
        
        # Filter sources by type if specified
        sources_to_scan = self.scan_sources.values()
        if source_types:
            sources_to_scan = [s for s in sources_to_scan if s.type in source_types]
        
        # Scan each source
        for source in sources_to_scan:
            if not source.enabled:
                continue
            
            # Check if it's time to scan based on frequency
            if source.last_scan:
                time_since_last = datetime.now() - source.last_scan
                if source.frequency == ScanFrequency.HOURLY and time_since_last < timedelta(hours=1):
                    continue
                elif source.frequency == ScanFrequency.DAILY and time_since_last < timedelta(days=1):
                    continue
                elif source.frequency == ScanFrequency.WEEKLY and time_since_last < timedelta(days=7):
                    continue
            
            scan_results['sources_scanned'] += 1
            
            # Perform scan based on source type
            if source.type in [SourceType.NEWS, SourceType.GRANTS] and source.url:
                items = await self.scan_rss_feed(source)
            elif source.type == SourceType.NEWS and self.news_api_client:
                items = await self.scan_news_api(source.keywords)
            else:
                # Mock data for testing when APIs not available
                if not self.rss_available and not self.news_api_client:
                    items = await self._generate_mock_items(source)
                else:
                    items = []
            
            # Update results
            scan_results['items_found'] += len(items)
            scan_results['by_type'][source.type.value] = scan_results['by_type'].get(source.type.value, 0) + len(items)
            
            for item in items:
                if item.relevance == Relevance.CRITICAL:
                    scan_results['critical_items'] += 1
                scan_results['new_items'].append(item.to_dict())
            
            # Update last scan time
            source.last_scan = datetime.now()
        
        # Save data
        self._save_items()
        self._save_sources()
        
        # Generate alerts for critical items
        if scan_results['critical_items'] > 0:
            self._generate_alerts(scan_results)
        
        return scan_results
    
    async def _generate_mock_items(self, source: ScanSource) -> List[IntelligenceItem]:
        """Generate mock intelligence items for testing"""
        mock_items = []
        
        if source.type == SourceType.NEWS:
            mock_data = [
                {
                    'title': 'MystiConnect Revolutionizes AI Companion Space',
                    'summary': 'MystiConnect and their ANONOVA AI assistant are gaining traction in the spiritual technology market.',
                    'keywords': ['mysticonnect', 'anonova', 'AI assistant', 'spiritual technology']
                },
                {
                    'title': 'New AI Assistant Startup Raises $50M Series A',
                    'summary': 'A new AI assistant company focusing on spiritual technology has raised significant funding.',
                    'keywords': ['AI assistant', 'startup funding', 'spiritual technology']
                },
                {
                    'title': 'AI Ethics Guidelines Updated for Personal AI Companions',
                    'summary': 'New regulations proposed for AI companions that interact with users on personal levels.',
                    'keywords': ['AI ethics', 'AI regulation', 'personal AI']
                }
            ]
        elif source.type == SourceType.GRANTS:
            mock_data = [
                {
                    'title': 'NSF Announces $10M Grant for AI Innovation',
                    'summary': 'National Science Foundation opens applications for AI research grants focusing on human-AI interaction.',
                    'keywords': ['NSF grant', 'AI grant', 'research grant']
                }
            ]
        elif source.type == SourceType.LEGAL:
            mock_data = [
                {
                    'title': 'New Data Privacy Laws for AI Applications',
                    'summary': 'California proposes new data privacy requirements specifically for AI applications.',
                    'keywords': ['data privacy', 'AI regulation', 'CCPA']
                }
            ]
        else:
            mock_data = []
        
        for data in mock_data:
            # Calculate relevance
            relevance = self._calculate_relevance(
                data['title'] + ' ' + data['summary'],
                source.keywords
            )
            
            # Generate unique ID
            content = f"{data['title']}{source.name}{datetime.now().isoformat()}"
            item_id = hashlib.md5(content.encode()).hexdigest()
            
            # Skip if already exists
            if item_id in self.intelligence_items:
                continue
            
            # Create item
            item = IntelligenceItem(
                id=item_id,
                source_type=source.type,
                title=data['title'],
                summary=data['summary'],
                url=f"https://example.com/{item_id}",
                relevance=relevance,
                keywords=data['keywords'],
                detected_at=datetime.now(),
                published_at=datetime.now() - timedelta(hours=2),
                metadata={'source': source.name, 'mock': True}
            )
            
            mock_items.append(item)
            self.intelligence_items[item_id] = item
        
        logger.info(f"Generated {len(mock_items)} mock items for {source.name}")
        return mock_items
    
    def _generate_alerts(self, scan_results: Dict[str, Any]):
        """Generate alerts for critical intelligence"""
        alerts = []
        
        for item_data in scan_results['new_items']:
            if item_data['relevance'] == Relevance.CRITICAL.value:
                alerts.append({
                    'id': f"alert_{item_data['id']}",
                    'type': 'critical_intelligence',
                    'title': f"CRITICAL: {item_data['title']}",
                    'message': f"Critical intelligence detected: {item_data['summary'][:200]}...",
                    'item_id': item_data['id'],
                    'source_type': item_data['source_type'],
                    'url': item_data.get('url'),
                    'created_at': datetime.now().isoformat()
                })
        
        # Save alerts
        try:
            existing_alerts = []
            if self.alerts_file.exists():
                with open(self.alerts_file, 'r') as f:
                    content = f.read()
                    if content:
                        existing_alerts = json.loads(content)
                        # Ensure it's a list
                        if not isinstance(existing_alerts, list):
                            existing_alerts = []
            
            existing_alerts.extend(alerts)
            
            with open(self.alerts_file, 'w') as f:
                json.dump(existing_alerts, f, indent=2)
            
            logger.warning(f"Generated {len(alerts)} critical intelligence alerts")
        except Exception as e:
            logger.error(f"Failed to save alerts: {e}")
    
    def get_recent_intelligence(self, hours: int = 24, 
                              source_types: Optional[List[SourceType]] = None,
                              min_relevance: Relevance = Relevance.LOW) -> List[IntelligenceItem]:
        """Get recent intelligence items"""
        cutoff = datetime.now() - timedelta(hours=hours)
        items = []
        
        relevance_order = {
            Relevance.CRITICAL: 0,
            Relevance.HIGH: 1,
            Relevance.MEDIUM: 2,
            Relevance.LOW: 3,
            Relevance.NOISE: 4
        }
        
        min_relevance_value = relevance_order[min_relevance]
        
        for item in self.intelligence_items.values():
            # Check time
            if item.detected_at < cutoff:
                continue
            
            # Check source type
            if source_types and item.source_type not in source_types:
                continue
            
            # Check relevance
            if relevance_order[item.relevance] > min_relevance_value:
                continue
            
            items.append(item)
        
        # Sort by relevance then by time
        items.sort(key=lambda x: (relevance_order[x.relevance], x.detected_at), reverse=True)
        
        return items
    
    def search_intelligence(self, query: str, limit: int = 50) -> List[IntelligenceItem]:
        """Search intelligence items"""
        query_lower = query.lower()
        results = []
        
        for item in self.intelligence_items.values():
            # Search in title, summary, and keywords
            if (query_lower in item.title.lower() or 
                query_lower in item.summary.lower() or
                any(query_lower in k.lower() for k in item.keywords)):
                results.append(item)
        
        # Sort by relevance and recency
        results.sort(key=lambda x: (x.relevance.value, x.detected_at), reverse=True)
        
        return results[:limit]
    
    def get_grant_opportunities(self) -> List[IntelligenceItem]:
        """Get all grant opportunities"""
        grants = [item for item in self.intelligence_items.values() 
                 if item.source_type == SourceType.GRANTS and 
                 not item.processed]
        
        # Sort by relevance and date
        grants.sort(key=lambda x: (x.relevance.value, x.detected_at), reverse=True)
        
        return grants
    
    def mark_processed(self, item_id: str, actions: List[str]):
        """Mark an intelligence item as processed"""
        if item_id in self.intelligence_items:
            item = self.intelligence_items[item_id]
            item.processed = True
            item.actions_taken.extend(actions)
            self._save_items()
            logger.info(f"Marked item {item_id} as processed with actions: {actions}")
    
    def generate_intelligence_report(self) -> Dict[str, Any]:
        """Generate comprehensive intelligence report"""
        now = datetime.now()
        
        # Time periods
        last_24h = now - timedelta(hours=24)
        last_week = now - timedelta(days=7)
        last_month = now - timedelta(days=30)
        
        # Count items by period and type
        report = {
            'generated_at': now.isoformat(),
            'total_items': len(self.intelligence_items),
            'last_24h': {
                'total': 0,
                'critical': 0,
                'by_type': {}
            },
            'last_week': {
                'total': 0,
                'critical': 0,
                'by_type': {}
            },
            'last_month': {
                'total': 0,
                'critical': 0,
                'by_type': {}
            },
            'unprocessed': {
                'total': 0,
                'critical': 0,
                'grants': 0
            },
            'top_keywords': {},
            'recent_critical': []
        }
        
        # Analyze items
        keyword_counts = {}
        
        for item in self.intelligence_items.values():
            # Count by period
            if item.detected_at > last_24h:
                report['last_24h']['total'] += 1
                if item.relevance == Relevance.CRITICAL:
                    report['last_24h']['critical'] += 1
                type_key = item.source_type.value
                report['last_24h']['by_type'][type_key] = report['last_24h']['by_type'].get(type_key, 0) + 1
            
            if item.detected_at > last_week:
                report['last_week']['total'] += 1
                if item.relevance == Relevance.CRITICAL:
                    report['last_week']['critical'] += 1
                type_key = item.source_type.value
                report['last_week']['by_type'][type_key] = report['last_week']['by_type'].get(type_key, 0) + 1
            
            if item.detected_at > last_month:
                report['last_month']['total'] += 1
                if item.relevance == Relevance.CRITICAL:
                    report['last_month']['critical'] += 1
                type_key = item.source_type.value
                report['last_month']['by_type'][type_key] = report['last_month']['by_type'].get(type_key, 0) + 1
            
            # Count unprocessed
            if not item.processed:
                report['unprocessed']['total'] += 1
                if item.relevance == Relevance.CRITICAL:
                    report['unprocessed']['critical'] += 1
                if item.source_type == SourceType.GRANTS:
                    report['unprocessed']['grants'] += 1
            
            # Count keywords
            for keyword in item.keywords:
                keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
        
        # Top keywords
        sorted_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)
        report['top_keywords'] = dict(sorted_keywords[:20])
        
        # Recent critical items
        critical_items = [item for item in self.intelligence_items.values() 
                         if item.relevance == Relevance.CRITICAL and 
                         item.detected_at > last_week]
        critical_items.sort(key=lambda x: x.detected_at, reverse=True)
        report['recent_critical'] = [item.to_dict() for item in critical_items[:10]]
        
        return report

# Singleton instance
_global_scanner_instance = None

def get_global_scanner() -> GlobalScanner:
    """Get the singleton GlobalScanner instance"""
    global _global_scanner_instance
    if _global_scanner_instance is None:
        _global_scanner_instance = GlobalScanner()
    return _global_scanner_instance

# Test functionality
async def main():
    """Test the global scanner"""
    scanner = get_global_scanner()
    
    # Add test sources without URLs to trigger mock data
    news_source = scanner.add_scan_source(
        name="Mock News Source",
        type=SourceType.NEWS,
        url=None,  # No URL to trigger mock data
        frequency=ScanFrequency.DAILY,
        keywords=scanner.industry_keywords
    )
    
    grants_source = scanner.add_scan_source(
        name="Mock Grants Source", 
        type=SourceType.GRANTS,
        url=None,  # No URL to trigger mock data
        frequency=ScanFrequency.DAILY,
        keywords=scanner.grant_keywords
    )
    
    legal_source = scanner.add_scan_source(
        name="Mock Legal Source",
        type=SourceType.LEGAL,
        url=None,  # No URL to trigger mock data
        frequency=ScanFrequency.DAILY,
        keywords=scanner.legal_keywords
    )
    
    print("Performing intelligence scan...")
    
    # Perform scan
    results = await scanner.perform_scan()
    
    print(f"\nScan Results:")
    print(f"Sources scanned: {results['sources_scanned']}")
    print(f"Items found: {results['items_found']}")
    print(f"Critical items: {results['critical_items']}")
    print(f"By type: {results['by_type']}")
    
    # Get recent intelligence
    recent = scanner.get_recent_intelligence(hours=24, min_relevance=Relevance.LOW)
    print(f"\nRecent intelligence (last 24h, all): {len(recent)} items")
    
    for item in recent[:5]:
        print(f"\n- {item.title}")
        print(f"  Relevance: {item.relevance.value}")
        print(f"  Type: {item.source_type.value}")
        print(f"  Keywords: {', '.join(item.keywords[:5])}")
    
    # Check for critical items
    critical = [item for item in recent if item.relevance == Relevance.CRITICAL]
    if critical:
        print(f"\n🚨 CRITICAL ITEMS FOUND: {len(critical)}")
        for item in critical:
            print(f"  - {item.title}")
    
    # Get grant opportunities
    grants = scanner.get_grant_opportunities()
    print(f"\n💰 Grant Opportunities: {len(grants)}")
    for grant in grants:
        print(f"  - {grant.title}")
    
    # Generate report
    report = scanner.generate_intelligence_report()
    print(f"\nIntelligence Report Summary:")
    print(f"Total items: {report['total_items']}")
    print(f"Last 24h: {report['last_24h']['total']} items ({report['last_24h']['critical']} critical)")
    print(f"Unprocessed: {report['unprocessed']['total']} items")
    print(f"Top keywords: {list(report['top_keywords'].keys())[:5]}")

if __name__ == "__main__":
    asyncio.run(main()) 