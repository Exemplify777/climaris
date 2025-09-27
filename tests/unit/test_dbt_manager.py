"""
Unit tests for dbt manager

This module contains unit tests for the dbt manager and transformation utilities.
"""

import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from datetime import datetime
import subprocess

# Import the module to test
from src.transformation.dbt_manager import (
    DbtManager,
    get_dbt_manager,
    run_bronze_to_silver_transformation,
    run_silver_to_gold_transformation,
    run_complete_pipeline,
    test_data_quality
)


class TestDbtManager:
    """Test cases for DbtManager class"""
    
    def test_init_with_valid_project_dir(self):
        """Test initialization with valid project directory"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a mock dbt project structure
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            
            # Create dbt_project.yml
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            # Create profiles.yml
            profiles_yml = project_dir / "profiles.yml"
            profiles_yml.write_text("test_profile: {}")
            
            manager = DbtManager(str(project_dir))
            
            assert manager.project_dir == project_dir.resolve()
            assert manager.profiles_dir == project_dir.resolve()
            assert manager.dbt_project_yml == dbt_project_yml
    
    def test_init_with_invalid_project_dir(self):
        """Test initialization with invalid project directory"""
        with pytest.raises(ValueError, match="dbt project directory does not exist"):
            DbtManager("/nonexistent/path")
    
    def test_init_with_missing_dbt_project_yml(self):
        """Test initialization with missing dbt_project.yml"""
        with tempfile.TemporaryDirectory() as temp_dir:
            with pytest.raises(ValueError, match="dbt_project.yml not found"):
                DbtManager(temp_dir)
    
    def test_init_with_custom_profiles_dir(self):
        """Test initialization with custom profiles directory"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create project structure
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            # Create separate profiles directory
            profiles_dir = Path(temp_dir) / "profiles"
            profiles_dir.mkdir()
            profiles_yml = profiles_dir / "profiles.yml"
            profiles_yml.write_text("test_profile: {}")
            
            manager = DbtManager(str(project_dir), str(profiles_dir))
            
            assert manager.project_dir == project_dir.resolve()
            assert manager.profiles_dir == profiles_dir.resolve()
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_run_dbt_command_success(self, mock_run):
        """Test successful dbt command execution"""
        # Mock successful subprocess result
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "Success"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager._run_dbt_command(['test'])
            
            assert result['success'] is True
            assert result['returncode'] == 0
            assert result['stdout'] == "Success"
            assert result['stderr'] == ""
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_run_dbt_command_failure(self, mock_run):
        """Test failed dbt command execution"""
        # Mock failed subprocess result
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "Error occurred"
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager._run_dbt_command(['test'])
            
            assert result['success'] is False
            assert result['returncode'] == 1
            assert result['stderr'] == "Error occurred"
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_run_dbt_command_timeout(self, mock_run):
        """Test dbt command timeout"""
        mock_run.side_effect = subprocess.TimeoutExpired(['dbt', 'test'], 300)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager._run_dbt_command(['test'])
            
            assert result['success'] is False
            assert result['error'] == 'Command timed out'
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_deps(self, mock_run):
        """Test dbt deps command"""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "Dependencies installed"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager.deps()
            
            assert result['success'] is True
            mock_run.assert_called_once()
            call_args = mock_run.call_args[0][0]
            assert call_args[0] == 'dbt'
            assert call_args[1] == 'deps'
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_run_models(self, mock_run):
        """Test dbt run command with specific models"""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "Models run successfully"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager.run(['silver', 'gold'], 'prod')
            
            assert result['success'] is True
            mock_run.assert_called_once()
            call_args = mock_run.call_args[0][0]
            assert call_args[0] == 'dbt'
            assert call_args[1] == 'run'
            assert call_args[2] == '--target'
            assert call_args[3] == 'prod'
            assert call_args[4] == '--models'
            assert call_args[5] == 'silver'
            assert call_args[6] == 'gold'
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_test_models(self, mock_run):
        """Test dbt test command"""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "Tests passed"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager.test(['silver'], 'dev')
            
            assert result['success'] is True
            mock_run.assert_called_once()
            call_args = mock_run.call_args[0][0]
            assert call_args[0] == 'dbt'
            assert call_args[1] == 'test'
            assert call_args[2] == '--target'
            assert call_args[3] == 'dev'
            assert call_args[4] == '--models'
            assert call_args[5] == 'silver'
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_run_medallion_pipeline_success(self, mock_run):
        """Test successful Medallion Architecture pipeline"""
        # Mock successful results for all pipeline steps
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "Success"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager.run_medallion_pipeline('dev')
            
            assert result['success'] is True
            assert result['target'] == 'dev'
            assert 'start_time' in result
            assert 'end_time' in result
            assert 'steps' in result
            
            # Check that all expected steps were executed
            expected_steps = ['deps', 'staging', 'silver', 'silver_tests', 'gold', 'gold_tests', 'docs']
            for step in expected_steps:
                assert step in result['steps']
                assert result['steps'][step]['success'] is True
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_run_medallion_pipeline_deps_failure(self, mock_run):
        """Test Medallion Architecture pipeline with deps failure"""
        # Mock deps failure
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "Dependencies failed"
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager.run_medallion_pipeline('dev')
            
            assert result['success'] is False
            assert result['error'] == 'Dependencies installation failed'
            assert 'deps' in result['steps']
            assert result['steps']['deps']['success'] is False
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_compile_models(self, mock_run):
        """Test dbt compile command"""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "Compiled SQL"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager.compile_models(['silver'])
            
            assert result['success'] is True
            mock_run.assert_called_once()
            call_args = mock_run.call_args[0][0]
            assert call_args[0] == 'dbt'
            assert call_args[1] == 'compile'
            assert call_args[2] == '--models'
            assert call_args[3] == 'silver'
    
    @patch('src.transformation.dbt_manager.subprocess.run')
    def test_show_model_sql(self, mock_run):
        """Test dbt show command"""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "SELECT * FROM table"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            result = manager.show_model_sql('silver_climate_measurements')
            
            assert result['success'] is True
            assert "SELECT * FROM table" in result['stdout']
            mock_run.assert_called_once()
            call_args = mock_run.call_args[0][0]
            assert call_args[0] == 'dbt'
            assert call_args[1] == 'show'
            assert call_args[2] == '--models'
            assert call_args[3] == 'silver_climate_measurements'


class TestDbtManagerFunctions:
    """Test cases for dbt manager utility functions"""
    
    def test_get_dbt_manager(self):
        """Test getting the global dbt manager instance"""
        manager = get_dbt_manager()
        assert isinstance(manager, DbtManager)
    
    @patch('src.transformation.dbt_manager.dbt_manager')
    def test_run_bronze_to_silver_transformation(self, mock_dbt_manager):
        """Test Bronze to Silver transformation function"""
        mock_dbt_manager.run.return_value = {'success': True}
        
        result = run_bronze_to_silver_transformation()
        
        assert result['success'] is True
        mock_dbt_manager.run.assert_called_once_with(['staging', 'silver'])
    
    @patch('src.transformation.dbt_manager.dbt_manager')
    def test_run_silver_to_gold_transformation(self, mock_dbt_manager):
        """Test Silver to Gold transformation function"""
        mock_dbt_manager.run.return_value = {'success': True}
        
        result = run_silver_to_gold_transformation()
        
        assert result['success'] is True
        mock_dbt_manager.run.assert_called_once_with(['gold'])
    
    @patch('src.transformation.dbt_manager.dbt_manager')
    def test_run_complete_pipeline(self, mock_dbt_manager):
        """Test complete pipeline function"""
        mock_dbt_manager.run_medallion_pipeline.return_value = {'success': True}
        
        result = run_complete_pipeline()
        
        assert result['success'] is True
        mock_dbt_manager.run_medallion_pipeline.assert_called_once()
    
    @patch('src.transformation.dbt_manager.dbt_manager')
    def test_test_data_quality(self, mock_dbt_manager):
        """Test data quality testing function"""
        mock_dbt_manager.test.return_value = {'success': True}
        
        result = test_data_quality()
        
        assert result['success'] is True
        mock_dbt_manager.test.assert_called_once()


class TestDbtManagerIntegration:
    """Integration tests for dbt manager"""
    
    def test_environment_variables_setup(self):
        """Test that environment variables are properly set"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            
            # Test that DBT_PROFILES_DIR is set correctly
            with patch('src.transformation.dbt_manager.subprocess.run') as mock_run:
                mock_result = Mock()
                mock_result.returncode = 0
                mock_result.stdout = ""
                mock_result.stderr = ""
                mock_run.return_value = mock_result
                
                manager._run_dbt_command(['test'])
                
                # Check that environment variables were set correctly
                call_kwargs = mock_run.call_args[1]
                env = call_kwargs['env']
                assert env['DBT_PROFILES_DIR'] == str(project_dir.resolve())
    
    def test_command_timeout_handling(self):
        """Test command timeout handling"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir) / "dbt_project"
            project_dir.mkdir()
            dbt_project_yml = project_dir / "dbt_project.yml"
            dbt_project_yml.write_text("name: 'test_project'")
            
            manager = DbtManager(str(project_dir))
            
            # Test timeout handling
            with patch('src.transformation.dbt_manager.subprocess.run') as mock_run:
                mock_run.side_effect = subprocess.TimeoutExpired(['dbt', 'test'], 300)
                
                result = manager._run_dbt_command(['test'])
                
                assert result['success'] is False
                assert result['error'] == 'Command timed out'
                assert 'command' in result
