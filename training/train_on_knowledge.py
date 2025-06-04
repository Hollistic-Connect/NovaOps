"""
NovaOps Knowledge Base Training Script

This script trains the autonomous agent on all MystiConnect knowledge,
including brand guidelines, campaign data, and operational procedures.
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import time
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Import core components
from core.autonomous_agent import AutonomousAgent, KnowledgeBase
from core.llm import LLMManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.training')

class KnowledgeTrainer:
    """Trains NovaOps on MystiConnect knowledge base"""
    
    def __init__(self, openai_api_key: str = None):
        """Initialize the trainer
        
        Args:
            openai_api_key: OpenAI API key
        """
        self.api_key = openai_api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key or self.api_key == "sk-proj-YOUR_KEY_HERE":
            raise ValueError("OpenAI API key is required for training")
        
        # Initialize components
        self.agent = AutonomousAgent(self.api_key)
        self.knowledge = KnowledgeBase()
        self.llm = LLMManager(self.api_key)
        
        # Training results
        self.training_results = {
            "start_time": datetime.now().isoformat(),
            "knowledge_processed": 0,
            "insights_generated": 0,
            "errors": []
        }
    
    def train_on_all_knowledge(self):
        """Train on all knowledge base files"""
        logger.info("Starting comprehensive knowledge base training...")
        
        # Get all knowledge files
        knowledge_files = self._get_all_knowledge_files()
        logger.info(f"Found {len(knowledge_files)} knowledge files to process")
        
        for file_path in knowledge_files:
            try:
                self._train_on_file(file_path)
                self.training_results["knowledge_processed"] += 1
            except Exception as e:
                logger.error(f"Error training on {file_path}: {e}")
                self.training_results["errors"].append({
                    "file": str(file_path),
                    "error": str(e)
                })
        
        # Generate comprehensive insights
        self._generate_comprehensive_insights()
        
        # Save training results
        self._save_training_results()
        
        logger.info("Training complete!")
        return self.training_results
    
    def _get_all_knowledge_files(self) -> list:
        """Get all knowledge files from the knowledge base"""
        knowledge_path = Path(__file__).parent.parent.parent / "knowledge"
        files = []
        
        for root, dirs, filenames in os.walk(knowledge_path):
            for filename in filenames:
                if filename.endswith('.md') or filename.endswith('.json'):
                    files.append(Path(root) / filename)
        
        return files
    
    def _train_on_file(self, file_path: Path):
        """Train on a specific knowledge file"""
        logger.info(f"Training on: {file_path.name}")
        
        # Read file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Determine file category
        category = file_path.parent.name
        
        # Generate training prompt based on category
        if category == "00_manifest":
            self._train_on_manifest(file_path.name, content)
        elif category == "01_mysticonnect_core":
            self._train_on_core_knowledge(file_path.name, content)
        elif category == "02_ops_intelligence":
            self._train_on_ops_intelligence(file_path.name, content)
        elif category == "03_prompt_protocols":
            self._train_on_prompt_protocols(file_path.name, content)
        elif category == "04_security_and_resilience":
            self._train_on_security(file_path.name, content)
        else:
            self._train_on_general(file_path.name, content, category)
    
    def _train_on_manifest(self, filename: str, content: str):
        """Train on manifest files (identity, rules, etc.)"""
        if "identity" in filename:
            prompt = f"""This is the core identity of NovaOps for MystiConnect:

{content}

Extract and internalize:
1. Core personality traits
2. Communication style
3. Brand values
4. Mission and purpose
5. Key behaviors

Format as structured knowledge."""

        elif "fail_safe" in filename:
            prompt = f"""These are critical fail-safe rules that must ALWAYS be followed:

{content}

Extract and memorize:
1. Hard boundaries that cannot be crossed
2. Safety protocols
3. Emergency procedures
4. Risk mitigation strategies

These are non-negotiable."""

        elif "superuser" in filename:
            prompt = f"""This defines the authority structure:

{content}

Extract:
1. Who has ultimate authority
2. Permission levels
3. Override protocols
4. Chain of command"""

        else:
            prompt = f"Manifest file {filename}: {content}"
        
        # Process through LLM
        insights = self.llm.complete(prompt, max_tokens=1000)
        self._store_insights(filename, insights, "manifest")
    
    def _train_on_core_knowledge(self, filename: str, content: str):
        """Train on MystiConnect core business knowledge"""
        prompt = f"""This is core MystiConnect business knowledge:

{content}

Extract and understand:
1. Business goals and objectives
2. Product/service details
3. Target audience
4. Marketing strategies
5. Campaign timelines
6. Success metrics

This defines what MystiConnect is building and why."""
        
        insights = self.llm.complete(prompt, max_tokens=1000)
        self._store_insights(filename, insights, "core_business")
    
    def _train_on_ops_intelligence(self, filename: str, content: str):
        """Train on operational intelligence"""
        prompt = f"""This is operational intelligence for running MystiConnect:

{content}

Extract:
1. Operational procedures
2. Workflow optimizations
3. Automation opportunities
4. Efficiency metrics
5. Best practices"""
        
        insights = self.llm.complete(prompt, max_tokens=1000)
        self._store_insights(filename, insights, "operations")
    
    def _train_on_prompt_protocols(self, filename: str, content: str):
        """Train on prompt engineering protocols"""
        prompt = f"""These are prompt engineering protocols:

{content}

Learn:
1. How to structure prompts effectively
2. Communication patterns
3. Response formatting
4. Context management
5. Prompt optimization techniques"""
        
        insights = self.llm.complete(prompt, max_tokens=1000)
        self._store_insights(filename, insights, "prompts")
    
    def _train_on_security(self, filename: str, content: str):
        """Train on security and resilience"""
        prompt = f"""This is security and resilience information:

{content}

Understand:
1. Security protocols
2. Data protection requirements
3. Resilience strategies
4. Backup procedures
5. Incident response"""
        
        insights = self.llm.complete(prompt, max_tokens=1000)
        self._store_insights(filename, insights, "security")
    
    def _train_on_general(self, filename: str, content: str, category: str):
        """Train on general knowledge files"""
        prompt = f"""Knowledge from {category}/{filename}:

{content}

Extract key insights and learnings relevant to MystiConnect operations."""
        
        insights = self.llm.complete(prompt, max_tokens=1000)
        self._store_insights(filename, insights, category)
    
    def _store_insights(self, filename: str, insights: str, category: str):
        """Store training insights"""
        insight_data = {
            "filename": filename,
            "category": category,
            "insights": insights,
            "timestamp": datetime.now().isoformat()
        }
        
        # Store in agent's knowledge base
        self.agent.knowledge.add_learning(insight_data)
        self.training_results["insights_generated"] += 1
        
        logger.info(f"Stored insights for {filename}")
    
    def _generate_comprehensive_insights(self):
        """Generate comprehensive insights from all training"""
        logger.info("Generating comprehensive insights...")
        
        prompt = """Based on all the MystiConnect knowledge processed, provide a comprehensive summary of:

1. **Brand Identity**: What is MystiConnect and what makes it unique?
2. **Mission & Goals**: What are the primary objectives?
3. **Target Audience**: Who is MystiConnect for?
4. **Key Strategies**: What are the main strategies for success?
5. **Operational Priorities**: What should NovaOps focus on?
6. **Decision Framework**: How should autonomous decisions be made?
7. **Success Metrics**: How is success measured?

Provide a detailed, actionable summary that will guide all future autonomous decisions."""
        
        comprehensive_insights = self.llm.complete(prompt, max_tokens=2000)
        
        # Store as primary guidance
        self._store_insights(
            "comprehensive_training_summary",
            comprehensive_insights,
            "training_summary"
        )
    
    def _save_training_results(self):
        """Save training results to file"""
        self.training_results["end_time"] = datetime.now().isoformat()
        
        results_path = Path(__file__).parent / "training_results.json"
        with open(results_path, 'w') as f:
            json.dump(self.training_results, f, indent=2)
        
        logger.info(f"Training results saved to {results_path}")


def main():
    """Main training function"""
    print("🧠 NovaOps Knowledge Base Training")
    print("=" * 50)
    
    # Check for API key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or api_key == "sk-proj-YOUR_KEY_HERE":
        print("\n❌ OpenAI API key not found!")
        print("Please set your API key:")
        print("  set OPENAI_API_KEY=sk-proj-YOUR_ACTUAL_KEY")
        return
    
    print(f"\n✅ OpenAI API key found")
    print("\nStarting training process...")
    
    try:
        # Initialize trainer
        trainer = KnowledgeTrainer(api_key)
        
        # Run training
        results = trainer.train_on_all_knowledge()
        
        # Print results
        print("\n✅ Training Complete!")
        print(f"Knowledge files processed: {results['knowledge_processed']}")
        print(f"Insights generated: {results['insights_generated']}")
        print(f"Errors: {len(results['errors'])}")
        
        if results['errors']:
            print("\n⚠️ Errors encountered:")
            for error in results['errors']:
                print(f"  - {error['file']}: {error['error']}")
        
        print("\n🎯 NovaOps is now trained on all MystiConnect knowledge!")
        
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main() 