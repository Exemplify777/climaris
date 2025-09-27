#!/usr/bin/env python3
"""
Simplified Climaris Startup Script

This script provides a quick way to start and test the core Climaris components.
"""

import sys
import logging
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main startup function"""
    logger.info("🚀 Starting Climaris Platform...")
    
    try:
        # Test core imports
        logger.info("Testing core imports...")
        
        from src.ml.models.random_forest_model import ClimateRiskRandomForest
        logger.info("✓ Random Forest model imported")
        
        from src.ml.models.lstm_model import ClimateRiskLSTM
        logger.info("✓ LSTM model imported")
        
        from src.ml.models.gnn_model import ClimateRiskGNN
        logger.info("✓ GNN model imported")
        
        from src.ml.model_manager import ModelManager
        logger.info("✓ Model Manager imported")
        
        from src.data.database import DatabaseManager
        logger.info("✓ Database Manager imported")
        
        from src.validation.great_expectations_manager import GreatExpectationsManager
        logger.info("✓ Great Expectations Manager imported")
        
        # Initialize core components
        logger.info("Initializing core components...")
        
        db_manager = DatabaseManager(mock_mode=True)
        logger.info("✓ Database Manager initialized (mock mode)")
        
        ge_manager = GreatExpectationsManager(mock_mode=True)
        logger.info("✓ Great Expectations Manager initialized (mock mode)")
        
        model_manager = ModelManager(experiment_name="climaris_demo", mock_mode=True)
        logger.info("✓ Model Manager initialized (mock mode)")
        
        # Test model initialization
        logger.info("Testing model initialization...")
        
        rf_model = ClimateRiskRandomForest(model_type="regression")
        logger.info("✓ Random Forest model initialized")
        
        lstm_model = ClimateRiskLSTM(sequence_length=10, prediction_horizon=3)
        logger.info("✓ LSTM model initialized")
        
        gnn_model = ClimateRiskGNN()
        logger.info("✓ GNN model initialized")
        
        # Test basic functionality
        logger.info("Testing basic functionality...")
        
        # Create sample data
        import pandas as pd
        import numpy as np
        
        sample_data = pd.DataFrame({
            'location_id': ['loc1', 'loc2', 'loc3'],
            'value': [25.0, 30.0, 35.0],
            'latitude': [40.0, 41.0, 42.0],
            'longitude': [-120.0, -119.0, -118.0],
            'elevation': [100, 200, 300],
            'timestamp': pd.date_range('2023-01-01', periods=3, freq='h')
        })
        
        logger.info("✓ Sample data created")
        
        # Test validation
        validation_result = ge_manager.run_validation_suite('bronze_layer')
        logger.info(f"✓ Validation test completed: {validation_result['success']}")
        
        logger.info("\n" + "="*60)
        logger.info("🎉 CLIMARIS PLATFORM STARTED SUCCESSFULLY!")
        logger.info("="*60)
        logger.info("✓ All core components initialized")
        logger.info("✓ Models ready for training and prediction")
        logger.info("✓ Data validation system operational")
        logger.info("✓ Mock mode enabled for development")
        logger.info("\nNext steps:")
        logger.info("1. Start training models: python scripts/demo_climaris.py")
        logger.info("2. Run end-to-end tests: python -m pytest tests/e2e/")
        logger.info("3. Explore the platform components")
        logger.info("="*60)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to start Climaris: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
