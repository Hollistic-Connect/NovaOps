"""
NovaOps Database Configuration
Manages database connections and settings
"""

import os
import logging
from typing import Dict, Any, Optional
from pathlib import Path
from contextlib import asynccontextmanager
import asyncpg
from dotenv import load_dotenv

# Configure logging
logger = logging.getLogger('novaops.database')

# Load environment variables
load_dotenv()

class DatabaseConfig:
    """Database configuration and connection management"""
    
    def __init__(self):
        # Connection settings
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = int(os.getenv('DB_PORT', '5432'))
        self.database = os.getenv('DB_NAME', 'novaops')
        self.user = os.getenv('DB_USER', 'novaops')
        self.password = os.getenv('DB_PASSWORD', '')
        
        # Connection pool settings
        self.min_size = int(os.getenv('DB_POOL_MIN_SIZE', '2'))
        self.max_size = int(os.getenv('DB_POOL_MAX_SIZE', '10'))
        
        # Timeouts
        self.connect_timeout = float(os.getenv('DB_CONNECT_TIMEOUT', '10.0'))
        self.command_timeout = float(os.getenv('DB_COMMAND_TIMEOUT', '30.0'))
        
        # Connection pool
        self._pool = None
        
        # Fallback settings
        self.use_sqlite = os.getenv('USE_SQLITE', 'false').lower() == 'true'
        self.sqlite_path = Path('data/novaops.db')
    
    async def initialize(self):
        """Initialize database connection pool"""
        try:
            if self.use_sqlite:
                # Ensure SQLite directory exists
                self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
                logger.info(f"Using SQLite database at {self.sqlite_path}")
                return
            
            # Create PostgreSQL connection pool
            self._pool = await asyncpg.create_pool(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                min_size=self.min_size,
                max_size=self.max_size,
                command_timeout=self.command_timeout,
                timeout=self.connect_timeout
            )
            
            logger.info("Database connection pool initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            if not self.use_sqlite:
                logger.info("Falling back to SQLite")
                self.use_sqlite = True
                self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    
    async def close(self):
        """Close database connections"""
        if self._pool:
            await self._pool.close()
            logger.info("Database connection pool closed")
    
    @asynccontextmanager
    async def connection(self):
        """Get a database connection from the pool"""
        if self.use_sqlite:
            # For SQLite, we'll use aiosqlite
            import aiosqlite
            async with aiosqlite.connect(self.sqlite_path) as conn:
                yield conn
        else:
            # For PostgreSQL, use connection pool
            async with self._pool.acquire() as conn:
                yield conn
    
    @asynccontextmanager
    async def transaction(self):
        """Start a database transaction"""
        async with self.connection() as conn:
            if self.use_sqlite:
                async with conn.cursor() as cur:
                    await conn.execute('BEGIN')
                    try:
                        yield cur
                        await conn.commit()
                    except Exception:
                        await conn.rollback()
                        raise
            else:
                async with conn.transaction():
                    yield conn
    
    async def execute(self, query: str, *args) -> str:
        """Execute a database query"""
        async with self.connection() as conn:
            if self.use_sqlite:
                async with conn.cursor() as cur:
                    await cur.execute(query, args)
                    return cur.lastrowid
            else:
                return await conn.execute(query, *args)
    
    async def fetch(self, query: str, *args) -> list:
        """Fetch rows from database"""
        async with self.connection() as conn:
            if self.use_sqlite:
                async with conn.cursor() as cur:
                    await cur.execute(query, args)
                    return await cur.fetchall()
            else:
                return await conn.fetch(query, *args)
    
    async def fetchrow(self, query: str, *args) -> Optional[Dict[str, Any]]:
        """Fetch a single row from database"""
        async with self.connection() as conn:
            if self.use_sqlite:
                async with conn.cursor() as cur:
                    await cur.execute(query, args)
                    row = await cur.fetchone()
                    if not row:
                        return None
                    columns = [description[0] for description in cur.description]
                    return dict(zip(columns, row))
            else:
                return await conn.fetchrow(query, *args)
    
    async def create_tables(self):
        """Create database tables if they don't exist"""
        # Core tables
        tables = [
            # Tasks table
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL,
                priority TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL,
                updated_at TIMESTAMP NOT NULL,
                due_date TIMESTAMP,
                assigned_to TEXT,
                project_id TEXT,
                parent_task_id TEXT,
                metadata JSONB
            )
            """,
            
            # Task tags table
            """
            CREATE TABLE IF NOT EXISTS task_tags (
                task_id TEXT REFERENCES tasks(id) ON DELETE CASCADE,
                tag TEXT NOT NULL,
                PRIMARY KEY (task_id, tag)
            )
            """,
            
            # Decisions table
            """
            CREATE TABLE IF NOT EXISTS decisions (
                id TEXT PRIMARY KEY,
                timestamp TIMESTAMP NOT NULL,
                type TEXT NOT NULL,
                context JSONB NOT NULL,
                options JSONB NOT NULL,
                selected_option JSONB NOT NULL,
                confidence TEXT NOT NULL,
                reasoning TEXT NOT NULL,
                impact_analysis JSONB NOT NULL,
                executed BOOLEAN DEFAULT FALSE,
                execution_result JSONB
            )
            """,
            
            # Activity log table
            """
            CREATE TABLE IF NOT EXISTS activity_log (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP NOT NULL,
                type TEXT NOT NULL,
                user_id TEXT,
                details JSONB NOT NULL
            )
            """,
            
            # System state table
            """
            CREATE TABLE IF NOT EXISTS system_state (
                key TEXT PRIMARY KEY,
                value JSONB NOT NULL,
                updated_at TIMESTAMP NOT NULL
            )
            """,
            
            # Insights table
            """
            CREATE TABLE IF NOT EXISTS insights (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                timestamp TIMESTAMP NOT NULL,
                content JSONB NOT NULL
            )
            """
        ]
        
        # Create tables
        for table_sql in tables:
            await self.execute(table_sql)
        
        logger.info("Database tables created")

# Global database instance
_db_config = None

async def get_database() -> DatabaseConfig:
    """Get or create database configuration instance"""
    global _db_config
    if _db_config is None:
        _db_config = DatabaseConfig()
        await _db_config.initialize()
    return _db_config 