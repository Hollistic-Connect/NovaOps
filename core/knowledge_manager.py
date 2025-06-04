"""
NovaOps Knowledge Manager

This module provides access to the NovaOps knowledge base documents.
It loads, indexes, and provides methods to retrieve knowledge content.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

# Configure logging
logger = logging.getLogger('novaops.core.knowledge')

class KnowledgeManager:
    """Manages access to NovaOps knowledge base"""
    
    def __init__(self, knowledge_dir: str = None):
        """Initialize the knowledge manager
        
        Args:
            knowledge_dir: Path to knowledge directory (defaults to ../knowledge)
        """
        # Set knowledge directory
        if knowledge_dir:
            self.knowledge_dir = Path(knowledge_dir)
        else:
            self.knowledge_dir = Path(__file__).parent.parent / "knowledge"
        
        logger.info(f"Initializing knowledge manager with directory: {self.knowledge_dir}")
        
        # Load knowledge base
        self.knowledge = self._load_all_knowledge()
        
    def _load_all_knowledge(self) -> Dict[str, Dict[str, Any]]:
        """Load all knowledge files from the structured folders"""
        knowledge_base = {}
        
        # Ensure the knowledge directory exists
        if not self.knowledge_dir.exists():
            logger.error(f"Knowledge directory not found: {self.knowledge_dir}")
            return knowledge_base
        
        # Load Q&A bank if it exists
        qa_path = self.knowledge_dir / "q_and_a_bank.json"
        if qa_path.exists():
            try:
                with open(qa_path, "r", encoding="utf-8") as f:
                    knowledge_base["q_and_a_bank"] = json.load(f)
                logger.info(f"Loaded Q&A bank: {qa_path}")
            except Exception as e:
                logger.error(f"Error loading Q&A bank: {str(e)}")
        
        # Load all markdown files from subdirectories
        for category_dir in self.knowledge_dir.glob("**/"):
            if category_dir == self.knowledge_dir:
                continue  # Skip the root directory
            
            category_name = category_dir.name
            if not category_name.startswith("_"):  # Skip directories starting with _
                knowledge_base[category_name] = {}
                
                # Load all markdown files in this category
                for file_path in category_dir.glob("*.md"):
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            content = f.read()
                            file_name = file_path.stem
                            knowledge_base[category_name][file_name] = {
                                "content": content,
                                "path": str(file_path),
                                "last_modified": file_path.stat().st_mtime
                            }
                        logger.info(f"Loaded knowledge file: {category_name}/{file_name}")
                    except Exception as e:
                        logger.error(f"Error loading {file_path}: {str(e)}")
        
        logger.info(f"Loaded {sum(len(cat) for cat in knowledge_base.values() if isinstance(cat, dict))} knowledge documents")
        return knowledge_base
    
    def get_document(self, path: str) -> Optional[str]:
        """Get a specific knowledge document by path
        
        Args:
            path: Path to document (format: "category/document_name")
                  Example: "00_manifest/novaops_identity"
                  
        Returns:
            Document content as string or None if not found
        """
        parts = path.split("/")
        if len(parts) != 2:
            logger.error(f"Invalid document path: {path}. Format should be 'category/document_name'")
            return None
        
        category, document = parts
        
        # Remove file extension if provided
        document = document.split(".")[0]
        
        try:
            return self.knowledge[category][document]["content"]
        except KeyError:
            logger.error(f"Document not found: {path}")
            return None
    
    def get_document_metadata(self, path: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific knowledge document
        
        Args:
            path: Path to document (format: "category/document_name")
            
        Returns:
            Document metadata or None if not found
        """
        parts = path.split("/")
        if len(parts) != 2:
            logger.error(f"Invalid document path: {path}")
            return None
        
        category, document = parts
        
        # Remove file extension if provided
        document = document.split(".")[0]
        
        try:
            return self.knowledge[category][document]
        except KeyError:
            logger.error(f"Document not found: {path}")
            return None
    
    def search(self, query: str) -> List[Dict[str, Any]]:
        """Search across all knowledge documents
        
        Args:
            query: Search query string
            
        Returns:
            List of matching documents with relevance scores
        """
        # Simple keyword search implementation
        # In production, this would use embeddings and semantic search
        query = query.lower()
        results = []
        
        # Search through all documents
        for category, documents in self.knowledge.items():
            if isinstance(documents, dict):  # Skip non-dict entries like q_and_a_bank
                for doc_name, doc_data in documents.items():
                    content = doc_data.get("content", "").lower()
                    
                    # Calculate simple relevance score based on keyword occurrences
                    relevance = content.count(query)
                    if relevance > 0:
                        results.append({
                            "path": f"{category}/{doc_name}",
                            "relevance": relevance,
                            "preview": content[max(0, content.find(query) - 50):content.find(query) + len(query) + 50]
                        })
        
        # Sort by relevance
        results.sort(key=lambda x: x["relevance"], reverse=True)
        return results
    
    def get_all_categories(self) -> List[str]:
        """Get all available knowledge categories
        
        Returns:
            List of category names
        """
        return [cat for cat in self.knowledge.keys() if isinstance(self.knowledge[cat], dict)]
    
    def get_category_documents(self, category: str) -> List[str]:
        """Get all documents in a category
        
        Args:
            category: Category name
            
        Returns:
            List of document names in the category
        """
        if category in self.knowledge and isinstance(self.knowledge[category], dict):
            return list(self.knowledge[category].keys())
        return []
    
    def get_qa_bank(self) -> List[Dict[str, str]]:
        """Get the Q&A bank
        
        Returns:
            List of Q&A entries
        """
        return self.knowledge.get("q_and_a_bank", [])

# Create a global knowledge manager instance
_knowledge_manager = KnowledgeManager()

def get_document(path: str) -> Optional[str]:
    """Get a document using the global knowledge manager"""
    return _knowledge_manager.get_document(path)

def search(query: str) -> List[Dict[str, Any]]:
    """Search using the global knowledge manager"""
    return _knowledge_manager.search(query)

def get_qa_bank() -> List[Dict[str, str]]:
    """Get the Q&A bank using the global knowledge manager"""
    return _knowledge_manager.get_qa_bank() 