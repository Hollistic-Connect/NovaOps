"""
NovaOps Hallucination System Quick Start
Initialize and run the hallucination detection and memory integration system
"""

import asyncio
import logging
import argparse
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('novaops.hallucination_system')

async def init_hallucination_system():
    """Initialize the hallucination detection and memory integration system"""
    try:
        # Import here to ensure paths are set up
        from core.llm import get_llm_interface
        from core.memory import get_memory_manager
        from core.memory_sharing import MemorySharingSystem
        from core.hallucination_manager import get_hallucination_manager
        
        logger.info("Initializing LLM interface...")
        llm = get_llm_interface()
        
        logger.info("Initializing memory manager...")
        memory_manager = get_memory_manager(llm)
        
        logger.info("Initializing memory sharing system...")
        memory_sharing = MemorySharingSystem()
        
        logger.info("Initializing hallucination manager...")
        hallucination_manager = get_hallucination_manager(
            llm_interface=llm,
            memory_manager=memory_manager,
            memory_sharing=memory_sharing
        )
        
        logger.info("Hallucination detection system initialized successfully!")
        return hallucination_manager
    
    except Exception as e:
        logger.error(f"Error initializing hallucination system: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return None

async def detect_from_text(manager, text, context=None):
    """Detect hallucinations in provided text"""
    if not manager:
        logger.error("Hallucination manager not initialized")
        return
    
    logger.info(f"Detecting hallucinations in text: {text[:100]}...")
    
    try:
        records = await manager.detect_hallucinations(
            content=text,
            context=context
        )
        
        if records:
            logger.info(f"Detected {len(records)} hallucinations:")
            for i, record in enumerate(records):
                logger.info(f"Hallucination {i+1}:")
                logger.info(f"  Type: {record.hallucination_type.value}")
                logger.info(f"  Content: {record.content}")
                logger.info(f"  Confidence: {record.confidence.value}")
                if record.corrected_content:
                    logger.info(f"  Correction: {record.corrected_content}")
        else:
            logger.info("No hallucinations detected in the provided text")
    
    except Exception as e:
        logger.error(f"Error detecting hallucinations: {e}")

async def remediate_from_text(manager, text, context=None):
    """Remediate hallucinations in provided text"""
    if not manager:
        logger.error("Hallucination manager not initialized")
        return
    
    logger.info(f"Remediating hallucinations in text: {text[:100]}...")
    
    try:
        result = await manager.remediate_content(
            content=text,
            context=context
        )
        
        if result["has_hallucinations"]:
            logger.info(f"Detected and fixed {result['fixed_count']} hallucinations:")
            logger.info(f"Original: {result['original_content']}")
            logger.info(f"Remediated: {result['remediated_content']}")
        else:
            logger.info("No hallucinations detected in the provided text")
    
    except Exception as e:
        logger.error(f"Error remediating hallucinations: {e}")

async def interactive_mode(manager):
    """Run interactive mode for hallucination detection"""
    if not manager:
        logger.error("Hallucination manager not initialized")
        return
    
    print("\n===== NovaOps Hallucination Detection Interactive Mode =====\n")
    print("Enter text to check for hallucinations.")
    print("Commands:")
    print("  :quit - Exit interactive mode")
    print("  :stats - Show hallucination statistics")
    print("  :remediate - Toggle remediation mode (currently OFF)")
    print("\n==========================================================\n")
    
    remediate_mode = False
    
    while True:
        try:
            mode_indicator = "[REMEDIATE]" if remediate_mode else "[DETECT]"
            user_input = input(f"\n{mode_indicator} Enter text (or command): ")
            
            if user_input.lower() == ":quit":
                break
            elif user_input.lower() == ":stats":
                stats = await manager.get_hallucination_stats()
                print("\n----- Hallucination Statistics -----")
                print(f"Total records: {stats.get('total', 0)}")
                print(f"Reviewed: {stats.get('reviewed', 0)}")
                
                by_type = stats.get('by_type', {})
                if by_type:
                    print("\nBy type:")
                    for type_name, count in by_type.items():
                        print(f"  {type_name}: {count}")
                
                patterns = stats.get('patterns', {})
                if patterns and 'total' in patterns:
                    print(f"\nPattern total: {patterns['total']}")
                
                print("-----------------------------------\n")
            elif user_input.lower() == ":remediate":
                remediate_mode = not remediate_mode
                status = "ON" if remediate_mode else "OFF"
                print(f"\nRemediation mode: {status}")
            elif user_input.strip():
                # Process the input
                context_input = input("Enter context (optional, press ENTER to skip): ")
                context = context_input if context_input.strip() else None
                
                if remediate_mode:
                    await remediate_from_text(manager, user_input, context)
                else:
                    await detect_from_text(manager, user_input, context)
        
        except KeyboardInterrupt:
            print("\nExiting interactive mode...")
            break
        except Exception as e:
            logger.error(f"Error in interactive mode: {e}")
    
    print("\nExited interactive mode")

async def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="NovaOps Hallucination System")
    parser.add_argument("--detect", help="Text to detect hallucinations in")
    parser.add_argument("--remediate", help="Text to remediate hallucinations in")
    parser.add_argument("--context", help="Context for detection or remediation")
    parser.add_argument("--interactive", action="store_true", help="Run in interactive mode")
    
    args = parser.parse_args()
    
    # Initialize the hallucination system
    manager = await init_hallucination_system()
    
    if args.detect:
        await detect_from_text(manager, args.detect, args.context)
    elif args.remediate:
        await remediate_from_text(manager, args.remediate, args.context)
    elif args.interactive or not (args.detect or args.remediate):
        await interactive_mode(manager)

if __name__ == "__main__":
    # Create necessary directories
    Path("logs").mkdir(exist_ok=True)
    Path("data/hallucinations").mkdir(parents=True, exist_ok=True)
    Path("data/memory_sharing").mkdir(parents=True, exist_ok=True)
    
    # Run the async main function
    asyncio.run(main())
