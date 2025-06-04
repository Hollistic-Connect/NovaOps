"""
Legal Document Manager Agent for NovaOps

Manages legal documents including operating agreements, NDAs, contracts,
vesting agreements, and licensing paperwork with version control.
"""

import os
import json
import logging
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import shutil

logger = logging.getLogger('novaops.agents.legal_document_manager')

class Agent:
    """Legal Document Manager Agent"""
    
    def __init__(self):
        """Initialize the Legal Document Manager"""
        self.name = "legal_document_manager"
        self.documents_dir = Path("legal_documents")
        self.metadata_file = Path("memory/legal_documents_metadata.json")
        self.access_log_file = Path("memory/legal_access_log.json")
        
        # Create directories
        self.documents_dir.mkdir(exist_ok=True)
        
        # Document categories
        self.categories = {
            "operating_agreements": "Operating Agreements",
            "ndas": "Non-Disclosure Agreements",
            "ip_contracts": "IP Contracts",
            "vesting_agreements": "Employee/Founder Vesting Agreements",
            "licensing": "Licensing Paperwork",
            "compliance": "Compliance Documents",
            "tax": "Tax Documents",
            "other": "Other Legal Documents"
        }
        
        # Create category directories
        for category in self.categories:
            (self.documents_dir / category).mkdir(exist_ok=True)
        
        # Load metadata
        self.metadata = self._load_metadata()
        self.access_log = self._load_access_log()
        
        logger.info("Legal Document Manager initialized")
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load document metadata"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_metadata(self):
        """Save document metadata"""
        self.metadata_file.parent.mkdir(exist_ok=True)
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def _load_access_log(self) -> List[Dict[str, Any]]:
        """Load access log"""
        if self.access_log_file.exists():
            with open(self.access_log_file, 'r') as f:
                return json.load(f)
        return []
    
    def _save_access_log(self):
        """Save access log"""
        with open(self.access_log_file, 'w') as f:
            json.dump(self.access_log, f, indent=2)
    
    def _generate_document_id(self, filename: str) -> str:
        """Generate unique document ID"""
        return hashlib.md5(f"{filename}{datetime.now()}".encode()).hexdigest()[:12]
    
    def _get_file_hash(self, filepath: Path) -> str:
        """Calculate file hash for version control"""
        with open(filepath, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    
    def process(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process legal document commands"""
        command = command.lower().strip()
        
        if "add" in command and "document" in command:
            return self.add_document(context)
        
        if "list" in command and "document" in command:
            return self.list_documents(context)
        
        if "get" in command or "retrieve" in command:
            return self.get_document(context)
        
        if "update" in command:
            return self.update_document(context)
        
        if "search" in command:
            return self.search_documents(context)
        
        if "access" in command and "log" in command:
            return self.get_access_log(context)
        
        if "version" in command:
            return self.get_document_versions(context)
        
        return {
            "status": "success",
            "message": "Legal Document Manager ready. Commands: add document, list documents, get document, update document, search documents, access log"
        }
    
    def add_document(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new legal document"""
        if not context or "filename" not in context:
            return {"status": "error", "message": "Filename required"}
        
        filename = context["filename"]
        category = context.get("category", "other")
        description = context.get("description", "")
        entity = context.get("entity", "")
        tags = context.get("tags", [])
        
        if category not in self.categories:
            return {"status": "error", "message": f"Invalid category. Must be one of: {list(self.categories.keys())}"}
        
        # Generate document ID
        doc_id = self._generate_document_id(filename)
        
        # Create document metadata
        doc_metadata = {
            "id": doc_id,
            "filename": filename,
            "category": category,
            "description": description,
            "entity": entity,
            "tags": tags,
            "versions": [],
            "created_at": datetime.now().isoformat(),
            "created_by": context.get("user", "system"),
            "last_modified": datetime.now().isoformat(),
            "access_level": context.get("access_level", "restricted")
        }
        
        # Store metadata
        self.metadata[doc_id] = doc_metadata
        self._save_metadata()
        
        # Log access
        self._log_access("add", doc_id, context.get("user", "system"))
        
        return {
            "status": "success",
            "message": f"Document '{filename}' added successfully",
            "document_id": doc_id,
            "category": category,
            "storage_path": f"{category}/{doc_id}/"
        }
    
    def update_document(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing document (creates new version)"""
        if not context or "document_id" not in context:
            return {"status": "error", "message": "Document ID required"}
        
        doc_id = context["document_id"]
        if doc_id not in self.metadata:
            return {"status": "error", "message": "Document not found"}
        
        doc = self.metadata[doc_id]
        
        # Create version entry
        version = {
            "version_number": len(doc["versions"]) + 1,
            "timestamp": datetime.now().isoformat(),
            "updated_by": context.get("user", "system"),
            "changes": context.get("changes", ""),
            "file_hash": context.get("file_hash", "")
        }
        
        # Add version
        doc["versions"].append(version)
        doc["last_modified"] = datetime.now().isoformat()
        
        # Update other fields if provided
        if "description" in context:
            doc["description"] = context["description"]
        if "tags" in context:
            doc["tags"] = context["tags"]
        
        self._save_metadata()
        
        # Log access
        self._log_access("update", doc_id, context.get("user", "system"))
        
        return {
            "status": "success",
            "message": f"Document updated to version {version['version_number']}",
            "document_id": doc_id,
            "version": version
        }
    
    def list_documents(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """List documents with optional filtering"""
        category = context.get("category") if context else None
        entity = context.get("entity") if context else None
        tags = context.get("tags", []) if context else []
        
        documents = []
        for doc_id, doc in self.metadata.items():
            # Apply filters
            if category and doc["category"] != category:
                continue
            if entity and doc["entity"] != entity:
                continue
            if tags and not any(tag in doc["tags"] for tag in tags):
                continue
            
            documents.append({
                "id": doc_id,
                "filename": doc["filename"],
                "category": self.categories[doc["category"]],
                "entity": doc["entity"],
                "description": doc["description"],
                "last_modified": doc["last_modified"],
                "versions": len(doc["versions"])
            })
        
        return {
            "status": "success",
            "documents": documents,
            "total": len(documents),
            "filters_applied": {
                "category": category,
                "entity": entity,
                "tags": tags
            }
        }
    
    def get_document(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get document details"""
        if not context or "document_id" not in context:
            return {"status": "error", "message": "Document ID required"}
        
        doc_id = context["document_id"]
        user = context.get("user", "system")
        
        if doc_id not in self.metadata:
            return {"status": "error", "message": "Document not found"}
        
        doc = self.metadata[doc_id]
        
        # Check access permissions
        if not self._check_access(doc, user):
            self._log_access("denied", doc_id, user)
            return {"status": "error", "message": "Access denied"}
        
        # Log access
        self._log_access("view", doc_id, user)
        
        return {
            "status": "success",
            "document": doc,
            "storage_path": f"{doc['category']}/{doc_id}/"
        }
    
    def search_documents(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Search documents by keyword"""
        if not context or "query" not in context:
            return {"status": "error", "message": "Search query required"}
        
        query = context["query"].lower()
        results = []
        
        for doc_id, doc in self.metadata.items():
            # Search in filename, description, tags, and entity
            searchable = f"{doc['filename']} {doc['description']} {' '.join(doc['tags'])} {doc['entity']}".lower()
            
            if query in searchable:
                results.append({
                    "id": doc_id,
                    "filename": doc["filename"],
                    "category": self.categories[doc["category"]],
                    "entity": doc["entity"],
                    "description": doc["description"],
                    "relevance": searchable.count(query)
                })
        
        # Sort by relevance
        results.sort(key=lambda x: x["relevance"], reverse=True)
        
        return {
            "status": "success",
            "query": query,
            "results": results,
            "total": len(results)
        }
    
    def get_document_versions(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get version history for a document"""
        if not context or "document_id" not in context:
            return {"status": "error", "message": "Document ID required"}
        
        doc_id = context["document_id"]
        if doc_id not in self.metadata:
            return {"status": "error", "message": "Document not found"}
        
        doc = self.metadata[doc_id]
        
        return {
            "status": "success",
            "document_id": doc_id,
            "filename": doc["filename"],
            "current_version": len(doc["versions"]),
            "versions": doc["versions"],
            "created_at": doc["created_at"],
            "last_modified": doc["last_modified"]
        }
    
    def get_access_log(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Get document access log"""
        days = context.get("days", 7) if context else 7
        document_id = context.get("document_id") if context else None
        
        cutoff_date = datetime.now().timestamp() - (days * 24 * 60 * 60)
        filtered_log = []
        
        for entry in self.access_log:
            entry_time = datetime.fromisoformat(entry["timestamp"]).timestamp()
            if entry_time > cutoff_date:
                if not document_id or entry.get("document_id") == document_id:
                    filtered_log.append(entry)
        
        return {
            "status": "success",
            "access_log": filtered_log,
            "period_days": days,
            "total_accesses": len(filtered_log)
        }
    
    def _check_access(self, document: Dict[str, Any], user: str) -> bool:
        """Check if user has access to document"""
        # Superusers always have access
        if user in ["917866928809324614", "Dylan", "dylan"]:
            return True
        
        # Check document access level
        access_level = document.get("access_level", "restricted")
        
        if access_level == "public":
            return True
        elif access_level == "founders":
            return user in ["Dylan", "Landon", "Bruce", "dylan", "landon", "bruce"]
        elif access_level == "restricted":
            # Only specific users listed in document
            allowed_users = document.get("allowed_users", [])
            return user in allowed_users
        
        return False
    
    def _log_access(self, action: str, document_id: str, user: str):
        """Log document access"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "document_id": document_id,
            "user": user
        }
        
        self.access_log.append(log_entry)
        
        # Keep only last 10000 entries
        if len(self.access_log) > 10000:
            self.access_log = self.access_log[-10000:]
        
        self._save_access_log()
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        total_documents = len(self.metadata)
        documents_by_category = {}
        
        for doc in self.metadata.values():
            category = doc["category"]
            if category not in documents_by_category:
                documents_by_category[category] = 0
            documents_by_category[category] += 1
        
        return {
            "status": "operational",
            "total_documents": total_documents,
            "documents_by_category": documents_by_category,
            "recent_accesses": len([e for e in self.access_log[-100:] if e["action"] == "view"])
        }
    
    def get_tools(self) -> Dict[str, callable]:
        """Get available tools"""
        return {
            "add_document": self.add_document,
            "list_documents": self.list_documents,
            "get_document": self.get_document,
            "search_documents": self.search_documents,
            "get_document_versions": self.get_document_versions
        } 