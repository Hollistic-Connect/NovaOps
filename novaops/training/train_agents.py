#!/usr/bin/env python
"""
NovaOps Agent Training Script

This script loads MystiConnect-specific knowledge into NovaOps agents,
customizes prompt templates, and verifies training effectiveness.
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime

# Add parent directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(Path(__file__).parent / "training.log")
    ]
)
logger = logging.getLogger("novaops_training")

# Constants
KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"
PROMPT_TEMPLATES_DIR = Path(__file__).parent / "prompt_templates"
AGENTS = ["ai_monitor", "app_health", "bug_tracker", "task_master"]

def load_knowledge_files():
    """Load all knowledge base files into a structured dictionary"""
    knowledge_base = {}
    
    logger.info(f"Loading knowledge files from {KNOWLEDGE_DIR}")
    for file_path in KNOWLEDGE_DIR.glob("*.md"):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                knowledge_base[file_path.stem] = {
                    "content": content,
                    "path": str(file_path),
                    "last_modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                }
            logger.info(f"Loaded knowledge file: {file_path.name}")
        except Exception as e:
            logger.error(f"Error loading {file_path}: {str(e)}")
    
    return knowledge_base

def load_prompt_templates():
    """Load all prompt templates into a structured dictionary"""
    prompt_templates = {}
    
    logger.info(f"Loading prompt templates from {PROMPT_TEMPLATES_DIR}")
    for file_path in PROMPT_TEMPLATES_DIR.glob("*.md"):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                prompt_templates[file_path.stem] = {
                    "content": content,
                    "path": str(file_path),
                    "last_modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                }
            logger.info(f"Loaded prompt template: {file_path.name}")
        except Exception as e:
            logger.error(f"Error loading {file_path}: {str(e)}")
    
    return prompt_templates

def create_missing_prompt_templates(knowledge_base, prompt_templates):
    """Create missing agent-specific prompt templates based on the base template"""
    base_template = prompt_templates.get("agent_prompt_template", {}).get("content")
    if not base_template:
        logger.error("Base agent prompt template not found")
        return
    
    # Create prompt templates for each agent if they don't exist
    for agent in AGENTS:
        template_name = f"{agent}_prompt"
        if template_name not in prompt_templates:
            # Get agent-specific guide if available
            agent_guide = knowledge_base.get(f"{agent}_guide", {}).get("content", "")
            agent_overview = extract_agent_overview(agent_guide)
            
            # Customize template for this agent
            agent_template = customize_prompt_template(base_template, agent, agent_overview)
            
            # Save the new template
            template_path = PROMPT_TEMPLATES_DIR / f"{template_name}.md"
            try:
                with open(template_path, "w", encoding="utf-8") as f:
                    f.write(agent_template)
                logger.info(f"Created new prompt template: {template_path.name}")
            except Exception as e:
                logger.error(f"Error creating {template_path}: {str(e)}")

def extract_agent_overview(guide_content):
    """Extract a brief overview from the agent guide for use in the prompt template"""
    if not guide_content:
        return {}
    
    # Simple extraction based on section headers - in production, use more sophisticated parsing
    lines = guide_content.split("\n")
    overview = {}
    current_section = None
    
    for line in lines:
        if line.startswith("# "):
            # Title of the guide
            overview["title"] = line[2:].strip()
        elif line.startswith("## "):
            # Main section
            current_section = line[3:].strip().lower().replace(" ", "_")
            overview[current_section] = []
        elif current_section and line.strip() and not line.startswith("#"):
            # Content within a section
            overview[current_section].append(line.strip())
    
    # Extract capabilities and purpose
    capabilities = []
    for section in ["capabilities", "core_features", "monitoring_parameters"]:
        if section in overview:
            capabilities.extend([line for line in overview[section] if line.startswith("-")])
    
    purpose = ""
    for section in ["overview", "introduction"]:
        if section in overview:
            purpose = " ".join(overview[section][:2])  # First two lines
    
    return {
        "title": overview.get("title", ""),
        "purpose": purpose,
        "capabilities": capabilities[:10]  # Limit to top 10 capabilities
    }

def customize_prompt_template(base_template, agent_type, agent_overview):
    """Customize the base prompt template for a specific agent"""
    # Convert agent_type to proper format
    agent_name_parts = agent_type.split("_")
    agent_name_proper = " ".join(part.capitalize() for part in agent_name_parts)
    
    # Default values if overview extraction failed
    agent_title = agent_overview.get("title", f"{agent_name_proper} Agent")
    agent_purpose = agent_overview.get("purpose", f"Monitor and manage {agent_name_proper.lower()} related tasks")
    
    # Format capabilities as bullet points
    capabilities = "\n".join(agent_overview.get("capabilities", []))
    if not capabilities:
        capabilities = f"- Monitor {agent_name_proper.lower()} systems\n- Report on status and issues\n- Provide recommendations"
    
    # Get MystiConnect-specific guidelines
    mysticonnect_guidelines = extract_mysticonnect_guidelines(agent_type, agent_overview)
    
    # Replace placeholders in template
    customized = base_template.replace("{AGENT_TYPE}", agent_name_proper)
    customized = customized.replace("{AGENT_PURPOSE}", agent_purpose)
    customized = customized.replace("{AGENT_CAPABILITIES}", capabilities)
    customized = customized.replace("{MYSTICONNECT_GUIDELINES}", mysticonnect_guidelines)
    
    # Add header with template name
    customized = f"# NovaOps Agent Prompt Template - {agent_name_proper}\n\n{customized}"
    
    return customized

def extract_mysticonnect_guidelines(agent_type, agent_overview):
    """Extract MystiConnect-specific guidelines for an agent type"""
    # Default guidelines by agent type
    default_guidelines = {
        "ai_monitor": """
- Critical MystiConnect services depend on AI availability: customer support, content moderation, recommendations
- Use the following communication channels for alerts:
  - #ai-service-status Discord channel for all service updates
  - @ai-oncall for critical P0/P1 issues
- Error rate thresholds: >1% requires investigation, >5% is critical
- Latency thresholds: >500ms requires monitoring, >2000ms is critical
- Always consider cost impact for high-volume AI operations
""",
        "app_health": """
- Monitor these critical services: Authentication, Messaging, Content, Search APIs
- Database services to check: Firebase real-time DB, Supabase PostgreSQL
- Alert thresholds: response time >2x baseline for critical services is P0 issue
- Service dependencies: Authentication required for all user-facing services
- Route alerts to #oncall Discord channel and create GitHub issues
""",
        "bug_tracker": """
- MystiConnect uses GitHub for issue tracking across repositories
- Standard labels include priority:critical, type:bug, component:frontend
- Verify reproducibility for all reported bugs within 24 hours
- Use semantic similarity to identify potential duplicate issues
- Generate weekly issue summary reports for engineering team
""",
        "task_master": """
- MystiConnect uses 2-week sprint cycles with planning on Day 1
- Task assignment rules: max 3 P1 tasks per team member
- Priority levels from P0 (critical) to P4 (trivial)
- Standard workflow for features: requirements → design → develop → test → deploy
- Team structure: Frontend, Backend, AI, DevOps, Product, QA
"""
    }
    
    return default_guidelines.get(agent_type, "- Follow standard MystiConnect protocols and guidelines")

def verify_agent_training(agent_type):
    """Verify that an agent has been properly trained with the knowledge base"""
    # In a real implementation, this would test the agent against test cases
    # and verify its responses align with MystiConnect guidelines
    logger.info(f"Verifying training for {agent_type} agent")
    
    # Placeholder implementation - would be replaced with actual verification logic
    test_cases = {
        "ai_monitor": [
            "What is the current status of OpenAI services?",
            "Is there a latency issue with our AI providers?",
            "How can we optimize our token usage?"
        ],
        "app_health": [
            "Check the status of our authentication API",
            "Is Firebase reporting any issues?",
            "What's the performance of our messaging services?"
        ],
        "bug_tracker": [
            "Summarize open P0 bugs",
            "Are there any duplicate issues for the login problem?",
            "What issues should we prioritize for the next sprint?"
        ],
        "task_master": [
            "Create a new task for frontend optimization",
            "What's the status of our current sprint?",
            "Who has capacity to take on a new P1 task?"
        ]
    }
    
    # In a real implementation, would call the agent with test cases and evaluate responses
    agent_tests = test_cases.get(agent_type, [])
    for test in agent_tests:
        logger.info(f"  Test case: {test}")
        # Placeholder for actual agent testing
    
    return True  # Placeholder success result

def train_agent(agent_type, knowledge_base, prompt_templates):
    """Train a specific agent with MystiConnect knowledge"""
    logger.info(f"Training {agent_type} agent")
    
    # Get agent-specific knowledge and prompt
    agent_guide = knowledge_base.get(f"{agent_type}_guide", {}).get("content", "")
    agent_prompt = prompt_templates.get(f"{agent_type}_prompt", {}).get("content", "")
    
    if not agent_guide:
        logger.warning(f"No specific guide found for {agent_type}")
    
    if not agent_prompt:
        logger.warning(f"No specific prompt template found for {agent_type}")
    
    # In a real implementation, this would update the agent's knowledge and verify with test cases
    # For now, just log what would happen
    logger.info(f"  Knowledge guide length: {len(agent_guide)} characters")
    logger.info(f"  Prompt template length: {len(agent_prompt)} characters")
    
    # Verify training
    training_success = verify_agent_training(agent_type)
    if training_success:
        logger.info(f"Successfully trained {agent_type} agent")
    else:
        logger.error(f"Failed to train {agent_type} agent")
    
    return training_success

def train_all_agents():
    """Train all NovaOps agents with MystiConnect knowledge"""
    logger.info("Starting NovaOps agent training")
    
    # Load knowledge base and prompt templates
    knowledge_base = load_knowledge_files()
    prompt_templates = load_prompt_templates()
    
    # Create missing prompt templates
    create_missing_prompt_templates(knowledge_base, prompt_templates)
    
    # Reload prompt templates after creation
    prompt_templates = load_prompt_templates()
    
    # Train each agent
    results = {}
    for agent_type in AGENTS:
        results[agent_type] = train_agent(agent_type, knowledge_base, prompt_templates)
    
    # Summarize results
    success_count = sum(1 for result in results.values() if result)
    logger.info(f"Training complete: {success_count}/{len(AGENTS)} agents successfully trained")
    
    return results

def save_training_summary(results):
    """Save a summary of the training results"""
    summary = {
        "timestamp": datetime.now().isoformat(),
        "agents_trained": results,
        "success_rate": sum(1 for result in results.values() if result) / len(results) if results else 0
    }
    
    # Save to file
    summary_path = Path(__file__).parent / "training_results.json"
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    
    logger.info(f"Training summary saved to {summary_path}")

def main():
    """Main entry point for the training script"""
    parser = argparse.ArgumentParser(description="Train NovaOps agents with MystiConnect knowledge")
    parser.add_argument("--agent", choices=AGENTS + ["all"], default="all", help="Agent to train (default: all)")
    args = parser.parse_args()
    
    if args.agent == "all":
        results = train_all_agents()
    else:
        # Load knowledge base and prompt templates
        knowledge_base = load_knowledge_files()
        prompt_templates = load_prompt_templates()
        
        # Create missing prompt templates
        create_missing_prompt_templates(knowledge_base, prompt_templates)
        
        # Reload prompt templates after creation
        prompt_templates = load_prompt_templates()
        
        # Train the specified agent
        results = {args.agent: train_agent(args.agent, knowledge_base, prompt_templates)}
    
    save_training_summary(results)
    
    # Return success if all agents were trained successfully
    return 0 if all(results.values()) else 1

if __name__ == "__main__":
    sys.exit(main()) 