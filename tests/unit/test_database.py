"""
Unit tests for database utilities

This module contains unit tests for the database connection and utility functions.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.utils.database import DatabaseManager, get_db_manager, test_database_connection as db_connection_test


class TestDatabaseManager:
    """Test cases for DatabaseManager class"""
    
    def test_init_with_default_connection_string(self):
        """Test DatabaseManager initialization with default connection string"""
        db_manager = DatabaseManager()
        assert db_manager.connection_string is not None
        assert 'postgresql://' in db_manager.connection_string
    
    def test_init_with_custom_connection_string(self):
        """Test DatabaseManager initialization with custom connection string"""
        custom_conn = "postgresql://user:pass@host:5432/db"
        db_manager = DatabaseManager(custom_conn)
        assert db_manager.connection_string == custom_conn
    
    @patch('src.utils.database.psycopg2.connect')
    def test_test_connection_success(self, mock_connect):
        """Test successful database connection"""
        # Mock successful connection
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor_context = Mock()
        mock_cursor_context.__enter__ = Mock(return_value=mock_cursor)
        mock_cursor_context.__exit__ = Mock(return_value=None)
        mock_conn.cursor.return_value = mock_cursor_context
        mock_connect.return_value = mock_conn
        
        db_manager = DatabaseManager()
        result = db_manager.test_connection()
        
        assert result is True
        mock_cursor.execute.assert_called_once_with("SELECT 1")
    
    @patch('src.utils.database.psycopg2.connect')
    def test_test_connection_failure(self, mock_connect):
        """Test failed database connection"""
        # Mock connection failure
        mock_connect.side_effect = Exception("Connection failed")
        
        db_manager = DatabaseManager()
        result = db_manager.test_connection()
        
        assert result is False
    
    @patch('src.utils.database.psycopg2.connect')
    def test_execute_query_success(self, mock_connect):
        """Test successful query execution"""
        # Mock successful query execution
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [{'id': 1, 'name': 'test'}]
        mock_cursor_context = Mock()
        mock_cursor_context.__enter__ = Mock(return_value=mock_cursor)
        mock_cursor_context.__exit__ = Mock(return_value=None)
        mock_conn.cursor.return_value = mock_cursor_context
        mock_connect.return_value = mock_conn
        
        db_manager = DatabaseManager()
        result = db_manager.execute_query("SELECT * FROM test_table")
        
        assert result == [{'id': 1, 'name': 'test'}]
        mock_cursor.execute.assert_called_once_with("SELECT * FROM test_table", None)
    
    @patch('src.utils.database.psycopg2.connect')
    def test_execute_query_with_params(self, mock_connect):
        """Test query execution with parameters"""
        # Mock successful query execution
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [{'id': 1}]
        mock_cursor_context = Mock()
        mock_cursor_context.__enter__ = Mock(return_value=mock_cursor)
        mock_cursor_context.__exit__ = Mock(return_value=None)
        mock_conn.cursor.return_value = mock_cursor_context
        mock_connect.return_value = mock_conn
        
        db_manager = DatabaseManager()
        params = {'id': 1}
        result = db_manager.execute_query("SELECT * FROM test_table WHERE id = %(id)s", params)
        
        assert result == [{'id': 1}]
        mock_cursor.execute.assert_called_once_with("SELECT * FROM test_table WHERE id = %(id)s", params)
    
    @patch('src.utils.database.psycopg2.connect')
    def test_execute_command_success(self, mock_connect):
        """Test successful command execution"""
        # Mock successful command execution
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.rowcount = 5
        mock_cursor_context = Mock()
        mock_cursor_context.__enter__ = Mock(return_value=mock_cursor)
        mock_cursor_context.__exit__ = Mock(return_value=None)
        mock_conn.cursor.return_value = mock_cursor_context
        mock_connect.return_value = mock_conn
        
        db_manager = DatabaseManager()
        result = db_manager.execute_command("INSERT INTO test_table VALUES (%s)", ['test'])
        
        assert result == 5
        mock_cursor.execute.assert_called_once_with("INSERT INTO test_table VALUES (%s)", ['test'])
        mock_conn.commit.assert_called_once()
    
    @patch('src.utils.database.psycopg2.connect')
    def test_execute_query_connection_error(self, mock_connect):
        """Test query execution with connection error"""
        # Mock connection error
        mock_connect.side_effect = Exception("Connection failed")
        
        db_manager = DatabaseManager()
        
        with pytest.raises(Exception):
            db_manager.execute_query("SELECT * FROM test_table")
    
    @patch('src.utils.database.psycopg2.connect')
    def test_execute_command_connection_error(self, mock_connect):
        """Test command execution with connection error"""
        # Mock connection error
        mock_connect.side_effect = Exception("Connection failed")
        
        db_manager = DatabaseManager()
        
        with pytest.raises(Exception):
            db_manager.execute_command("INSERT INTO test_table VALUES (%s)", ['test'])
    
    def test_get_table_info(self):
        """Test getting table information"""
        db_manager = DatabaseManager()
        
        with patch.object(db_manager, 'execute_query') as mock_execute:
            mock_execute.return_value = [
                {'column_name': 'id', 'data_type': 'integer', 'is_nullable': 'NO'},
                {'column_name': 'name', 'data_type': 'varchar', 'is_nullable': 'YES'}
            ]
            
            result = db_manager.get_table_info('test_schema', 'test_table')
            
            assert result['schema'] == 'test_schema'
            assert result['table'] == 'test_table'
            assert len(result['columns']) == 2
            assert result['columns'][0]['column_name'] == 'id'
    
    def test_get_table_count(self):
        """Test getting table row count"""
        db_manager = DatabaseManager()
        
        with patch.object(db_manager, 'execute_query') as mock_execute:
            mock_execute.return_value = [{'count': 100}]
            
            result = db_manager.get_table_count('test_schema', 'test_table')
            
            assert result == 100
            mock_execute.assert_called_once_with(
                "SELECT COUNT(*) as count FROM test_schema.test_table"
            )


class TestDatabaseFunctions:
    """Test cases for database utility functions"""
    
    def test_get_db_manager(self):
        """Test getting the global database manager instance"""
        db_manager = get_db_manager()
        assert isinstance(db_manager, DatabaseManager)
    
    @patch('src.utils.database.db_manager')
    def test_test_database_connection(self, mock_db_manager):
        """Test database connection test function"""
        mock_db_manager.test_connection.return_value = True
        
        result = db_connection_test()
        
        assert result is True
        mock_db_manager.test_connection.assert_called_once()
    
    @patch('src.utils.database.db_manager')
    def test_execute_query_function(self, mock_db_manager):
        """Test execute_query function"""
        mock_db_manager.execute_query.return_value = [{'id': 1}]
        
        result = execute_query("SELECT * FROM test_table")
        
        assert result == [{'id': 1}]
        mock_db_manager.execute_query.assert_called_once_with("SELECT * FROM test_table", None)
    
    @patch('src.utils.database.db_manager')
    def test_execute_command_function(self, mock_db_manager):
        """Test execute_command function"""
        mock_db_manager.execute_command.return_value = 1
        
        result = execute_command("INSERT INTO test_table VALUES (%s)", ['test'])
        
        assert result == 1
        mock_db_manager.execute_command.assert_called_once_with("INSERT INTO test_table VALUES (%s)", ['test'])


# Import the function for testing
from src.utils.database import execute_query, execute_command
