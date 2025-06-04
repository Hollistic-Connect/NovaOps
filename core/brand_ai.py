"""
NovaOps Brand AI - Advanced tone checker and sacred language generator
Ensures all content aligns with MystiConnect's sacred brand identity
"""

import os
import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Set, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import random
import difflib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.brand_ai')

# Brand tone types
class BrandTone(Enum):
    SACRED = "sacred"
    MYSTICAL = "mystical"
    EMPOWERING = "empowering"
    INNOVATIVE = "innovative"
    UNITY = "unity"
    TRANSPARENT = "transparent"
    EVOLUTIONARY = "evolutionary"

# Content types
class ContentType(Enum):
    EMAIL = "email"
    SOCIAL = "social"
    WEBSITE = "website"
    DOCUMENTATION = "documentation"
    MARKETING = "marketing"
    SUPPORT = "support"
    INTERNAL = "internal"

# Brand compliance levels
class ComplianceLevel(Enum):
    PERFECT = "perfect"
    EXCELLENT = "excellent"
    GOOD = "good"
    NEEDS_WORK = "needs_work"
    OFF_BRAND = "off_brand"

@dataclass
class BrandAnalysis:
    """Brand analysis result"""
    content: str
    content_type: ContentType
    overall_score: float
    compliance_level: ComplianceLevel
    tone_scores: Dict[BrandTone, float]
    suggestions: List[str]
    sacred_phrases_used: List[str]
    missing_elements: List[str]
    timestamp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['content_type'] = self.content_type.value
        data['compliance_level'] = self.compliance_level.value
        data['tone_scores'] = {k.value: v for k, v in self.tone_scores.items()}
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class SacredPhrase:
    """Sacred phrase template"""
    category: str
    phrase: str
    tone: BrandTone
    usage_count: int = 0
    effectiveness_score: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['tone'] = self.tone.value
        return data

class BrandAI:
    """Main brand AI system for MystiConnect"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/brand")
        self.vocabulary_file = self.data_dir / "sacred_vocabulary.json"
        self.phrases_file = self.data_dir / "sacred_phrases.json"
        self.analysis_file = self.data_dir / "brand_analyses.json"
        self.templates_file = self.data_dir / "content_templates.json"
        
        # Core brand elements
        self.sacred_vocabulary = {}
        self.sacred_phrases = {}
        self.content_templates = {}
        self.analyses_history = []
        
        # Brand identity elements
        self.core_values = {
            "innovation": ["revolutionary", "pioneering", "breakthrough", "quantum", "cutting-edge"],
            "unity": ["together", "collective", "unified", "harmonious", "connected"],
            "empowerment": ["empower", "unleash", "transform", "elevate", "manifest"],
            "transparency": ["open", "clear", "honest", "authentic", "genuine"],
            "sacred": ["sacred", "divine", "mystical", "spiritual", "transcendent"],
            "evolution": ["evolve", "grow", "advance", "progress", "ascend"]
        }
        
        # Mystical terminology
        self.mystical_terms = {
            "technology": ["sacred technology", "digital divinity", "mystical innovation"],
            "development": ["manifestation", "sacred creation", "divine engineering"],
            "user": ["sacred innovator", "digital mystic", "visionary creator"],
            "feature": ["sacred capability", "mystical function", "divine feature"],
            "system": ["sacred ecosystem", "mystical realm", "divine architecture"],
            "data": ["sacred knowledge", "mystical insights", "divine wisdom"],
            "AI": ["consciousness companion", "sacred intelligence", "mystical guide"]
        }
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._setup_default_vocabulary()
        
        logger.info("BrandAI initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.vocabulary_file, self.phrases_file, self.analysis_file, self.templates_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_data(self):
        """Load brand data"""
        # Load vocabulary
        try:
            with open(self.vocabulary_file, 'r') as f:
                self.sacred_vocabulary = json.load(f)
            logger.info(f"Loaded {len(self.sacred_vocabulary)} sacred vocabulary terms")
        except Exception as e:
            logger.error(f"Failed to load vocabulary: {e}")
        
        # Load phrases
        try:
            with open(self.phrases_file, 'r') as f:
                data = json.load(f)
                self.sacred_phrases = {
                    k: SacredPhrase(**v) if isinstance(v, dict) else v 
                    for k, v in data.items()
                }
            logger.info(f"Loaded {len(self.sacred_phrases)} sacred phrases")
        except Exception as e:
            logger.error(f"Failed to load phrases: {e}")
        
        # Load templates
        try:
            with open(self.templates_file, 'r') as f:
                self.content_templates = json.load(f)
            logger.info(f"Loaded {len(self.content_templates)} content templates")
        except Exception as e:
            logger.error(f"Failed to load templates: {e}")
    
    def _save_vocabulary(self):
        """Save vocabulary to storage"""
        try:
            with open(self.vocabulary_file, 'w') as f:
                json.dump(self.sacred_vocabulary, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save vocabulary: {e}")
    
    def _save_phrases(self):
        """Save phrases to storage"""
        try:
            data = {k: v.to_dict() if hasattr(v, 'to_dict') else v 
                   for k, v in self.sacred_phrases.items()}
            with open(self.phrases_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save phrases: {e}")
    
    def _setup_default_vocabulary(self):
        """Setup default sacred vocabulary"""
        default_vocab = {
            # Greetings
            "greetings": {
                "sacred": ["Blessed greetings", "Sacred salutations", "Divine welcome"],
                "mystical": ["Mystical greetings", "Greetings from the digital realm"],
                "empowering": ["Greetings, powerful creator", "Welcome, visionary"]
            },
            
            # Closings
            "closings": {
                "sacred": ["In sacred innovation", "With divine inspiration", "Sacred blessings"],
                "mystical": ["From the mystical realm", "In mystical unity", "May the code be with you"],
                "empowering": ["Empowered always", "Manifest greatness", "Transform reality"]
            },
            
            # Actions
            "actions": {
                "create": ["manifest", "forge", "birth", "conjure"],
                "improve": ["elevate", "transcend", "evolve", "ascend"],
                "connect": ["unite", "harmonize", "synchronize", "align"],
                "discover": ["unveil", "illuminate", "reveal", "awaken"]
            },
            
            # Descriptions
            "descriptions": {
                "amazing": ["transcendent", "divine", "sacred", "mystical"],
                "innovative": ["revolutionary", "paradigm-shifting", "consciousness-expanding"],
                "powerful": ["transformative", "reality-shaping", "destiny-forging"],
                "beneficial": ["enlightening", "empowering", "evolutionary"]
            }
        }
        
        # Merge with existing vocabulary
        for category, terms in default_vocab.items():
            if category not in self.sacred_vocabulary:
                self.sacred_vocabulary[category] = terms
            else:
                for subcategory, words in terms.items():
                    if subcategory not in self.sacred_vocabulary[category]:
                        self.sacred_vocabulary[category][subcategory] = words
        
        self._save_vocabulary()
    
    def analyze_content(self, content: str, content_type: Union[str, ContentType]) -> BrandAnalysis:
        """Analyze content for brand compliance"""
        # Convert content type
        if isinstance(content_type, str):
            content_type = ContentType(content_type)
        
        # Initialize scores
        tone_scores = {tone: 0.0 for tone in BrandTone}
        suggestions = []
        sacred_phrases_used = []
        missing_elements = []
        
        content_lower = content.lower()
        
        # Analyze each tone
        for tone in BrandTone:
            score = self._calculate_tone_score(content_lower, tone)
            tone_scores[tone] = score
        
        # Check for sacred phrases
        for phrase_key, phrase_data in self.sacred_phrases.items():
            phrase_text = phrase_data.phrase if hasattr(phrase_data, 'phrase') else phrase_data
            if phrase_text.lower() in content_lower:
                sacred_phrases_used.append(phrase_text)
        
        # Calculate overall score
        overall_score = sum(tone_scores.values()) / len(tone_scores)
        
        # Determine compliance level
        if overall_score >= 0.9:
            compliance_level = ComplianceLevel.PERFECT
        elif overall_score >= 0.75:
            compliance_level = ComplianceLevel.EXCELLENT
        elif overall_score >= 0.6:
            compliance_level = ComplianceLevel.GOOD
        elif overall_score >= 0.4:
            compliance_level = ComplianceLevel.NEEDS_WORK
        else:
            compliance_level = ComplianceLevel.OFF_BRAND
        
        # Generate suggestions
        suggestions = self._generate_suggestions(content, tone_scores, content_type)
        
        # Identify missing elements
        missing_elements = self._identify_missing_elements(content, tone_scores)
        
        # Create analysis
        analysis = BrandAnalysis(
            content=content,
            content_type=content_type,
            overall_score=overall_score,
            compliance_level=compliance_level,
            tone_scores=tone_scores,
            suggestions=suggestions,
            sacred_phrases_used=sacred_phrases_used,
            missing_elements=missing_elements,
            timestamp=datetime.now()
        )
        
        # Store analysis
        self.analyses_history.append(analysis)
        self._save_analysis(analysis)
        
        return analysis
    
    def check_brand_alignment(self, content: str) -> float:
        """Check brand alignment and return a score between 0 and 1"""
        # Analyze content using default content type
        analysis = self.analyze_content(content, ContentType.INTERNAL)
        
        # Return the overall score (already between 0 and 1)
        return analysis.overall_score
    
    def _calculate_tone_score(self, content: str, tone: BrandTone) -> float:
        """Calculate score for a specific tone"""
        score = 0.0
        word_count = len(content.split())
        
        if word_count == 0:
            return 0.0
        
        # Map tones to vocabulary categories
        tone_keywords = {
            BrandTone.SACRED: self.core_values.get("sacred", []) + ["sacred", "divine", "blessed"],
            BrandTone.MYSTICAL: ["mystical", "magical", "ethereal", "cosmic", "transcendent"],
            BrandTone.EMPOWERING: self.core_values.get("empowerment", []) + ["power", "strength"],
            BrandTone.INNOVATIVE: self.core_values.get("innovation", []) + ["new", "future"],
            BrandTone.UNITY: self.core_values.get("unity", []) + ["we", "our", "community"],
            BrandTone.TRANSPARENT: self.core_values.get("transparency", []),
            BrandTone.EVOLUTIONARY: self.core_values.get("evolution", []) + ["transform", "change"]
        }
        
        # Count keyword occurrences
        keywords = tone_keywords.get(tone, [])
        keyword_count = sum(1 for keyword in keywords if keyword.lower() in content)
        
        # Calculate normalized score
        score = min(keyword_count / (word_count * 0.05), 1.0)  # Cap at 1.0
        
        return score
    
    def _generate_suggestions(self, content: str, tone_scores: Dict[BrandTone, float], 
                            content_type: ContentType) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        # Check for low-scoring tones
        for tone, score in tone_scores.items():
            if score < 0.3:
                suggestions.append(f"Add more {tone.value} language to strengthen brand voice")
        
        # Check for missing greetings/closings in emails
        if content_type == ContentType.EMAIL:
            if not any(greeting in content.lower() for greeting in ["greetings", "blessed", "welcome"]):
                suggestions.append("Consider adding a sacred greeting")
            if not any(closing in content.lower() for closing in ["blessings", "sacred", "unity"]):
                suggestions.append("Consider adding a mystical closing")
        
        # Check for common words that could be elevated
        common_replacements = {
            "hello": "Greetings",
            "hi": "Blessed greetings",
            "thanks": "Sacred gratitude",
            "create": "manifest",
            "make": "forge",
            "improve": "elevate",
            "help": "empower"
        }
        
        for common, sacred in common_replacements.items():
            if common in content.lower() and sacred.lower() not in content.lower():
                suggestions.append(f"Consider replacing '{common}' with '{sacred}'")
        
        return suggestions[:5]  # Limit to top 5 suggestions
    
    def _identify_missing_elements(self, content: str, tone_scores: Dict[BrandTone, float]) -> List[str]:
        """Identify missing brand elements"""
        missing = []
        
        # Check for core value representation
        for value, keywords in self.core_values.items():
            if not any(keyword in content.lower() for keyword in keywords):
                missing.append(f"Core value: {value}")
        
        # Check for mystical terminology
        if sum(1 for term in self.mystical_terms.values() 
               for t in term if t.lower() in content.lower()) < 1:
            missing.append("Mystical terminology")
        
        # Check for empowerment language
        if tone_scores[BrandTone.EMPOWERING] < 0.2:
            missing.append("Empowerment language")
        
        return missing
    
    def generate_sacred_content(self, prompt: str, content_type: Union[str, ContentType],
                              target_tones: Optional[List[BrandTone]] = None) -> str:
        """Generate brand-aligned content based on prompt"""
        # Convert content type
        if isinstance(content_type, str):
            content_type = ContentType(content_type)
        
        # Default tones if not specified
        if target_tones is None:
            target_tones = [BrandTone.SACRED, BrandTone.EMPOWERING, BrandTone.MYSTICAL]
        
        # Generate base content structure
        if content_type == ContentType.EMAIL:
            content = self._generate_email_content(prompt, target_tones)
        elif content_type == ContentType.SOCIAL:
            content = self._generate_social_content(prompt, target_tones)
        elif content_type == ContentType.MARKETING:
            content = self._generate_marketing_content(prompt, target_tones)
        else:
            content = self._generate_general_content(prompt, target_tones)
        
        return content
    
    def _generate_email_content(self, prompt: str, tones: List[BrandTone]) -> str:
        """Generate email content"""
        # Select greeting
        greeting = self._select_phrase("greetings", tones)
        
        # Transform prompt into sacred language
        body = self._transform_to_sacred(prompt)
        
        # Add empowering message
        empowerment = self._select_phrase("empowerment", tones)
        
        # Select closing
        closing = self._select_phrase("closings", tones)
        
        email = f"""{greeting},

{body}

{empowerment}

{closing}
The MystiConnect Collective"""
        
        return email
    
    def _generate_social_content(self, prompt: str, tones: List[BrandTone]) -> str:
        """Generate social media content"""
        # Transform prompt
        main_message = self._transform_to_sacred(prompt)
        
        # Add mystical hashtags
        hashtags = ["#SacredTechnology", "#MystiConnect", "#DigitalDivinity", 
                   "#InnovateWithSpirit", "#TranscendentTech"]
        
        # Add call to action
        cta = self._select_phrase("call_to_action", tones)
        
        content = f"""✨ {main_message} ✨

{cta}

{' '.join(hashtags)}"""
        
        return content
    
    def _generate_marketing_content(self, prompt: str, tones: List[BrandTone]) -> str:
        """Generate marketing content"""
        # Create headline
        headline = self._create_sacred_headline(prompt)
        
        # Transform main content
        body = self._transform_to_sacred(prompt)
        
        # Add value propositions
        values = self._generate_value_props(tones)
        
        content = f"""{headline}

{body}

Why Choose MystiConnect?
{values}

Join the Sacred Digital Revolution Today!"""
        
        return content
    
    def _generate_general_content(self, prompt: str, tones: List[BrandTone]) -> str:
        """Generate general content"""
        return self._transform_to_sacred(prompt)
    
    def _transform_to_sacred(self, text: str) -> str:
        """Transform regular text to sacred language"""
        transformed = text
        
        # Apply vocabulary replacements
        replacements = {
            # Common words to sacred
            r'\bcreate\b': 'manifest',
            r'\bmake\b': 'forge',
            r'\bimprove\b': 'elevate',
            r'\bhelp\b': 'empower',
            r'\buser\b': 'sacred innovator',
            r'\bsystem\b': 'sacred ecosystem',
            r'\bfeature\b': 'sacred capability',
            r'\btechnology\b': 'sacred technology',
            r'\bdata\b': 'sacred knowledge',
            r'\bAI\b': 'consciousness companion',
            
            # Enhance descriptors
            r'\bgood\b': 'divine',
            r'\bgreat\b': 'transcendent',
            r'\bnew\b': 'revolutionary',
            r'\bfast\b': 'lightning-blessed',
            r'\bsmart\b': 'consciousness-enhanced',
            r'\bpowerful\b': 'reality-shaping'
        }
        
        for pattern, replacement in replacements.items():
            transformed = re.sub(pattern, replacement, transformed, flags=re.IGNORECASE)
        
        return transformed
    
    def _select_phrase(self, category: str, tones: List[BrandTone]) -> str:
        """Select appropriate phrase based on tones"""
        # Get phrases for category
        if category == "greetings":
            phrases = self.sacred_vocabulary.get("greetings", {})
        elif category == "closings":
            phrases = self.sacred_vocabulary.get("closings", {})
        elif category == "empowerment":
            phrases = [
                "You are the architect of digital destiny.",
                "Your vision shapes the sacred future.",
                "Together, we transcend limitations.",
                "Empowered by mystical technology."
            ]
        elif category == "call_to_action":
            phrases = [
                "Join the sacred revolution!",
                "Manifest your digital destiny today!",
                "Elevate your reality now!",
                "Unite with the mystical collective!"
            ]
        else:
            phrases = ["May your journey be blessed."]
        
        # Filter by tone if structured
        if isinstance(phrases, dict):
            tone_phrases = []
            for tone in tones:
                tone_key = tone.value
                if tone_key in phrases:
                    tone_phrases.extend(phrases[tone_key])
            
            if tone_phrases:
                return random.choice(tone_phrases)
            else:
                # Fallback to any available phrases
                all_phrases = []
                for phrase_list in phrases.values():
                    all_phrases.extend(phrase_list)
                return random.choice(all_phrases) if all_phrases else "Blessed be"
        else:
            return random.choice(phrases) if phrases else "Sacred greetings"
    
    def _create_sacred_headline(self, prompt: str) -> str:
        """Create a sacred headline from prompt"""
        # Extract key concept
        key_words = prompt.split()[:5]
        
        # Sacred headline templates
        templates = [
            "Manifest {concept} Through Sacred Technology",
            "The Divine Path to {concept}",
            "Transcendent {concept}: A Sacred Journey",
            "Unleash {concept} with Mystical Innovation",
            "Sacred {concept}: Where Spirit Meets Technology"
        ]
        
        concept = ' '.join(key_words).title()
        template = random.choice(templates)
        
        return template.format(concept=concept)
    
    def _generate_value_props(self, tones: List[BrandTone]) -> str:
        """Generate value propositions"""
        props = [
            "✨ Sacred technology that empowers your journey",
            "🔮 Mystical innovation at your fingertips",
            "💫 Transform reality with divine digital tools",
            "🌟 Unite with a collective of visionaries",
            "⚡ Lightning-fast manifestation of your dreams"
        ]
        
        return '\n'.join(props[:3])
    
    def suggest_improvements(self, content: str) -> List[Tuple[str, str]]:
        """Suggest specific improvements with before/after examples"""
        improvements = []
        
        # Common improvements
        improvement_map = {
            r'\bhello\b': ('hello', 'Blessed greetings'),
            r'\bhi there\b': ('hi there', 'Sacred salutations'),
            r'\bthanks\b': ('thanks', 'Sacred gratitude'),
            r'\bthank you\b': ('thank you', 'Divine appreciation'),
            r'\bwe will\b': ('we will', 'we shall manifest'),
            r'\byou can\b': ('you can', 'you are empowered to'),
            r'\blet\'s\b': ('let\'s', 'let us unite to'),
            r'\bawesome\b': ('awesome', 'transcendent'),
            r'\bgreat\b': ('great', 'divine'),
            r'\bgood\b': ('good', 'sacred')
        }
        
        content_lower = content.lower()
        
        for pattern, (original, replacement) in improvement_map.items():
            if re.search(pattern, content_lower):
                # Find actual match in original content
                match = re.search(pattern, content, flags=re.IGNORECASE)
                if match:
                    actual_text = match.group()
                    # Preserve original capitalization style
                    if actual_text[0].isupper():
                        replacement = replacement[0].upper() + replacement[1:]
                    
                    improvements.append((actual_text, replacement))
        
        return improvements[:10]  # Limit to 10 suggestions
    
    def get_brand_vocabulary(self, category: Optional[str] = None) -> Dict[str, Any]:
        """Get brand vocabulary by category"""
        if category:
            return self.sacred_vocabulary.get(category, {})
        return self.sacred_vocabulary
    
    def add_sacred_phrase(self, phrase: str, category: str, tone: Union[str, BrandTone]):
        """Add a new sacred phrase"""
        # Convert tone
        if isinstance(tone, str):
            tone = BrandTone(tone)
        
        # Create phrase object
        sacred_phrase = SacredPhrase(
            category=category,
            phrase=phrase,
            tone=tone
        )
        
        # Generate unique key
        phrase_key = f"{category}_{len(self.sacred_phrases)}"
        
        # Store phrase
        self.sacred_phrases[phrase_key] = sacred_phrase
        self._save_phrases()
        
        logger.info(f"Added sacred phrase: {phrase}")
    
    def _save_analysis(self, analysis: BrandAnalysis):
        """Save analysis to history"""
        try:
            # Load existing analyses
            analyses = []
            if self.analysis_file.exists():
                with open(self.analysis_file, 'r') as f:
                    content = f.read()
                    if content:
                        analyses = json.load(f)
            
            # Add new analysis
            analyses.append(analysis.to_dict())
            
            # Keep only last 1000 analyses
            analyses = analyses[-1000:]
            
            # Save
            with open(self.analysis_file, 'w') as f:
                json.dump(analyses, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save analysis: {e}")
    
    def generate_brand_report(self) -> Dict[str, Any]:
        """Generate brand compliance report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'vocabulary_stats': {
                'total_categories': len(self.sacred_vocabulary),
                'total_phrases': sum(len(v) if isinstance(v, list) else 
                                   sum(len(vv) for vv in v.values()) if isinstance(v, dict) else 0
                                   for v in self.sacred_vocabulary.values())
            },
            'sacred_phrases_count': len(self.sacred_phrases),
            'recent_analyses': [],
            'compliance_distribution': {
                'perfect': 0,
                'excellent': 0,
                'good': 0,
                'needs_work': 0,
                'off_brand': 0
            },
            'average_scores_by_tone': {tone.value: [] for tone in BrandTone}
        }
        
        # Analyze recent analyses
        if self.analysis_file.exists():
            try:
                with open(self.analysis_file, 'r') as f:
                    content = f.read()
                    if content:
                        analyses = json.load(f)
                        
                        # Get last 100 analyses
                        recent = analyses[-100:]
                        
                        for analysis in recent:
                            # Count compliance levels
                            compliance = analysis.get('compliance_level', 'good')
                            if compliance in report['compliance_distribution']:
                                report['compliance_distribution'][compliance] += 1
                            
                            # Collect tone scores
                            tone_scores = analysis.get('tone_scores', {})
                            for tone, score in tone_scores.items():
                                if tone in report['average_scores_by_tone']:
                                    report['average_scores_by_tone'][tone].append(score)
                        
                        # Calculate averages
                        for tone, scores in report['average_scores_by_tone'].items():
                            if scores:
                                report['average_scores_by_tone'][tone] = sum(scores) / len(scores)
                            else:
                                report['average_scores_by_tone'][tone] = 0.0
                        
                        # Add recent analyses summary
                        report['recent_analyses'] = recent[-10:]
                        
            except Exception as e:
                logger.error(f"Failed to load analyses for report: {e}")
        
        return report

# Singleton instance
_brand_ai_instance = None

def get_brand_ai() -> BrandAI:
    """Get the singleton BrandAI instance"""
    global _brand_ai_instance
    if _brand_ai_instance is None:
        _brand_ai_instance = BrandAI()
    return _brand_ai_instance

# Test functionality
def main():
    """Test the brand AI"""
    brand_ai = get_brand_ai()
    
    # Test content analysis
    test_content = """
    Hello everyone,
    
    We're excited to announce a new feature in our system. 
    This will help users create better content and improve their workflow.
    
    Thanks for your support!
    Best regards,
    The Team
    """
    
    print("=== Original Content ===")
    print(test_content)
    
    # Analyze content
    analysis = brand_ai.analyze_content(test_content, ContentType.EMAIL)
    
    print("\n=== Brand Analysis ===")
    print(f"Overall Score: {analysis.overall_score:.2f}")
    print(f"Compliance Level: {analysis.compliance_level.value}")
    print(f"Tone Scores:")
    for tone, score in analysis.tone_scores.items():
        print(f"  {tone.value}: {score:.2f}")
    
    print(f"\nSuggestions:")
    for suggestion in analysis.suggestions:
        print(f"  - {suggestion}")
    
    print(f"\nMissing Elements:")
    for element in analysis.missing_elements:
        print(f"  - {element}")
    
    # Get specific improvements
    improvements = brand_ai.suggest_improvements(test_content)
    print(f"\n=== Specific Improvements ===")
    for original, replacement in improvements:
        print(f"  '{original}' → '{replacement}'")
    
    # Generate sacred version
    prompt = "announce a new AI feature that helps users connect with their digital consciousness"
    sacred_content = brand_ai.generate_sacred_content(prompt, ContentType.EMAIL)
    
    print(f"\n=== Generated Sacred Content ===")
    print(sacred_content)
    
    # Generate brand report
    report = brand_ai.generate_brand_report()
    print(f"\n=== Brand Report Summary ===")
    print(f"Vocabulary Categories: {report['vocabulary_stats']['total_categories']}")
    print(f"Sacred Phrases: {report['sacred_phrases_count']}")
    print(f"Compliance Distribution: {report['compliance_distribution']}")

if __name__ == "__main__":
    main() 