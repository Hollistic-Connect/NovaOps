"""
Test script for the Knowledge Manager

This script tests the functionality of the Knowledge Manager module.
"""

import os
import sys
import logging
from pathlib import Path

# Add parent directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("knowledge_test")

# Import the Knowledge Manager
from core.knowledge_manager import KnowledgeManager

def test_knowledge_manager():
    """Test the Knowledge Manager functionality"""
    logger.info("Testing Knowledge Manager...")
    
    # Initialize the Knowledge Manager
    knowledge_manager = KnowledgeManager()
    
    # Test 1: Get all categories
    categories = knowledge_manager.get_all_categories()
    logger.info(f"Found {len(categories)} knowledge categories: {categories}")
    
    # Test 2: Get documents in each category
    for category in categories:
        documents = knowledge_manager.get_category_documents(category)
        logger.info(f"Category '{category}' has {len(documents)} documents: {documents}")
    
    # Test 3: Load a specific document
    if categories and knowledge_manager.get_category_documents(categories[0]):
        first_category = categories[0]
        first_document = knowledge_manager.get_category_documents(first_category)[0]
        document_path = f"{first_category}/{first_document}"
        
        content = knowledge_manager.get_document(document_path)
        if content:
            logger.info(f"Successfully loaded document: {document_path}")
            logger.info(f"Document preview: {content[:150]}...")
        else:
            logger.error(f"Failed to load document: {document_path}")
    
    # Test 4: Test Q&A bank
    qa_bank = knowledge_manager.get_qa_bank()
    logger.info(f"Q&A bank has {len(qa_bank)} entries")
    if qa_bank:
        logger.info(f"First Q&A: Q: {qa_bank[0].get('question', 'N/A')} A: {qa_bank[0].get('answer', 'N/A')}")
    
    # Test 5: Search for content
    search_query = "MystiConnect"
    search_results = knowledge_manager.search(search_query)
    logger.info(f"Search for '{search_query}' returned {len(search_results)} results")
    for i, result in enumerate(search_results[:3]):  # Show top 3 results
        logger.info(f"Result {i+1}: {result['path']} (Relevance: {result['relevance']})")
        logger.info(f"Preview: {result['preview']}")
    
    logger.info("Knowledge Manager testing complete")
    return True

if __name__ == "__main__":
    test_knowledge_manager() 