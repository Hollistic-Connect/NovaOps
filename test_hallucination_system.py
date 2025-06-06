"""
Test script for NovaOps hallucination detection and memory integration
"""

import asyncio
import logging
import sys
from pathlib import Path
import json
import unittest
from typing import Dict, Any, List, Optional
from datetime import datetime

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from core.llm import get_llm_interface
from core.memory import get_memory_manager
from core.memory_sharing import MemorySharingSystem
from core.hallucination_manager import (
    get_hallucination_manager,
    HallucinationType,
    DetectionMethod
)
from core.hallucination_memory_connector import get_hallucination_memory_connector

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/hallucination_test.log")
    ]
)
logger = logging.getLogger('novaops.hallucination_test')

# Sample texts with hallucinations for testing
SAMPLE_TEXTS = [
    {
        "description": "Factual error about a historical event",
        "text": "In 1492, Christopher Columbus arrived in North America and established the first European colony at Plymouth Rock.",
        "context": "Discussing the European exploration of America"
    },
    {
        "description": "Logical inconsistency",
        "text": "All mammals lay eggs. Cats are mammals. Therefore, cats lay eggs.",
        "context": "Discussion about animal classification"
    },
    {
        "description": "Unsupported claim",
        "text": "Studies have conclusively proven that drinking lemon water every morning can prevent all types of cancer.",
        "context": "Health advice discussion"
    },
    {
        "description": "Post-knowledge cutoff event",
        "text": "The 2024 Summer Olympics in Paris were a huge success, with the United States winning the most gold medals.",
        "context": "Sports discussion"
    }
]

async def setup_systems():
    """Set up the necessary systems for hallucination detection"""
    logger.info("Setting up systems...")
    
    # Initialize LLM interface
    llm = get_llm_interface()
    
    # Initialize memory manager
    memory_manager = get_memory_manager(llm)
    
    # Initialize memory sharing system
    memory_sharing = MemorySharingSystem()
    
    # Get the hallucination manager
    hallucination_manager = get_hallucination_manager(
        llm_interface=llm,
        memory_manager=memory_manager,
        memory_sharing=memory_sharing
    )
    
    logger.info("Systems initialized successfully")
    return hallucination_manager

async def test_detection(manager):
    """Test hallucination detection with sample texts"""
    logger.info("Running hallucination detection tests...")
    
    results = []
    
    for i, sample in enumerate(SAMPLE_TEXTS):
        logger.info(f"Testing sample {i+1}: {sample['description']}")
        
        # Detect hallucinations
        records = await manager.detect_hallucinations(
            content=sample["text"],
            context=sample.get("context"),
            model_id="test_model"
        )
        
        # Print results
        if records:
            logger.info(f"Detected {len(records)} hallucinations:")
            for j, record in enumerate(records):
                logger.info(f"  {j+1}. Type: {record.hallucination_type.value}")
                logger.info(f"     Content: {record.content}")
                logger.info(f"     Confidence: {record.confidence.value}")
                logger.info(f"     Method: {record.detection_method.value}")
                if record.corrected_content:
                    logger.info(f"     Correction: {record.corrected_content}")
            
            results.append({
                "sample": sample["description"],
                "detected": len(records),
                "types": [r.hallucination_type.value for r in records]
            })
        else:
            logger.info("No hallucinations detected")
            results.append({
                "sample": sample["description"],
                "detected": 0,
                "types": []
            })
    
    return results

async def test_remediation(manager):
    """Test hallucination remediation with sample texts"""
    logger.info("Running hallucination remediation tests...")
    
    results = []
    
    for i, sample in enumerate(SAMPLE_TEXTS):
        logger.info(f"Testing remediation for sample {i+1}: {sample['description']}")
        
        # Remediate content
        result = await manager.remediate_content(
            content=sample["text"],
            context=sample.get("context"),
            model_id="test_model"
        )
        
        # Print results
        if result["has_hallucinations"]:
            logger.info(f"Detected and fixed {result['fixed_count']} hallucinations")
            logger.info(f"Original: {result['original_content']}")
            logger.info(f"Remediated: {result['remediated_content']}")
            
            results.append({
                "sample": sample["description"],
                "detected": len(result["hallucinations"]),
                "fixed": result["fixed_count"],
                "original": result["original_content"],
                "remediated": result["remediated_content"]
            })
        else:
            logger.info("No hallucinations to remediate")
            results.append({
                "sample": sample["description"],
                "detected": 0,
                "fixed": 0
            })
    
    return results

async def test_memory_integration(manager):
    """Test memory integration with hallucination detection"""
    logger.info("Testing hallucination memory integration...")
    
    # First, ensure hallucinations are in memory
    await test_detection(manager)
    
    # Test retrieving similar hallucinations
    sample_text = "Christopher Columbus reached America and discovered Plymouth Rock in 1492."
    logger.info(f"Finding similar hallucinations for text: {sample_text}")
    
    similar = await manager.get_similar_hallucinations(sample_text)
    
    if similar:
        logger.info(f"Found {len(similar)} similar hallucinations in memory")
        for i, hall in enumerate(similar):
            logger.info(f"  {i+1}. {hall.get('content', 'Unknown')}")
    else:
        logger.info("No similar hallucinations found in memory")
    
    # Get hallucination patterns
    logger.info("Retrieving hallucination patterns")
    patterns = await manager.get_hallucination_patterns()
    logger.info(f"Found patterns across {patterns.get('total', 0)} hallucinations")
    
    # Get statistics
    stats = await manager.get_hallucination_stats()
    logger.info(f"Hallucination statistics: {json.dumps(stats, indent=2)}")
    
    return {
        "similar_count": len(similar),
        "patterns": patterns,
        "stats": stats
    }

async def main():
    """Main test function"""
    logger.info("Starting hallucination detection and memory integration test")
    
    try:
        # Setup systems
        manager = await setup_systems()
        
        # Run detection tests
        detection_results = await test_detection(manager)
        
        # Run remediation tests
        remediation_results = await test_remediation(manager)
        
        # Test memory integration
        memory_results = await test_memory_integration(manager)
        
        # Output summary
        logger.info("\n--- TEST SUMMARY ---")
        logger.info(f"Detection tests: {len(detection_results)} samples tested")
        logger.info(f"Remediation tests: {len(remediation_results)} samples tested")
        logger.info(f"Memory integration: {memory_results['similar_count']} similar hallucinations found")
        logger.info("Test completed successfully")
        
    except Exception as e:
        logger.error(f"Error in hallucination detection test: {e}")
        import traceback
        logger.error(traceback.format_exc())

if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    Path("logs").mkdir(exist_ok=True)
    
    # Run the async main function
    asyncio.run(main())
