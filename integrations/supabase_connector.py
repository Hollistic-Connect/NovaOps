"""
NovaOps Supabase Integration
Handles connections and operations with Supabase for persistent storage
"""

import os
import json
import logging
import asyncio
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

import aiohttp
from supabase import create_client, Client
from supabase.lib.client_options import ClientOptions

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.supabase')

class SupabaseConnector:
    """Core Supabase integration for NovaOps"""
    
    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        """Initialize Supabase connector"""
        self.url = url or os.environ.get("SUPABASE_URL")
        self.key = key or os.environ.get("SUPABASE_KEY")
        self.client: Optional[Client] = None
        self.connected = False
        self.last_error = None
        
        # Configure defaults
        self.options = ClientOptions(
            schema="public",
            headers={"x-application-name": "NovaOps"},
            auto_refresh_token=True,
            persist_session=True
        )
        
        # Try to connect if credentials available
        if self.url and self.key:
            try:
                self.client = create_client(self.url, self.key, options=self.options)
                self.connected = True
                logger.info("Supabase connection established")
            except Exception as e:
                self.last_error = str(e)
                logger.error(f"Failed to initialize Supabase connection: {str(e)}")
    
    def is_connected(self) -> bool:
        """Check if connected to Supabase"""
        return self.connected and self.client is not None
    
    def connect(self, url: str, key: str) -> bool:
        """
        Connect to Supabase with credentials
        
        Args:
            url: Supabase project URL
            key: Supabase API key
        
        Returns:
            bool: Connection success
        """
        try:
            self.url = url
            self.key = key
            self.client = create_client(url, key, options=self.options)
            self.connected = True
            self.last_error = None
            logger.info("Supabase connection established")
            return True
        except Exception as e:
            self.last_error = str(e)
            self.connected = False
            logger.error(f"Failed to connect to Supabase: {str(e)}")
            return False
    
    async def insert_record(self, table: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Insert a record into a Supabase table
        
        Args:
            table: Table name
            data: Record data
            
        Returns:
            Dictionary with insert result
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            response = self.client.table(table).insert(data).execute()
            if hasattr(response, "error") and response.error:
                logger.error(f"Error inserting record: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to insert record into {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def update_record(self, table: str, record_id: str, data: Dict[str, Any], id_column: str = "id") -> Dict[str, Any]:
        """
        Update a record in a Supabase table
        
        Args:
            table: Table name
            record_id: ID of the record to update
            data: Updated data
            id_column: Name of ID column
            
        Returns:
            Dictionary with update result
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            response = self.client.table(table).update(data).eq(id_column, record_id).execute()
            if hasattr(response, "error") and response.error:
                logger.error(f"Error updating record: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to update record in {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def delete_record(self, table: str, record_id: str, id_column: str = "id") -> Dict[str, Any]:
        """
        Delete a record from a Supabase table
        
        Args:
            table: Table name
            record_id: ID of the record to delete
            id_column: Name of ID column
            
        Returns:
            Dictionary with delete result
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            response = self.client.table(table).delete().eq(id_column, record_id).execute()
            if hasattr(response, "error") and response.error:
                logger.error(f"Error deleting record: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to delete record from {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_record(self, table: str, record_id: str, id_column: str = "id") -> Dict[str, Any]:
        """
        Get a single record from a Supabase table
        
        Args:
            table: Table name
            record_id: ID of the record to retrieve
            id_column: Name of ID column
            
        Returns:
            Dictionary with record data
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            response = self.client.table(table).select("*").eq(id_column, record_id).execute()
            if hasattr(response, "error") and response.error:
                logger.error(f"Error retrieving record: {response.error}")
                return {"success": False, "error": response.error}
            
            if response.data:
                return {"success": True, "data": response.data[0]}
            else:
                return {"success": False, "error": "Record not found"}
        except Exception as e:
            logger.error(f"Failed to get record from {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def query_records(self, 
                          table: str, 
                          select: str = "*", 
                          filters: Optional[Dict[str, Any]] = None, 
                          order_by: Optional[str] = None,
                          limit: Optional[int] = None) -> Dict[str, Any]:
        """
        Query records from a Supabase table
        
        Args:
            table: Table name
            select: Select clause
            filters: Dictionary of column:value filters
            order_by: Order by clause
            limit: Result limit
            
        Returns:
            Dictionary with query results
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            query = self.client.table(table).select(select)
            
            # Apply filters
            if filters:
                for column, value in filters.items():
                    query = query.eq(column, value)
            
            # Apply ordering
            if order_by:
                query = query.order(order_by)
            
            # Apply limit
            if limit:
                query = query.limit(limit)
            
            # Execute query
            response = query.execute()
            
            if hasattr(response, "error") and response.error:
                logger.error(f"Error querying records: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to query records from {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def search_records(self, table: str, column: str, query: str) -> Dict[str, Any]:
        """
        Search records using text search
        
        Args:
            table: Table name
            column: Column to search
            query: Search query
            
        Returns:
            Dictionary with search results
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            # Using ilike for case-insensitive partial match
            response = self.client.table(table).select("*").ilike(column, f"%{query}%").execute()
            
            if hasattr(response, "error") and response.error:
                logger.error(f"Error searching records: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to search records in {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def create_table(self, table: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new table using schema (if admin access available)
        
        Args:
            table: Table name
            schema: Table schema definition
            
        Returns:
            Dictionary with creation result
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            # Convert schema to SQL
            columns = []
            for col_name, col_def in schema.items():
                col_type = col_def.get("type", "text")
                constraints = col_def.get("constraints", [])
                column = f'"{col_name}" {col_type}'
                if constraints:
                    column += f" {' '.join(constraints)}"
                columns.append(column)
            
            column_defs = ", ".join(columns)
            sql = f'CREATE TABLE IF NOT EXISTS "{table}" ({column_defs});'
            
            # Execute the SQL
            response = self.client.rpc("exec_sql", {"sql": sql}).execute()
            
            if hasattr(response, "error") and response.error:
                logger.error(f"Error creating table: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to create table {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def upsert_record(self, table: str, data: Dict[str, Any], key_columns: List[str]) -> Dict[str, Any]:
        """
        Insert or update a record based on key columns
        
        Args:
            table: Table name
            data: Record data
            key_columns: List of columns that form the unique key
            
        Returns:
            Dictionary with upsert result
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            response = self.client.table(table).upsert(data, returning="minimal", on_conflict=",".join(key_columns)).execute()
            
            if hasattr(response, "error") and response.error:
                logger.error(f"Error upserting record: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to upsert record in {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def batch_insert(self, table: str, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Insert multiple records in a batch
        
        Args:
            table: Table name
            records: List of record dictionaries
            
        Returns:
            Dictionary with batch insert result
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            response = self.client.table(table).insert(records).execute()
            
            if hasattr(response, "error") and response.error:
                logger.error(f"Error in batch insert: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to batch insert records in {table}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def run_rpc(self, function_name: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run a PostgreSQL function via Supabase RPC
        
        Args:
            function_name: Name of the PostgreSQL function
            params: Function parameters
            
        Returns:
            Dictionary with RPC result
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to Supabase")
        
        try:
            response = self.client.rpc(function_name, params or {}).execute()
            
            if hasattr(response, "error") and response.error:
                logger.error(f"Error in RPC call to {function_name}: {response.error}")
                return {"success": False, "error": response.error}
                
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Failed to run RPC {function_name}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check Supabase connection health
        
        Returns:
            Dictionary with health status
        """
        if not self.url:
            return {
                "connected": False,
                "error": "Supabase URL not configured",
                "status": "unconfigured"
            }
        
        try:
            if not self.is_connected():
                return {
                    "connected": False,
                    "error": self.last_error or "Not connected",
                    "status": "disconnected"
                }
            
            # Simple query to test connection
            test_response = self.client.table("_test_connection").select("count(*)", count="exact").limit(1).execute()
            
            return {
                "connected": True,
                "status": "healthy",
                "latency_ms": test_response.execution_time if hasattr(test_response, "execution_time") else None
            }
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Supabase health check failed: {str(e)}")
            return {
                "connected": False,
                "error": str(e),
                "status": "error"
            }
    
    def get_connection_string(self) -> str:
        """Get connection string (sanitized for logging)"""
        if not self.url:
            return "Not configured"
        
        try:
            # Sanitize URL to hide credentials
            parsed_url = self.url.split("://")[1]
            domain = parsed_url.split("/")[0]
            return f"Supabase: {domain}"
        except:
            return "Supabase: <configured>"
