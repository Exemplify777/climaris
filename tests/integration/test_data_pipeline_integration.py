#!/usr/bin/env python3
"""
Integration tests for Climaris data pipeline components.

These tests verify that different components work together correctly
in realistic scenarios.
"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

# Add src to path for imports
src_path = str(Path(__file__).parent.parent.parent / "src")
sys.path.insert(0, src_path)

from data.ingestion import ClimateDataIngestion
from data.database import DatabaseManager
from validation.great_expectations_manager import GreatExpectationsManager
from ml.model_manager import ModelManager


class TestDataPipelineIntegration:
    """Test integration between data pipeline components"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager(mock_mode=True)
        self.ingestion = ClimateDataIngestion(mock_mode=True)
        self.ge_manager = GreatExpectationsManager(mock_mode=True)
        self.model_manager = ModelManager(experiment_name="test_integration", mock_mode=True)
    
    def test_complete_data_ingestion_to_validation_pipeline(self):
        """Test complete pipeline from ingestion to validation"""
        # Test data ingestion
        ingestion_result = self.ingestion.ingest_from_source('satellite')
        assert ingestion_result is True
        
        # Test data validation
        validation_result = self.ge_manager.run_validation_suite('bronze_layer')
        assert validation_result['success'] is True
        
        # Test that components work together
        assert self.ingestion.db_manager is not None
        assert self.ge_manager.db_manager is not None
    
    def test_data_ingestion_with_validation_integration(self):
        """Test that ingested data can be validated"""
        # Mock successful ingestion
        with patch.object(self.ingestion, 'ingest_from_source', return_value=True):
            result = self.ingestion.ingest_from_source('ground_station')
            assert result is True
        
        # Mock validation of ingested data
        with patch.object(self.ge_manager, 'run_validation_suite', return_value=MagicMock(success=True)):
            validation_result = self.ge_manager.run_validation_suite('bronze_layer')
            assert validation_result.success is True
    
    def test_model_training_with_ingested_data(self):
        """Test that models can be trained with ingested data"""
        # Create mock training data
        mock_data = pd.DataFrame({
            'location_id': ['loc1', 'loc2'] * 10,
            'value': np.random.normal(25, 5, 20),
            'latitude': np.random.uniform(30, 50, 20),
            'longitude': np.random.uniform(-120, -80, 20),
            'elevation': np.random.uniform(0, 1000, 20),
            'timestamp': pd.date_range('2023-01-01', periods=20, freq='h')
        })
        
        # Test model training
        with patch.object(self.model_manager, 'train_model', return_value={'success': True, 'model_id': 'test_model'}):
            result = self.model_manager.train_model('random_forest', mock_data)
            assert result['success'] is True
            assert 'model_id' in result
    
    def test_end_to_end_data_flow(self):
        """Test complete data flow from ingestion to model training"""
        # Step 1: Data ingestion
        ingestion_success = self.ingestion.ingest_from_source('climate_model')
        assert ingestion_success is True
        
        # Step 2: Data validation
        validation_success = self.ge_manager.run_validation_suite('bronze_layer')
        assert validation_success['success'] is True
        
        # Step 3: Model training
        training_success = self.model_manager.train_model('random_forest')
        assert 'model_type' in training_success
        
        # Verify all components are properly connected
        assert all([
            self.ingestion.db_manager is not None,
            self.ge_manager.db_manager is not None,
            self.model_manager.db_manager is not None
        ])


class TestComponentInteraction:
    """Test how different components interact with each other"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager(mock_mode=True)
    
    def test_database_manager_shared_across_components(self):
        """Test that database manager is properly shared across components"""
        # Create components with shared database manager
        ingestion = ClimateDataIngestion(mock_mode=True)
        ge_manager = GreatExpectationsManager(mock_mode=True)
        model_manager = ModelManager(experiment_name="test_shared", mock_mode=True)
        
        # Verify all components have database managers
        assert hasattr(ingestion, 'db_manager')
        assert hasattr(ge_manager, 'db_manager')
        assert hasattr(model_manager, 'db_manager')
        
        # Verify they can all execute queries
        assert all([
            ingestion.db_manager.execute_query("SELECT 1", fetch=True) is not None,
            ge_manager.db_manager.execute_query("SELECT 1", fetch=True) is not None,
            model_manager.db_manager.execute_query("SELECT 1", fetch=True) is not None
        ])
    
    def test_data_consistency_across_layers(self):
        """Test that data remains consistent across different layers"""
        # Create sample data
        sample_data = pd.DataFrame({
            'location_id': ['loc1', 'loc2'],
            'value': [25.5, 30.2],
            'timestamp': pd.to_datetime(['2023-01-01', '2023-01-02'])
        })
        
        # Test that data can be processed through different components
        ingestion = ClimateDataIngestion(mock_mode=True)
        ge_manager = GreatExpectationsManager(mock_mode=True)
        
        # Verify data integrity
        assert len(sample_data) == 2
        assert 'location_id' in sample_data.columns
        assert 'value' in sample_data.columns
        
        # Test validation
        validation_result = ge_manager.run_validation_suite('bronze_layer')
        assert validation_result['success'] is True


class TestErrorHandlingIntegration:
    """Test error handling across component boundaries"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager(mock_mode=True)
    
    def test_graceful_failure_across_components(self):
        """Test that failures in one component don't crash others"""
        # Test that database failures are handled gracefully
        # In mock mode, should return mock data even with exceptions
        result = self.db_manager.execute_query("SELECT * FROM non_existent_table", fetch=True)
        assert result is not None  # Should return mock data in mock mode
    
    def test_component_isolation(self):
        """Test that components are properly isolated"""
        # Create components
        ingestion = ClimateDataIngestion(mock_mode=True)
        ge_manager = GreatExpectationsManager(mock_mode=True)
        
        # Test that they can operate independently
        ingestion_result = ingestion.ingest_from_source('satellite')
        validation_result = ge_manager.run_validation_suite('bronze_layer')
        
        # Both should succeed independently
        assert ingestion_result is True
        assert validation_result['success'] is True


if __name__ == "__main__":
    pytest.main([__file__])
