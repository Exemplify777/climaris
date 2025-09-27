"""
Unit tests for Great Expectations configuration

This module contains unit tests for the Great Expectations configuration
and validation utilities.
"""

import pytest
import pandas as pd
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Import the module to test
from src.validation.great_expectations_config import (
    GreatExpectationsConfig,
    get_ge_config,
    validate_bronze_layer,
    validate_silver_layer,
    validate_gold_layer,
    BRONZE_LAYER_EXPECTATIONS,
    SILVER_LAYER_EXPECTATIONS,
    GOLD_LAYER_EXPECTATIONS
)


class TestGreatExpectationsConfig:
    """Test cases for GreatExpectationsConfig class"""
    
    def test_init_with_default_path(self):
        """Test initialization with default data context path"""
        with patch('src.validation.great_expectations_config.BaseDataContext') as mock_context:
            mock_context.return_value = Mock()
            
            config = GreatExpectationsConfig()
            
            assert config.data_context_path.endswith("great_expectations")
            assert config.context is not None
    
    def test_init_with_custom_path(self):
        """Test initialization with custom data context path"""
        custom_path = "/custom/path"
        
        with patch('src.validation.great_expectations_config.BaseDataContext') as mock_context:
            mock_context.return_value = Mock()
            
            config = GreatExpectationsConfig(custom_path)
            
            assert config.data_context_path == custom_path
    
    @patch('os.path.exists')
    @patch('src.validation.great_expectations_config.BaseDataContext')
    def test_initialize_context_existing(self, mock_context, mock_exists):
        """Test context initialization with existing path"""
        mock_exists.return_value = True
        mock_context.return_value = Mock()
        
        config = GreatExpectationsConfig()
        
        # Check that the call was made with the correct parameter name
        mock_context.assert_called_once()
        call_args = mock_context.call_args
        assert 'context_root_dir' in call_args.kwargs
        assert call_args.kwargs['context_root_dir'].endswith("great_expectations")
        assert config.context is not None
    
    @patch('os.path.exists')
    @patch('src.validation.great_expectations_config.BaseDataContext')
    def test_initialize_context_new(self, mock_context, mock_exists):
        """Test context initialization with new path"""
        mock_exists.return_value = False
        mock_context.return_value = Mock()
        
        config = GreatExpectationsConfig()
        
        # Should call _create_new_context
        assert config.context is not None
    
    def test_create_expectation_suite_success(self):
        """Test successful expectation suite creation"""
        with patch('src.validation.great_expectations_config.BaseDataContext') as mock_context:
            mock_suite = Mock()
            mock_context.return_value.create_expectation_suite.return_value = mock_suite
            mock_context.return_value.save_expectation_suite = Mock()
            
            config = GreatExpectationsConfig()
            
            expectations = [Mock(), Mock()]
            result = config.create_expectation_suite("test_suite", expectations)
            
            assert result is True
            mock_suite.add_expectation.assert_called()
            config.context.save_expectation_suite.assert_called_once_with(mock_suite)
    
    def test_create_expectation_suite_failure(self):
        """Test expectation suite creation failure"""
        with patch('src.validation.great_expectations_config.BaseDataContext') as mock_context:
            mock_context.return_value.create_expectation_suite.side_effect = Exception("Test error")
            
            config = GreatExpectationsConfig()
            
            expectations = [Mock()]
            result = config.create_expectation_suite("test_suite", expectations)
            
            assert result is False
    
    @patch('src.validation.great_expectations_config.RuntimeBatchRequest')
    @patch('src.validation.great_expectations_config.BaseDataContext')
    def test_validate_dataframe_success(self, mock_context, mock_batch_request):
        """Test successful DataFrame validation"""
        # Mock the validation results
        mock_results = Mock()
        mock_results.success = True
        mock_results.statistics = {"evaluated_expectations": 5, "successful_expectations": 4}
        mock_results.run_results = [
            Mock(
                expectation_config=Mock(expectation_type="test_expectation"),
                success=True
            )
        ]
        
        mock_validator = Mock()
        mock_validator.validate.return_value = mock_results
        
        mock_context.return_value.get_validator.return_value = mock_validator
        
        config = GreatExpectationsConfig()
        
        # Create test DataFrame
        df = pd.DataFrame({
            'id': [1, 2, 3],
            'source_system': ['satellite', 'ground_station', 'climate_model'],
            'ingestion_timestamp': [datetime.now(), datetime.now(), datetime.now()],
            'raw_data': ['{"temp": 25}', '{"temp": 26}', '{"temp": 27}']
        })
        
        result = config.validate_dataframe(df, "test_suite")
        
        assert result["success"] is True
        assert "statistics" in result
        assert "results" in result
    
    @patch('src.validation.great_expectations_config.RuntimeBatchRequest')
    @patch('src.validation.great_expectations_config.BaseDataContext')
    def test_validate_dataframe_failure(self, mock_context, mock_batch_request):
        """Test DataFrame validation failure"""
        mock_context.return_value.get_validator.side_effect = Exception("Validation error")
        
        config = GreatExpectationsConfig()
        
        df = pd.DataFrame({'test': [1, 2, 3]})
        result = config.validate_dataframe(df, "test_suite")
        
        assert result["success"] is False
        assert "error" in result


class TestValidationFunctions:
    """Test cases for validation utility functions"""
    
    @patch('src.validation.great_expectations_config._get_ge_config')
    def test_validate_bronze_layer(self, mock_get_ge_config):
        """Test Bronze layer validation function"""
        mock_ge_config = Mock()
        mock_ge_config.validate_dataframe.return_value = {"success": True}
        mock_get_ge_config.return_value = mock_ge_config
        
        df = pd.DataFrame({'test': [1, 2, 3]})
        result = validate_bronze_layer(df)
        
        assert result["success"] is True
        mock_ge_config.validate_dataframe.assert_called_once_with(
            df, "bronze.climate_data", BRONZE_LAYER_EXPECTATIONS
        )
    
    @patch('src.validation.great_expectations_config._get_ge_config')
    def test_validate_silver_layer(self, mock_get_ge_config):
        """Test Silver layer validation function"""
        mock_ge_config = Mock()
        mock_ge_config.validate_dataframe.return_value = {"success": True}
        mock_get_ge_config.return_value = mock_ge_config
        
        df = pd.DataFrame({'test': [1, 2, 3]})
        result = validate_silver_layer(df)
        
        assert result["success"] is True
        mock_ge_config.validate_dataframe.assert_called_once_with(
            df, "silver.climate_measurements", SILVER_LAYER_EXPECTATIONS
        )
    
    @patch('src.validation.great_expectations_config._get_ge_config')
    def test_validate_gold_layer(self, mock_get_ge_config):
        """Test Gold layer validation function"""
        mock_ge_config = Mock()
        mock_ge_config.validate_dataframe.return_value = {"success": True}
        mock_get_ge_config.return_value = mock_ge_config
        
        df = pd.DataFrame({'test': [1, 2, 3]})
        result = validate_gold_layer(df)
        
        assert result["success"] is True
        mock_ge_config.validate_dataframe.assert_called_once_with(
            df, "gold.climate_risk_indicators", GOLD_LAYER_EXPECTATIONS
        )
    
    def test_get_ge_config(self):
        """Test getting the global Great Expectations configuration"""
        config = get_ge_config()
        assert isinstance(config, GreatExpectationsConfig)


class TestExpectationSuites:
    """Test cases for predefined expectation suites"""
    
    def test_bronze_layer_expectations(self):
        """Test Bronze layer expectation configurations"""
        assert len(BRONZE_LAYER_EXPECTATIONS) > 0
        
        # Check that all expectations are properly configured
        for expectation in BRONZE_LAYER_EXPECTATIONS:
            assert hasattr(expectation, 'expectation_type')
            assert hasattr(expectation, 'kwargs')
            assert expectation.expectation_type is not None
            assert expectation.kwargs is not None
    
    def test_silver_layer_expectations(self):
        """Test Silver layer expectation configurations"""
        assert len(SILVER_LAYER_EXPECTATIONS) > 0
        
        # Check that all expectations are properly configured
        for expectation in SILVER_LAYER_EXPECTATIONS:
            assert hasattr(expectation, 'expectation_type')
            assert hasattr(expectation, 'kwargs')
            assert expectation.expectation_type is not None
            assert expectation.kwargs is not None
    
    def test_gold_layer_expectations(self):
        """Test Gold layer expectation configurations"""
        assert len(GOLD_LAYER_EXPECTATIONS) > 0
        
        # Check that all expectations are properly configured
        for expectation in GOLD_LAYER_EXPECTATIONS:
            assert hasattr(expectation, 'expectation_type')
            assert hasattr(expectation, 'kwargs')
            assert expectation.expectation_type is not None
            assert expectation.kwargs is not None
    
    def test_bronze_layer_column_validation(self):
        """Test Bronze layer column validation expectations"""
        column_expectation = next(
            exp for exp in BRONZE_LAYER_EXPECTATIONS 
            if exp.expectation_type == "expect_table_columns_to_match_ordered_list"
        )
        
        expected_columns = [
            "id", "source_system", "ingestion_timestamp", "raw_data", 
            "file_path", "checksum", "metadata", "created_at"
        ]
        
        assert column_expectation.kwargs["column_list"] == expected_columns
    
    def test_silver_layer_value_ranges(self):
        """Test Silver layer value range expectations"""
        value_expectation = next(
            exp for exp in SILVER_LAYER_EXPECTATIONS 
            if exp.expectation_type == "expect_column_values_to_be_between" 
            and exp.kwargs["column"] == "value"
        )
        
        assert value_expectation.kwargs["min_value"] == -100
        assert value_expectation.kwargs["max_value"] == 100
    
    def test_gold_layer_risk_categories(self):
        """Test Gold layer risk category expectations"""
        risk_category_expectation = next(
            exp for exp in GOLD_LAYER_EXPECTATIONS 
            if exp.expectation_type == "expect_column_values_to_be_in_set" 
            and exp.kwargs["column"] == "risk_category"
        )
        
        expected_categories = ["low", "medium", "high", "extreme"]
        assert risk_category_expectation.kwargs["value_set"] == expected_categories


class TestIntegrationValidation:
    """Integration tests for data validation"""
    
    def test_bronze_layer_sample_data_validation(self):
        """Test validation with sample Bronze layer data"""
        sample_data = pd.DataFrame({
            'id': [1, 2, 3],
            'source_system': ['satellite', 'ground_station', 'climate_model'],
            'ingestion_timestamp': [datetime.now(), datetime.now(), datetime.now()],
            'raw_data': ['{"temp": 25}', '{"temp": 26}', '{"temp": 27}'],
            'file_path': ['/path/1', '/path/2', '/path/3'],
            'checksum': ['abc123', 'def456', 'ghi789'],
            'metadata': ['{"source": "test"}', '{"source": "test"}', '{"source": "test"}'],
            'created_at': [datetime.now(), datetime.now(), datetime.now()]
        })
        
        with patch('src.validation.great_expectations_config._get_ge_config') as mock_get_ge_config:
            mock_ge_config = Mock()
            mock_ge_config.validate_dataframe.return_value = {
                "success": True,
                "statistics": {"evaluated_expectations": 5, "successful_expectations": 5},
                "results": []
            }
            mock_get_ge_config.return_value = mock_ge_config
            
            result = validate_bronze_layer(sample_data)
            
            assert result["success"] is True
            mock_ge_config.validate_dataframe.assert_called_once()
    
    def test_silver_layer_sample_data_validation(self):
        """Test validation with sample Silver layer data"""
        sample_data = pd.DataFrame({
            'measurement_id': [1, 2, 3],
            'location_id': ['loc1', 'loc2', 'loc3'],
            'measurement_type': ['temperature', 'humidity', 'pressure'],
            'value': [25.5, 60.0, 1013.25],
            'unit': ['celsius', 'percent', 'hpa'],
            'timestamp': [datetime.now(), datetime.now(), datetime.now()],
            'latitude': [40.7128, 34.0522, 51.5074],
            'longitude': [-74.0060, -118.2437, -0.1278],
            'elevation': [10.0, 71.0, 35.0],
            'source_system': ['satellite', 'ground_station', 'climate_model'],
            'quality_score': [0.95, 0.92, 0.88],
            'validation_status': ['validated', 'validated', 'validated'],
            'created_at': [datetime.now(), datetime.now(), datetime.now()],
            'updated_at': [datetime.now(), datetime.now(), datetime.now()]
        })
        
        with patch('src.validation.great_expectations_config._get_ge_config') as mock_get_ge_config:
            mock_ge_config = Mock()
            mock_ge_config.validate_dataframe.return_value = {
                "success": True,
                "statistics": {"evaluated_expectations": 5, "successful_expectations": 5},
                "results": []
            }
            mock_get_ge_config.return_value = mock_ge_config
            
            result = validate_silver_layer(sample_data)
            
            assert result["success"] is True
            mock_ge_config.validate_dataframe.assert_called_once()
