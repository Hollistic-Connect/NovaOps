"""
NovaOps Database Module

This module provides database connectivity and operations for NovaOps.
"""

import os
import json
import logging
import asyncio
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

class Database:
    """NovaOps database manager"""
    
    def __init__(self):
        """Initialize database connection"""
        self.db_dir = Path("data")
        self.db_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize collections
        self.collections = {
            'audit_logs': self.db_dir / 'audit_logs.json',
            'system_state': self.db_dir / 'system_state.json',
            'tasks': self.db_dir / 'tasks.json',
            'memory': self.db_dir / 'memory.json'
        }
        
        # Create collection files if they don't exist
        for file_path in self.collections.values():
            if not file_path.exists():
                with open(file_path, 'w') as f:
                    json.dump([], f)
    
    async def insert(self, collection: str, document: Dict[str, Any]) -> str:
        """Insert a document into a collection"""
        if collection not in self.collections:
            raise ValueError(f"Collection {collection} does not exist")
        
        # Add metadata
        document['_id'] = f"{collection}_{datetime.now().timestamp()}"
        document['created_at'] = datetime.now().isoformat()
        document['updated_at'] = document['created_at']
        
        # Read existing documents
        try:
            with open(self.collections[collection], 'r') as f:
                documents = json.load(f)
        except json.JSONDecodeError:
            documents = []
        
        # Add new document
        documents.append(document)
        
        # Write back to file
        with open(self.collections[collection], 'w') as f:
            json.dump(documents, f, indent=2)
        
        return document['_id']
    
    async def find(self, collection: str, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find documents in a collection matching query"""
        if collection not in self.collections:
            raise ValueError(f"Collection {collection} does not exist")
        
        # Read documents
        with open(self.collections[collection], 'r') as f:
            documents = json.load(f)
        
        # Filter documents
        results = []
        for doc in documents:
            matches = True
            for key, value in query.items():
                if key not in doc or doc[key] != value:
                    matches = False
                    break
            if matches:
                results.append(doc)
        
        return results
    
    async def update(self, collection: str, query: Dict[str, Any], update: Dict[str, Any]) -> int:
        """Update documents in a collection matching query"""
        if collection not in self.collections:
            raise ValueError(f"Collection {collection} does not exist")
        
        # Read documents
        with open(self.collections[collection], 'r') as f:
            documents = json.load(f)
        
        # Update matching documents
        updated_count = 0
        for doc in documents:
            matches = True
            for key, value in query.items():
                if key not in doc or doc[key] != value:
                    matches = False
                    break
            
            if matches:
                doc.update(update)
                doc['updated_at'] = datetime.now().isoformat()
                updated_count += 1
        
        # Write back to file
        with open(self.collections[collection], 'w') as f:
            json.dump(documents, f, indent=2)
        
        return updated_count
    
    async def delete(self, collection: str, query: Dict[str, Any]) -> int:
        """Delete documents in a collection matching query"""
        if collection not in self.collections:
            raise ValueError(f"Collection {collection} does not exist")
        
        # Read documents
        with open(self.collections[collection], 'r') as f:
            documents = json.load(f)
        
        # Filter out matching documents
        original_count = len(documents)
        documents = [
            doc for doc in documents
            if not all(
                key in doc and doc[key] == value
                for key, value in query.items()
            )
        ]
        
        # Write back to file
        with open(self.collections[collection], 'w') as f:
            json.dump(documents, f, indent=2)
        
        return original_count - len(documents)

# Global database instance
_database = None

def get_database() -> Database:
    """Get the database instance"""
    global _database
    if not _database:
        _database = Database()
    return _database 