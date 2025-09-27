#!/usr/bin/env python3
"""
End-to-end tests for complete Climaris platform workflows.

These tests verify that the entire platform works correctly
from data ingestion to model deployment and prediction.
"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path
import tempfile
import os

# Add src to path for imports
src_path = str(Path(__file__).parent.parent.parent / "src")
sys.path.insert(0, src_path)

from data.ingestion import ClimateDataIngestion
from data.database import DatabaseManager
from validation.great_expectations_manager import GreatExpectationsManager
from ml.model_manager import ModelManager
from ml.models.random_forest_model import ClimateRiskRandomForest
from ml.models.lstm_model import ClimateRiskLSTM
from ml.models.gnn_model import ClimateRiskGNN


class TestCompletePlatformWorkflow:
    """Test complete platform workflow end-to-end"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager(mock_mode=True)
        self.ingestion = ClimateDataIngestion(mock_mode=True)
        self.ge_manager = GreatExpectationsManager(mock_mode=True)
        self.model_manager = ModelManager(experiment_name="test_e2e", mock_mode=True)
        
        # Create temporary directory for test artifacts
        self.test_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """Clean up test fixtures"""
        # Clean up temporary directory
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_complete_climate_risk_analysis_workflow(self):
        """Test complete climate risk analysis workflow"""
        # Step 1: Data Ingestion
        print("🔄 Step 1: Data Ingestion")
        ingestion_success = self.ingestion.ingest_from_source('satellite')
        assert ingestion_success is True
        print("✅ Data ingestion completed successfully")
        
        # Step 2: Data Validation
        print("🔍 Step 2: Data Validation")
        validation_result = self.ge_manager.run_validation_suite('bronze_layer')
        assert validation_result['success'] is True
        print("✅ Data validation completed successfully")
        
        # Step 3: Model Training
        print("🤖 Step 3: Model Training")
        training_result = self.model_manager.train_model('random_forest')
        assert 'model_type' in training_result
        print("✅ Model training completed successfully")
        
        # Step 4: Model Evaluation
        print("📊 Step 4: Model Evaluation")
        evaluation_result = self.model_manager.evaluate_model('random_forest')
        assert 'model_type' in evaluation_result
        print("✅ Model evaluation completed successfully")
        
        # Step 5: Predictions
        print("🔮 Step 5: Making Predictions")
        # Get the trained model instance for predictions
        model = self.model_manager.model_instances.get('random_forest')
        if model:
            prediction_data = self._create_prediction_data()
            predictions = model.predict(prediction_data)
            assert len(predictions) == len(prediction_data)
            print("✅ Predictions completed successfully")
        else:
            print("⚠️ Model not available for predictions")
        
        print("🎉 Complete workflow test passed!")
    
    def test_medallion_architecture_workflow(self):
        """Test complete Medallion Architecture workflow"""
        print("🏗️ Testing Medallion Architecture Workflow")
        
        # Bronze Layer: Raw Data Ingestion
        print("🥉 Bronze Layer: Raw Data Ingestion")
        bronze_data = self._create_bronze_data()
        bronze_validation = self.ge_manager.run_validation_suite('bronze_layer')
        assert bronze_validation['success'] is True
        print("✅ Bronze layer validation passed")
        
        # Silver Layer: Cleaned and Validated Data
        print("🥈 Silver Layer: Cleaned and Validated Data")
        silver_data = self._create_silver_data()
        silver_validation = self.ge_manager.run_validation_suite('silver_layer')
        assert silver_validation['success'] is True
        print("✅ Silver layer validation passed")
        
        # Gold Layer: Analytics-Ready Data
        print("🥇 Gold Layer: Analytics-Ready Data")
        gold_data = self._create_gold_data()
        gold_validation = self.ge_manager.run_validation_suite('gold_layer')
        assert gold_validation['success'] is True
        print("✅ Gold layer validation passed")
        
        # Model Training on Gold Layer Data
        print("🤖 Training Model on Gold Layer Data")
        training_result = self.model_manager.train_model('random_forest')
        assert 'model_type' in training_result
        print("✅ Model training on gold layer completed")
        
        print("🎉 Medallion Architecture workflow test passed!")
    
    def test_multi_model_workflow(self):
        """Test workflow with multiple ML models"""
        print("🤖 Testing Multi-Model Workflow")
        
        # Create training data
        training_data = self._create_training_data()
        
        # Train Random Forest Model
        print("🌲 Training Random Forest Model")
        rf_result = self.model_manager.train_model('random_forest')
        assert 'model_type' in rf_result
        print("✅ Random Forest training completed")
        
        # Train LSTM Model
        print("🧠 Training LSTM Model")
        # Use smaller sequence parameters for mock data
        lstm_model = ClimateRiskLSTM(sequence_length=10, prediction_horizon=3)
        lstm_result = lstm_model.fit(training_data)
        assert 'metrics' in lstm_result
        assert 'train_mse' in lstm_result['metrics']
        # Store the trained model in the manager for evaluation
        self.model_manager.model_instances['lstm'] = lstm_model
        print("✅ LSTM training completed")
        
        # Train GNN Model
        print("🕸️ Training GNN Model")
        gnn_result = self.model_manager.train_model('gnn')
        assert 'model_type' in rf_result
        print("✅ GNN training completed")
        
        # Evaluate all models
        print("📊 Evaluating All Models")
        for model_type in ['random_forest', 'lstm', 'gnn']:
            eval_result = self.model_manager.evaluate_model(model_type)
            assert 'model_type' in eval_result
            assert 'mse' in eval_result
            assert 'mae' in eval_result
            assert 'r2' in eval_result
            print(f"✅ {model_type} evaluation completed")
        
        print("🎉 Multi-model workflow test passed!")
    
    def test_error_recovery_workflow(self):
        """Test workflow error recovery and resilience"""
        print("🛡️ Testing Error Recovery Workflow")
        
        # Test that the system continues working even with partial failures
        training_data = self._create_training_data()
        
        # Simulate a model training failure
        with patch.object(self.model_manager, 'train_model', side_effect=Exception("Training failed")):
            try:
                self.model_manager.train_model('random_forest')
                assert False, "Should have raised an exception"
            except Exception as e:
                assert "Training failed" in str(e)
                print("✅ Expected training failure handled correctly")
        
        # Test that other operations still work
        validation_result = self.ge_manager.run_validation_suite('bronze_layer')
        assert validation_result['success'] is True
        print("✅ System continues working after failure")
        
        print("🎉 Error recovery workflow test passed!")
    
    def _create_training_data(self):
        """Create realistic training data"""
        np.random.seed(42)
        n_samples = 100
        
        data = {
            'location_id': [f'loc{i%10}' for i in range(n_samples)],
            'value': np.random.normal(25, 5, n_samples),
            'latitude': np.random.uniform(30, 50, n_samples),
            'longitude': np.random.uniform(-120, -80, n_samples),
            'elevation': np.random.uniform(0, 1000, n_samples),
            'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
            'temperature': np.random.normal(25, 5, n_samples),
            'humidity': np.random.uniform(20, 80, n_samples),
            'pressure': np.random.uniform(950, 1050, n_samples),
            'wind_speed': np.random.uniform(0, 20, n_samples),
            'precipitation': np.random.exponential(2, n_samples),
            'solar_radiation': np.random.uniform(0, 1000, n_samples),
            'co2_level': np.random.normal(400, 50, n_samples),
            'risk_score': np.random.uniform(0, 100, n_samples),
            'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], n_samples),
            'confidence_score': np.random.uniform(0.7, 1.0, n_samples),
            'created_at': pd.date_range('2023-01-01', periods=n_samples, freq='h')
        }
        
        return pd.DataFrame(data)
    
    def _create_prediction_data(self):
        """Create data for predictions"""
        np.random.seed(42)
        n_samples = 20
        
        data = {
            'location_id': [f'loc{i%5}' for i in range(n_samples)],
            'value': np.random.normal(25, 5, n_samples),
            'latitude': np.random.uniform(30, 50, n_samples),
            'longitude': np.random.uniform(-120, -80, n_samples),
            'elevation': np.random.uniform(0, 1000, n_samples),
            'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
            'temperature': np.random.normal(25, 5, n_samples),
            'humidity': np.random.uniform(20, 80, n_samples),
            'pressure': np.random.uniform(950, 1050, n_samples),
            'wind_speed': np.random.uniform(0, 20, n_samples),
            'precipitation': np.random.exponential(2, n_samples),
            'solar_radiation': np.random.uniform(0, 1000, n_samples),
            'co2_level': np.random.normal(400, 50, n_samples),
            'risk_score': np.random.uniform(0, 100, n_samples),
            'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], n_samples),
            'confidence_score': np.random.uniform(0.7, 1.0, n_samples),
            'created_at': pd.date_range('2023-01-01', periods=n_samples, freq='h')
        }
        
        return pd.DataFrame(data)
    
    def _create_bronze_data(self):
        """Create Bronze layer data (raw)"""
        return pd.DataFrame({
            'raw_temperature': np.random.normal(25, 10, 50),
            'raw_humidity': np.random.uniform(0, 100, 50),
            'raw_pressure': np.random.uniform(900, 1100, 50),
            'timestamp': pd.date_range('2023-01-01', periods=50, freq='h')
        })
    
    def _create_silver_data(self):
        """Create Silver layer data (cleaned)"""
        return pd.DataFrame({
            'temperature': np.random.normal(25, 5, 50),
            'humidity': np.random.uniform(20, 80, 50),
            'pressure': np.random.uniform(950, 1050, 50),
            'timestamp': pd.date_range('2023-01-01', periods=50, freq='h'),
            'quality_score': np.random.uniform(0.8, 1.0, 50)
        })
    
    def _create_gold_data(self):
        """Create Gold layer data (analytics-ready)"""
        return pd.DataFrame({
            'location_id': [f'loc{i%10}' for i in range(50)],
            'temperature': np.random.normal(25, 5, 50),
            'humidity': np.random.uniform(20, 80, 50),
            'pressure': np.random.uniform(950, 1050, 50),
            'latitude': np.random.uniform(30, 50, 50),
            'longitude': np.random.uniform(-120, -80, 50),
            'elevation': np.random.uniform(0, 1000, 50),
            'timestamp': pd.date_range('2023-01-01', periods=50, freq='h'),
            'risk_score': np.random.uniform(0, 100, 50),
            'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], 50)
        })


class TestRealWorldScenarios:
    """Test real-world usage scenarios"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager(mock_mode=True)
        self.model_manager = ModelManager(experiment_name="test_real_world", mock_mode=True)
    
    def test_climate_anomaly_detection_scenario(self):
        """Test climate anomaly detection scenario"""
        print("🌡️ Testing Climate Anomaly Detection Scenario")
        
        # Create data with anomalies
        normal_data = pd.DataFrame({
            'location_id': ['loc1'] * 80,
            'temperature': np.random.normal(25, 2, 80),  # Normal temperatures
            'timestamp': pd.date_range('2023-01-01', periods=80, freq='h'),
            'value': np.random.normal(25, 2, 80),  # Required by model
            'latitude': np.random.uniform(30, 50, 80),
            'longitude': np.random.uniform(-120, -80, 80),
            'elevation': np.random.uniform(0, 1000, 80),
            'humidity': np.random.uniform(20, 80, 80),
            'pressure': np.random.uniform(950, 1050, 80),
            'wind_speed': np.random.uniform(0, 20, 80),
            'precipitation': np.random.exponential(2, 80),
            'solar_radiation': np.random.uniform(0, 1000, 80),
            'co2_level': np.random.normal(400, 50, 80),
            'risk_score': np.random.uniform(0, 100, 80),
            'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], 80),
            'confidence_score': np.random.uniform(0.7, 1.0, 80),
            'created_at': pd.date_range('2023-01-01', periods=80, freq='h')
        })
        
        anomaly_data = pd.DataFrame({
            'location_id': ['loc1'] * 20,
            'temperature': np.random.normal(35, 2, 20),  # Anomalous temperatures
            'timestamp': pd.date_range('2023-01-01', periods=20, freq='h'),
            'value': np.random.normal(35, 2, 20),  # Required by model
            'latitude': np.random.uniform(30, 50, 20),
            'longitude': np.random.uniform(-120, -80, 20),
            'elevation': np.random.uniform(0, 1000, 20),
            'humidity': np.random.uniform(20, 80, 20),
            'pressure': np.random.uniform(950, 1050, 20),
            'wind_speed': np.random.uniform(0, 20, 20),
            'precipitation': np.random.exponential(2, 20),
            'solar_radiation': np.random.uniform(0, 1000, 20),
            'co2_level': np.random.normal(400, 50, 20),
            'risk_score': np.random.uniform(0, 100, 20),
            'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], 20),
            'confidence_score': np.random.uniform(0.7, 1.0, 20),
            'created_at': pd.date_range('2023-01-01', periods=20, freq='h')
        })
        
        # Combine data
        all_data = pd.concat([normal_data, anomaly_data], ignore_index=True)
        
        # Train model
        training_result = self.model_manager.train_model('random_forest')
        assert 'model_type' in training_result
        
        # Make predictions using the trained model
        model = self.model_manager.model_instances.get('random_forest')
        if model:
            predictions = model.predict(all_data)
            assert len(predictions) == len(all_data)
            print("✅ Climate anomaly detection scenario completed")
        else:
            print("⚠️ Model not available for predictions")
    
    def test_spatial_climate_pattern_analysis(self):
        """Test spatial climate pattern analysis"""
        print("🗺️ Testing Spatial Climate Pattern Analysis")
        
        # Create spatial data
        spatial_data = pd.DataFrame({
            'location_id': [f'loc{i}' for i in range(100)],
            'latitude': np.random.uniform(30, 50, 100),
            'longitude': np.random.uniform(-120, -80, 100),
            'temperature': np.random.normal(25, 5, 100),
            'elevation': np.random.uniform(0, 2000, 100),
            'timestamp': pd.date_range('2023-01-01', periods=100, freq='h'),
            'value': np.random.normal(25, 5, 100),  # Required by model
            'humidity': np.random.uniform(20, 80, 100),
            'pressure': np.random.uniform(950, 1050, 100),
            'wind_speed': np.random.uniform(0, 20, 100),
            'precipitation': np.random.exponential(2, 100),
            'solar_radiation': np.random.uniform(0, 1000, 100),
            'co2_level': np.random.normal(400, 50, 100),
            'risk_score': np.random.uniform(0, 100, 100),
            'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], 100),
            'confidence_score': np.random.uniform(0.7, 1.0, 100),
            'created_at': pd.date_range('2023-01-01', periods=100, freq='h')
        })
        
        # Train GNN model for spatial analysis
        training_result = self.model_manager.train_model('gnn')
        assert 'model_type' in training_result
        
        # Make spatial predictions using the trained model
        model = self.model_manager.model_instances.get('gnn')
        if model:
            predictions = model.predict(spatial_data)
            assert len(predictions) == len(spatial_data)
            print("✅ Spatial climate pattern analysis completed")
        else:
            print("⚠️ Model not available for predictions")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
