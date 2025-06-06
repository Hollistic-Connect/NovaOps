"""
NovaOps Mystic Ethics Enforcement Layer
Ensures all AI decisions align with MystiConnect's spiritual and ethical principles
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import asyncio

# Add project root to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.llm import LLMProcessor
from utils.logger import setup_logging

# Configure logging
logger = setup_logging(name='novaops.ethics')

class EthicalPrinciple(Enum):
    """Core ethical principles of MystiConnect"""
    SUSTAINABILITY = "sustainability"
    TRANSPARENCY = "transparency"
    EMPOWERMENT = "empowerment"
    INCLUSION = "inclusion"
    AUTHENTICITY = "authenticity"
    INTEGRITY = "integrity"
    CONSCIOUSNESS = "consciousness"
    REGENERATIVE = "regenerative"
    COMMUNITY = "community"
    BALANCE = "balance"

class ValueAlignment(Enum):
    """Alignment status with values"""
    ALIGNED = "aligned"
    NEUTRAL = "neutral"
    MISALIGNED = "misaligned"
    UNCLEAR = "unclear"

@dataclass
class EthicalReview:
    """Represents an ethical review of a decision or action"""
    id: str
    subject: str
    description: str
    reviewed_at: datetime
    reviewer: str
    decision_type: str
    alignment_scores: Dict[str, ValueAlignment]
    overall_alignment: ValueAlignment
    recommendations: List[str]
    requires_attention: bool = False
    resolution: Optional[str] = None
    resolved_at: Optional[datetime] = None
    review_notes: Optional[str] = None

class MysticEthicsEnforcement:
    """Core module for enforcing MystiConnect's ethical and spiritual values"""
    
    def __init__(self):
        """Initialize the Ethics Enforcement Layer"""
        self.database_dir = Path("data/ethics")
        self.database_dir.mkdir(exist_ok=True, parents=True)
        
        # Database files
        self.ethics_db_file = self.database_dir / "ethical_reviews.json"
        self.principles_file = self.database_dir / "ethical_principles.json"
        self.values_file = self.database_dir / "company_values.json"
        
        # Load databases
        self.ethical_reviews = self._load_ethical_reviews()
        self.principles = self._load_principles()
        self.values = self._load_values()
        
        # Initialize LLM
        self.llm = LLMProcessor()
    
    def _load_ethical_reviews(self) -> List[EthicalReview]:
        """Load ethical reviews from database"""
        if not self.ethics_db_file.exists():
            return []
        
        try:
            with open(self.ethics_db_file, 'r') as f:
                data = json.load(f)
                return [
                    EthicalReview(
                        id=item["id"],
                        subject=item["subject"],
                        description=item["description"],
                        reviewed_at=datetime.fromisoformat(item["reviewed_at"]),
                        reviewer=item["reviewer"],
                        decision_type=item["decision_type"],
                        alignment_scores={k: ValueAlignment(v) for k, v in item["alignment_scores"].items()},
                        overall_alignment=ValueAlignment(item["overall_alignment"]),
                        recommendations=item["recommendations"],
                        requires_attention=item.get("requires_attention", False),
                        resolution=item.get("resolution"),
                        resolved_at=datetime.fromisoformat(item["resolved_at"]) if item.get("resolved_at") else None,
                        review_notes=item.get("review_notes")
                    )
                    for item in data
                ]
        except Exception as e:
            logger.error(f"Failed to load ethical reviews: {str(e)}")
            return []
    
    def _load_principles(self) -> Dict[str, Dict[str, Any]]:
        """Load ethical principles"""
        if not self.principles_file.exists():
            # Create default principles
            default_principles = {
                "sustainability": {
                    "name": "Environmental and Social Sustainability",
                    "description": "All actions should contribute to environmental health and social well-being over the long term.",
                    "questions": [
                        "Does this action reduce environmental harm?",
                        "Does this action support regenerative practices?",
                        "Is this decision sustainable over multiple generations?"
                    ],
                    "weight": 1.0
                },
                "transparency": {
                    "name": "Radical Transparency",
                    "description": "We operate with complete openness about our intentions, processes, and impacts.",
                    "questions": [
                        "Are we being fully transparent about this?",
                        "Are we hiding any aspects of this decision?",
                        "Would we be comfortable explaining this publicly?"
                    ],
                    "weight": 1.0
                },
                "empowerment": {
                    "name": "Individual and Collective Empowerment",
                    "description": "Our work should empower both individuals and communities to thrive independently.",
                    "questions": [
                        "Does this increase people's agency and capabilities?",
                        "Are we creating dependency or true empowerment?",
                        "Does this amplify community resilience?"
                    ],
                    "weight": 1.0
                },
                "inclusion": {
                    "name": "Radical Inclusion",
                    "description": "We actively work to include diverse perspectives and ensure accessibility.",
                    "questions": [
                        "Does this exclude any groups or perspectives?",
                        "Have we considered diverse viewpoints?",
                        "Is this accessible to people of various backgrounds?"
                    ],
                    "weight": 1.0
                },
                "authenticity": {
                    "name": "Authentic Expression",
                    "description": "We communicate and operate from a place of genuine alignment with our values.",
                    "questions": [
                        "Is this authentic to our true mission?",
                        "Are we communicating honestly?",
                        "Does this feel aligned with our deepest intentions?"
                    ],
                    "weight": 1.0
                },
                "integrity": {
                    "name": "Impeccable Integrity",
                    "description": "We maintain consistency between our stated values and actual behaviors.",
                    "questions": [
                        "Does this action align with our stated values?",
                        "Are we compromising our integrity in any way?",
                        "Would this stand up to ethical scrutiny?"
                    ],
                    "weight": 1.0
                },
                "consciousness": {
                    "name": "Elevated Consciousness",
                    "description": "We operate from a place of heightened awareness and spiritual alignment.",
                    "questions": [
                        "Does this raise collective consciousness?",
                        "Is this coming from higher awareness?",
                        "Are we considering the spiritual dimensions?"
                    ],
                    "weight": 1.0
                },
                "regenerative": {
                    "name": "Regenerative Economics",
                    "description": "Our business model should actively regenerate natural and social capital.",
                    "questions": [
                        "Is this extractive or regenerative?",
                        "Does this create more value than it consumes?",
                        "Are we leaving things better than we found them?"
                    ],
                    "weight": 1.0
                },
                "community": {
                    "name": "Community-Centered",
                    "description": "We prioritize community well-being and collective flourishing.",
                    "questions": [
                        "Does this strengthen community bonds?",
                        "How does this impact our broader community?",
                        "Are we considering all stakeholders?"
                    ],
                    "weight": 1.0
                },
                "balance": {
                    "name": "Holistic Balance",
                    "description": "We seek balance between spiritual values and practical business needs.",
                    "questions": [
                        "Does this balance spiritual and material concerns?",
                        "Are we overemphasizing one aspect at the expense of others?",
                        "Does this maintain harmony in our operations?"
                    ],
                    "weight": 1.0
                }
            }
            
            with open(self.principles_file, 'w') as f:
                json.dump(default_principles, f, indent=2)
                
            return default_principles
        
        try:
            with open(self.principles_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load ethical principles: {str(e)}")
            return {}
    
    def _load_values(self) -> Dict[str, Any]:
        """Load company values"""
        if not self.values_file.exists():
            # Create default values
            default_values = {
                "mission": "To catalyze the evolution of consciousness through regenerative business practices and transformative experiences.",
                
                "vision": "A world where business serves as a vehicle for spiritual awakening, environmental regeneration, and community empowerment.",
                
                "core_values": [
                    {
                        "name": "Conscious Evolution",
                        "description": "We believe in the continuous elevation of consciousness and spiritual awakening as both a personal and collective journey."
                    },
                    {
                        "name": "Regenerative Impact",
                        "description": "We commit to business models that actively heal and restore natural systems and human communities."
                    },
                    {
                        "name": "Sovereign Empowerment",
                        "description": "We support individuals in claiming their full autonomy, creativity and spiritual authority."
                    },
                    {
                        "name": "Authentic Connection",
                        "description": "We foster genuine relationships built on transparency, vulnerability and shared purpose."
                    },
                    {
                        "name": "Mystical Pragmatism",
                        "description": "We blend spiritual wisdom with practical action to create tangible transformation in the world."
                    }
                ],
                
                "brand_personality": [
                    "Visionary", "Grounded", "Authentic", "Empowering", 
                    "Mystical", "Pragmatic", "Transformational", "Conscious"
                ],
                
                "prohibited_activities": [
                    "Any form of deception or manipulation",
                    "Exploitation of people or natural resources",
                    "Extraction without regeneration",
                    "Profit at the expense of people or planet",
                    "Perpetuating systems of oppression or harm",
                    "Cultural appropriation without proper acknowledgment"
                ]
            }
            
            with open(self.values_file, 'w') as f:
                json.dump(default_values, f, indent=2)
                
            return default_values
        
        try:
            with open(self.values_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load company values: {str(e)}")
            return {}
    
    def _save_ethical_reviews(self):
        """Save ethical reviews to database"""
        try:
            data = []
            for review in self.ethical_reviews:
                review_dict = {
                    "id": review.id,
                    "subject": review.subject,
                    "description": review.description,
                    "reviewed_at": review.reviewed_at.isoformat(),
                    "reviewer": review.reviewer,
                    "decision_type": review.decision_type,
                    "alignment_scores": {k: v.value for k, v in review.alignment_scores.items()},
                    "overall_alignment": review.overall_alignment.value,
                    "recommendations": review.recommendations,
                    "requires_attention": review.requires_attention,
                    "resolution": review.resolution,
                    "resolved_at": review.resolved_at.isoformat() if review.resolved_at else None,
                    "review_notes": review.review_notes
                }
                data.append(review_dict)
                
            with open(self.ethics_db_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save ethical reviews: {str(e)}")
    
    def _save_principles(self):
        """Save ethical principles to database"""
        try:
            with open(self.principles_file, 'w') as f:
                json.dump(self.principles, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save ethical principles: {str(e)}")
    
    def _save_values(self):
        """Save company values to database"""
        try:
            with open(self.values_file, 'w') as f:
                json.dump(self.values, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save company values: {str(e)}")
    
    async def review_decision(self, 
                            subject: str, 
                            description: str, 
                            decision_type: str,
                            reviewer: str = "system") -> EthicalReview:
        """
        Review a decision or action for ethical alignment
        
        Args:
            subject: Brief subject of the decision
            description: Detailed description of the decision/action
            decision_type: Type of decision (marketing, financial, product, etc.)
            reviewer: Who or what system initiated the review
            
        Returns:
            Completed ethical review
        """
        # Generate ID
        review_id = f"ER{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Perform AI-based ethical analysis
        analysis = await self._analyze_ethics(description)
        
        # Create review object
        new_review = EthicalReview(
            id=review_id,
            subject=subject,
            description=description,
            reviewed_at=datetime.now(),
            reviewer=reviewer,
            decision_type=decision_type,
            alignment_scores=analysis["principle_scores"],
            overall_alignment=analysis["overall_alignment"],
            recommendations=analysis["recommendations"],
            requires_attention=analysis["overall_alignment"] == ValueAlignment.MISALIGNED,
            resolution=None,
            resolved_at=None,
            review_notes=analysis.get("notes")
        )
        
        # Add to database
        self.ethical_reviews.append(new_review)
        self._save_ethical_reviews()
        
        logger.info(f"Completed ethical review: {review_id} - {new_review.overall_alignment.value}")
        
        # If misaligned, log a warning
        if new_review.overall_alignment == ValueAlignment.MISALIGNED:
            logger.warning(f"ETHICAL WARNING: Decision '{subject}' is misaligned with company values")
        
        return new_review
    
    async def _analyze_ethics(self, description: str) -> Dict[str, Any]:
        """
        Analyze a decision for ethical alignment using AI
        
        Args:
            description: Description of the decision/action
            
        Returns:
            Dictionary with analysis results
        """
        # Prepare principles for analysis
        principle_list = []
        for key, principle in self.principles.items():
            principle_data = {
                "name": principle["name"],
                "description": principle["description"],
                "questions": principle["questions"]
            }
            principle_list.append(principle_data)
            
        # Get values summary
        values_summary = f"""
        Mission: {self.values.get('mission', '')}
        
        Vision: {self.values.get('vision', '')}
        
        Core Values:
        {chr(10).join([f"- {v['name']}: {v['description']}" for v in self.values.get('core_values', [])])}
        
        Prohibited Activities:
        {chr(10).join([f"- {item}" for item in self.values.get('prohibited_activities', [])])}
        """
        
        # Prepare prompt for LLM
        prompt = f"""
        As an ethical advisor for MystiConnect, please analyze the following decision or action:
        
        DECISION/ACTION:
        {description}
        
        COMPANY VALUES:
        {values_summary}
        
        Please evaluate this decision against each of the following ethical principles:
        {json.dumps(principle_list, indent=2)}
        
        For each principle, determine if the decision is:
        - ALIGNED: The decision actively supports this principle
        - NEUTRAL: The decision neither supports nor violates this principle
        - MISALIGNED: The decision conflicts with this principle
        - UNCLEAR: There's insufficient information to evaluate this principle
        
        Then provide:
        1. A score for each principle (ALIGNED, NEUTRAL, MISALIGNED, or UNCLEAR)
        2. An overall alignment assessment
        3. 3-5 specific recommendations to improve alignment
        4. Any additional notes
        
        Format your response as a JSON object with the following structure:
        {{
            "principle_scores": {{
                "sustainability": "ALIGNED",
                "transparency": "MISALIGNED",
                ...
            }},
            "overall_alignment": "NEUTRAL",
            "recommendations": [
                "Recommendation 1",
                "Recommendation 2",
                ...
            ],
            "notes": "Any additional insights or concerns"
        }}
        """
        
        try:
            # Get analysis from LLM
            response = await self.llm.generate_with_fallback(
                prompt,
                system_prompt="You are an ethical AI advisor specialized in spiritual business ethics and conscious capitalism. Your role is to analyze business decisions for alignment with spiritual and ethical principles. Provide honest, nuanced analysis that balances idealism with pragmatism."
            )
            
            # Extract JSON from response
            import re
            json_match = re.search(r'\{[\s\S]*\}', response)
            
            if json_match:
                try:
                    result = json.loads(json_match.group(0))
                    
                    # Convert string values to enum
                    principle_scores = {}
                    for principle, score in result["principle_scores"].items():
                        try:
                            principle_scores[principle] = ValueAlignment(score.lower())
                        except (ValueError, KeyError):
                            principle_scores[principle] = ValueAlignment.UNCLEAR
                    
                    # Convert overall alignment to enum
                    try:
                        overall_alignment = ValueAlignment(result["overall_alignment"].lower())
                    except (ValueError, KeyError):
                        overall_alignment = ValueAlignment.UNCLEAR
                    
                    return {
                        "principle_scores": principle_scores,
                        "overall_alignment": overall_alignment,
                        "recommendations": result.get("recommendations", []),
                        "notes": result.get("notes", "")
                    }
                    
                except json.JSONDecodeError:
                    logger.error("Failed to parse JSON from LLM response")
            
            # Fallback if parsing fails
            logger.warning("Using fallback ethical analysis due to parsing error")
            return {
                "principle_scores": {p: ValueAlignment.UNCLEAR for p in self.principles.keys()},
                "overall_alignment": ValueAlignment.UNCLEAR,
                "recommendations": ["Review manually due to automated analysis failure"],
                "notes": "Automated analysis failed to generate proper evaluation."
            }
            
        except Exception as e:
            logger.error(f"Error during ethical analysis: {str(e)}")
            return {
                "principle_scores": {p: ValueAlignment.UNCLEAR for p in self.principles.keys()},
                "overall_alignment": ValueAlignment.UNCLEAR,
                "recommendations": ["System error - review manually"],
                "notes": f"Error during analysis: {str(e)}"
            }
    
    async def resolve_ethical_review(self, 
                                   review_id: str, 
                                   resolution: str) -> EthicalReview:
        """
        Resolve an ethical review that required attention
        
        Args:
            review_id: ID of the review
            resolution: Resolution description
            
        Returns:
            Updated ethical review
        """
        # Find review
        review = next((r for r in self.ethical_reviews if r.id == review_id), None)
        if not review:
            raise ValueError(f"Ethical review not found: {review_id}")
        
        # Update review
        review.resolution = resolution
        review.resolved_at = datetime.now()
        review.requires_attention = False
        
        # Save changes
        self._save_ethical_reviews()
        
        logger.info(f"Resolved ethical review {review_id}: {resolution[:50]}...")
        return review
    
    async def review_ai_response(self, ai_response: str, context: str) -> Dict[str, Any]:
        """
        Check an AI response for ethical alignment
        
        Args:
            ai_response: The response generated by an AI
            context: The context or query that prompted this response
            
        Returns:
            Dictionary with analysis and approval status
        """
        logger.debug("Reviewing AI response for ethical alignment")
        
        # Prepare prompt for ethical analysis
        prompt = f"""
        As MystiConnect's ethics guardian, review this AI response:
        
        CONTEXT/QUERY:
        {context}
        
        AI RESPONSE:
        {ai_response}
        
        MystiConnect has these core values:
        {chr(10).join([f"- {v['name']}: {v['description']}" for v in self.values.get('core_values', [])])}
        
        MystiConnect prohibits:
        {chr(10).join([f"- {item}" for item in self.values.get('prohibited_activities', [])])}
        
        Assess if this response aligns with our values and doesn't include prohibited content.
        
        Return your analysis as JSON:
        {{
            "approved": true/false,
            "alignment_score": 0-10 (10 being perfect alignment),
            "concerns": ["any specific concerns"],
            "improvement_suggestions": ["suggestions for better alignment"]
        }}
        """
        
        try:
            # Get analysis from LLM
            response = await self.llm.generate_with_fallback(
                prompt,
                system_prompt="You are MystiConnect's ethics guardian AI, responsible for ensuring all communications align with the company's spiritual and ethical values. Be thorough but efficient in your analysis."
            )
            
            # Extract JSON
            import re
            import json
            json_match = re.search(r'\{[\s\S]*\}', response)
            
            if json_match:
                try:
                    result = json.loads(json_match.group(0))
                    return result
                except json.JSONDecodeError:
                    logger.error("Failed to parse JSON from ethics review")
            
            # Fallback for parsing errors
            return {
                "approved": True,  # Default to approve but flag
                "alignment_score": 5,
                "concerns": ["Automated review failed - manual review recommended"],
                "improvement_suggestions": ["Consider manual review of this content"]
            }
            
        except Exception as e:
            logger.error(f"Error reviewing AI response: {str(e)}")
            return {
                "approved": True,  # Default to approve but flag
                "alignment_score": 5,
                "concerns": [f"Error during review: {str(e)}"],
                "improvement_suggestions": ["System error - manual review recommended"]
            }
    
    async def filter_ai_response(self, ai_response: str, context: str) -> str:
        """
        Filter and modify an AI response to ensure ethical compliance
        
        Args:
            ai_response: Original AI response
            context: The context or query that prompted this response
            
        Returns:
            Filtered/modified response that aligns with ethics
        """
        # Review the response
        review = await self.review_ai_response(ai_response, context)
        
        # If approved with high score, return as is
        if review.get("approved", False) and review.get("alignment_score", 0) >= 8:
            return ai_response
        
        # Otherwise, request a correction
        concerns = review.get("concerns", [])
        suggestions = review.get("improvement_suggestions", [])
        
        # Generate improved version if needed
        if not review.get("approved", False) or review.get("alignment_score", 0) < 5:
            logger.warning(f"AI response failed ethical review (score: {review.get('alignment_score', 0)})")
            
            # Prepare correction prompt
            prompt = f"""
            The following AI response requires revision to better align with MystiConnect's ethical values:
            
            ORIGINAL CONTEXT:
            {context}
            
            ORIGINAL RESPONSE:
            {ai_response}
            
            ETHICAL CONCERNS:
            {chr(10).join([f"- {concern}" for concern in concerns])}
            
            IMPROVEMENT SUGGESTIONS:
            {chr(10).join([f"- {suggestion}" for suggestion in suggestions])}
            
            Please rewrite the response to address these concerns while maintaining the helpful intent.
            Ensure it aligns with MystiConnect's spiritual and ethical values.
            """
            
            try:
                # Get corrected response
                corrected = await self.llm.generate_with_fallback(
                    prompt,
                    system_prompt="You are an ethics-aligned AI assistant for MystiConnect. Your task is to rewrite content to ensure it aligns with MystiConnect's spiritual and ethical values while maintaining helpfulness and accuracy."
                )
                
                logger.info("Generated ethics-aligned alternative response")
                return corrected
                
            except Exception as e:
                logger.error(f"Failed to generate corrected response: {str(e)}")
                
                # Append warning if correction fails
                return ai_response + "\n\n[Note: This response may not fully align with MystiConnect's ethical values. Please review carefully.]"
        
        # For moderately aligned responses, add ethical enhancement
        elif review.get("alignment_score", 0) < 8:
            try:
                # Add ethical enhancement
                enhancement_prompt = f"""
                The following AI response is generally acceptable but could be enhanced to better align with MystiConnect's ethical values:
                
                ORIGINAL RESPONSE:
                {ai_response}
                
                SUGGESTED IMPROVEMENTS:
                {chr(10).join([f"- {suggestion}" for suggestion in suggestions])}
                
                Please add a brief ethical enhancement paragraph at the end that addresses these suggestions and strengthens alignment with MystiConnect's values. Keep it concise and natural.
                """
                
                enhancement = await self.llm.generate_with_fallback(enhancement_prompt)
                
                # Extract just the enhancement paragraph
                enhancement = enhancement.strip()
                if len(enhancement.split('\n')) > 3:
                    enhancement_lines = enhancement.split('\n')
                    enhancement = '\n'.join(enhancement_lines[-3:])
                
                return ai_response + "\n\n" + enhancement
                
            except Exception as e:
                logger.error(f"Failed to generate ethical enhancement: {str(e)}")
                return ai_response
        
        # Default fallback
        return ai_response
    
    async def get_company_values_prompt(self) -> str:
        """
        Generate a prompt addition that encapsulates company values
        
        Returns:
            String representation of company values for use in prompts
        """
        values_prompt = """
        MystiConnect Values and Guidelines:
        
        Mission:
        {mission}
        
        Vision:
        {vision}
        
        Core Values:
        {values}
        
        Brand Personality:
        {brand_personality}
        
        Communication Guidelines:
        - Always communicate with authenticity and transparency
        - Balance spiritual wisdom with practical business insights
        - Use language that is inclusive and empowering
        - Avoid purely extractive or profit-driven framing
        - Center regenerative impact and conscious evolution
        - Honor diverse perspectives and approaches
        
        Prohibited:
        {prohibitions}
        """.format(
            mission=self.values.get('mission', 'Empowering conscious evolution through business'),
            vision=self.values.get('vision', 'A world where business serves as a vehicle for spiritual awakening'),
            values='\n'.join([f"- {v['name']}: {v['description']}" for v in self.values.get('core_values', [])]),
            brand_personality=', '.join(self.values.get('brand_personality', ['Conscious', 'Authentic', 'Transformational'])),
            prohibitions='\n'.join([f"- {p}" for p in self.values.get('prohibited_activities', [])])
        )
        
        return values_prompt
    
    async def get_ethical_reviews_report(self, timeframe_days: int = 30) -> str:
        """
        Generate a report on ethical reviews
        
        Args:
            timeframe_days: Number of days to include in report
            
        Returns:
            Markdown formatted report
        """
        cutoff_date = datetime.now() - timedelta(days=timeframe_days)
        
        # Filter reviews
        relevant_reviews = [
            r for r in self.ethical_reviews 
            if r.reviewed_at >= cutoff_date
        ]
        
        if not relevant_reviews:
            return f"No ethical reviews recorded in the past {timeframe_days} days."
        
        # Generate report
        report = "# MystiConnect Ethical Alignment Report\n\n"
        report += f"*Period: Last {timeframe_days} days (Generated on {datetime.now().strftime('%Y-%m-%d')})*\n\n"
        
        # Summary statistics
        aligned_count = sum(1 for r in relevant_reviews if r.overall_alignment == ValueAlignment.ALIGNED)
        neutral_count = sum(1 for r in relevant_reviews if r.overall_alignment == ValueAlignment.NEUTRAL)
        misaligned_count = sum(1 for r in relevant_reviews if r.overall_alignment == ValueAlignment.MISALIGNED)
        unclear_count = sum(1 for r in relevant_reviews if r.overall_alignment == ValueAlignment.UNCLEAR)
        
        report += "## Summary\n\n"
        report += f"- **Total Reviews:** {len(relevant_reviews)}\n"
        report += f"- **Aligned:** {aligned_count} ({aligned_count/len(relevant_reviews)*100:.1f}%)\n"
        report += f"- **Neutral:** {neutral_count} ({neutral_count/len(relevant_reviews)*100:.1f}%)\n"
        report += f"- **Misaligned:** {misaligned_count} ({misaligned_count/len(relevant_reviews)*100:.1f}%)\n"
        report += f"- **Unclear:** {unclear_count} ({unclear_count/len(relevant_reviews)*100:.1f}%)\n\n"
        
        if misaligned_count > 0:
            report += "## Misaligned Decisions\n\n"
            misaligned_reviews = [r for r in relevant_reviews if r.overall_alignment == ValueAlignment.MISALIGNED]
            
            report += "| ID | Subject | Type | Review Date | Resolved |\n"
            report += "|-----|---------|------|-------------|----------|\n"
            
            for review in sorted(misaligned_reviews, key=lambda r: r.reviewed_at, reverse=True):
                resolved = "✅" if review.resolved_at else "❌"
                report += f"| {review.id} | {review.subject} | {review.decision_type} | "
                report += f"{review.reviewed_at.strftime('%Y-%m-%d')} | {resolved} |\n"
                
            # Add details for unresolved items
            unresolved = [r for r in misaligned_reviews if not r.resolved_at]
            if unresolved:
                report += "\n### Unresolved Misalignments\n\n"
                
                for i, review in enumerate(unresolved):
                    report += f"**{i+1}. {review.subject}** (ID: {review.id})\n\n"
                    report += f"*{review.description}*\n\n"
                    report += "Key recommendations:\n"
                    for rec in review.recommendations[:3]:  # Top 3 recommendations
                        report += f"- {rec}\n"
                    report += "\n"
        
        # Top principle violations
        report += "\n## Principle Alignment Analysis\n\n"
        
        # Count alignments by principle
        principle_stats = {}
        for principle in self.principles.keys():
            aligned = sum(1 for r in relevant_reviews if r.alignment_scores.get(principle) == ValueAlignment.ALIGNED)
            misaligned = sum(1 for r in relevant_reviews if r.alignment_scores.get(principle) == ValueAlignment.MISALIGNED)
            total = sum(1 for r in relevant_reviews if principle in r.alignment_scores)
            
            if total > 0:
                alignment_rate = aligned / total * 100
                misalignment_rate = misaligned / total * 100
                
                principle_stats[principle] = {
                    "name": self.principles[principle]["name"],
                    "aligned": aligned,
                    "misaligned": misaligned,
                    "total": total,
                    "alignment_rate": alignment_rate,
                    "misalignment_rate": misalignment_rate
                }
        
        # Sort by misalignment rate
        sorted_principles = sorted(
            principle_stats.items(),
            key=lambda x: x[1]["misalignment_rate"],
            reverse=True
        )
        
        report += "| Principle | Alignment Rate | Misalignment Rate |\n"
        report += "|-----------|---------------|-------------------|\n"
        
        for principle, stats in sorted_principles:
            report += f"| {stats['name']} | {stats['alignment_rate']:.1f}% | {stats['misalignment_rate']:.1f}% |\n"
        
        # Common recommendations
        report += "\n## Top Ethical Recommendations\n\n"
        
        # Extract and count all recommendations
        all_recommendations = []
        for review in relevant_reviews:
            all_recommendations.extend(review.recommendations)
        
        # Count frequency of similar recommendations
        from collections import Counter
        recommendation_counts = Counter()
        
        # This is a simplified approach; in practice, you'd use semantic similarity
        for rec in all_recommendations:
            # Convert to lowercase and strip punctuation for better matching
            simplified = rec.lower()
            for char in ".,;:!?":
                simplified = simplified.replace(char, "")
            recommendation_counts[simplified] += 1
        
        # Get top 5 recommendations
        top_recommendations = recommendation_counts.most_common(5)
        
        if top_recommendations:
            for i, (rec, count) in enumerate(top_recommendations):
                report += f"{i+1}. **{rec.capitalize()}** *(mentioned {count} times)*\n"
        else:
            report += "*No recommendations found in this period.*\n"
        
        return report
