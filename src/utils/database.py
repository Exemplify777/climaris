"""
Database utilities for Climaris

This module provides database connection management and common operations
for the Climaris platform.
"""

import logging
from typing import Optional, Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from contextlib import contextmanager
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Database connection manager for Climaris"""
    
    def __init__(self, connection_string: Optional[str] = None):
        """
        Initialize database manager
        
        Args:
            connection_string: PostgreSQL connection string
        """
        self.connection_string = connection_string or self._get_connection_string()
        self.engine: Optional[Engine] = None
        
    def _get_connection_string(self) -> str:
        """Get database connection string from environment variables"""
        host = os.getenv('POSTGRES_HOST', 'localhost')
        port = os.getenv('POSTGRES_PORT', '5432')
        database = os.getenv('POSTGRES_DB', 'climaris')
        user = os.getenv('POSTGRES_USER', 'climaris')
        password = os.getenv('POSTGRES_PASSWORD', 'climaris')
        
        return f"postgresql://{user}:{password}@{host}:{port}/{database}"
    
    def get_engine(self) -> Engine:
        """Get SQLAlchemy engine"""
        if self.engine is None:
            self.engine = create_engine(
                self.connection_string,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True
            )
        return self.engine
    
    @contextmanager
    def get_connection(self):
        """Get database connection context manager"""
        conn = None
        try:
            conn = psycopg2.connect(
                self.connection_string,
                cursor_factory=RealDictCursor
            )
            yield conn
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> list:
        """
        Execute a query and return results
        
        Args:
            query: SQL query to execute
            params: Query parameters
            
        Returns:
            List of results as dictionaries
        """
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchall()
    
    def execute_command(self, command: str, params: Optional[Dict[str, Any]] = None) -> int:
        """
        Execute a command and return number of affected rows
        
        Args:
            command: SQL command to execute
            params: Command parameters
            
        Returns:
            Number of affected rows
        """
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(command, params)
                conn.commit()
                return cursor.rowcount
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def get_table_info(self, schema: str, table: str) -> Dict[str, Any]:
        """
        Get table information
        
        Args:
            schema: Database schema
            table: Table name
            
        Returns:
            Table information dictionary
        """
        query = """
        SELECT 
            column_name,
            data_type,
            is_nullable,
            column_default
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position
        """
        
        results = self.execute_query(query, {'schema': schema, 'table': table})
        return {
            'schema': schema,
            'table': table,
            'columns': results
        }
    
    def get_table_count(self, schema: str, table: str) -> int:
        """
        Get row count for a table
        
        Args:
            schema: Database schema
            table: Table name
            
        Returns:
            Number of rows in the table
        """
        query = f"SELECT COUNT(*) as count FROM {schema}.{table}"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0


# Global database manager instance
db_manager = DatabaseManager()


def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance"""
    return db_manager


def test_database_connection() -> bool:
    """Test database connection"""
    return db_manager.test_connection()


def execute_query(query: str, params: Optional[Dict[str, Any]] = None) -> list:
    """Execute a query using the global database manager"""
    return db_manager.execute_query(query, params)


def execute_command(command: str, params: Optional[Dict[str, Any]] = None) -> int:
    """Execute a command using the global database manager"""
    return db_manager.execute_command(command, params)
