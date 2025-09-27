"""
Great Expectations Configuration for Climaris

This module provides configuration and utilities for data validation
using Great Expectations across the Medallion Architecture layers.
"""

import os
import logging
from typing import Dict, Any, Optional
from great_expectations.core.batch import RuntimeBatchRequest
from great_expectations.data_context import BaseDataContext
from great_expectations.data_context.types.base import DataContextConfig
# GeCloudIdentifier import removed - not available in this version
from great_expectations.core import ExpectationConfiguration
from great_expectations.execution_engine import PandasExecutionEngine
from great_expectations.validator.validator import Validator

logger = logging.getLogger(__name__)


class GreatExpectationsConfig:
    """Configuration manager for Great Expectations"""
    
    def __init__(self, data_context_path: Optional[str] = None):
        """
        Initialize Great Expectations configuration
        
        Args:
            data_context_path: Path to Great Expectations data context
        """
        self.data_context_path = data_context_path or "./great_expectations"
        # Convert to absolute path if relative
        if not os.path.isabs(self.data_context_path):
            self.data_context_path = os.path.abspath(self.data_context_path)
        self.context: Optional[BaseDataContext] = None
        self._initialize_context()
    
    def _initialize_context(self):
        """Initialize the Great Expectations data context"""
        try:
            if os.path.exists(self.data_context_path):
                # For existing context, we need to provide a project_config
                config = self._create_config()
                self.context = BaseDataContext(project_config=config, context_root_dir=self.data_context_path)
                logger.info(f"Loaded existing Great Expectations context from {self.data_context_path}")
            else:
                self.context = self._create_new_context()
                logger.info(f"Created new Great Expectations context at {self.data_context_path}")
        except Exception as e:
            logger.error(f"Failed to initialize Great Expectations context: {e}")
            raise
    
    def _create_config(self) -> DataContextConfig:
        """Create Great Expectations data context configuration"""
        return DataContextConfig(
            config_version=3.0,
            plugins_directory=None,
            config_variables_file_path=None,
            stores={
                "expectations_store": {
                    "class_name": "ExpectationsStore",
                    "store_backend": {
                        "class_name": "TupleFilesystemStoreBackend",
                        "base_directory": os.path.join(self.data_context_path, "expectations")
                    }
                },
                "validations_store": {
                    "class_name": "ValidationsStore",
                    "store_backend": {
                        "class_name": "TupleFilesystemStoreBackend",
                        "base_directory": os.path.join(self.data_context_path, "validations")
                    }
                },
                "evaluation_parameter_store": {
                    "class_name": "EvaluationParameterStore",
                    "store_backend": {
                        "class_name": "TupleFilesystemStoreBackend",
                        "base_directory": os.path.join(self.data_context_path, "evaluation_parameters")
                    }
                },
                "checkpoint_store": {
                    "class_name": "CheckpointStore",
                    "store_backend": {
                        "class_name": "TupleFilesystemStoreBackend",
                        "base_directory": os.path.join(self.data_context_path, "checkpoints")
                    }
                }
            },
            expectations_store_name="expectations_store",
            validations_store_name="validations_store",
            evaluation_parameter_store_name="evaluation_parameter_store",
            checkpoint_store_name="checkpoint_store",
            data_docs_sites={
                "local_site": {
                    "class_name": "SiteBuilder",
                    "store_backend": {
                        "class_name": "TupleFilesystemStoreBackend",
                        "base_directory": os.path.join(self.data_context_path, "uncommitted/data_docs/local_site")
                    },
                    "site_index_builder": {
                        "class_name": "DefaultSiteIndexBuilder"
                    }
                }
            },
            validation_operators={
                "action_list_operator": {
                    "class_name": "ActionListValidationOperator",
                    "action_list": [
                        {
                            "name": "store_validation_result",
                            "action": {
                                "class_name": "StoreValidationResultAction"
                            }
                        },
                        {
                            "name": "store_evaluation_params",
                            "action": {
                                "class_name": "StoreEvaluationParametersAction"
                            }
                        },
                        {
                            "name": "update_data_docs",
                            "action": {
                                "class_name": "UpdateDataDocsAction"
                            }
                        }
                    ]
                }
            }
        )
    
    def _create_new_context(self) -> BaseDataContext:
        """Create a new Great Expectations data context"""
        config = self._create_config()
        return BaseDataContext(project_config=config, context_root_dir=self.data_context_path)
    
    def create_expectation_suite(self, suite_name: str, expectations: list) -> bool:
        """
        Create an expectation suite
        
        Args:
            suite_name: Name of the expectation suite
            expectations: List of expectation configurations
            
        Returns:
            True if suite was created successfully
        """
        try:
            suite = self.context.create_expectation_suite(
                expectation_suite_name=suite_name,
                overwrite_existing=True
            )
            
            for expectation_config in expectations:
                suite.add_expectation(expectation_config)
            
            self.context.save_expectation_suite(suite)
            logger.info(f"Created expectation suite: {suite_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create expectation suite {suite_name}: {e}")
            return False
    
    def validate_dataframe(self, df, suite_name: str, batch_kwargs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Validate a pandas DataFrame against an expectation suite
        
        Args:
            df: Pandas DataFrame to validate
            suite_name: Name of the expectation suite to use
            batch_kwargs: Additional batch arguments
            
        Returns:
            Validation results dictionary
        """
        try:
            # Create batch request
            batch_request = RuntimeBatchRequest(
                datasource_name="pandas_datasource",
                data_connector_name="default_runtime_data_connector_name",
                data_asset_name="climaris_data",
                runtime_parameters={"batch_data": df},
                batch_identifiers={"default_identifier_name": "default_identifier"}
            )
            
            # Get validator
            validator = self.context.get_validator(
                batch_request=batch_request,
                expectation_suite_name=suite_name
            )
            
            # Run validation
            results = validator.validate()
            
            # Process results
            validation_results = {
                "success": results.success,
                "statistics": results.statistics,
                "results": [
                    {
                        "expectation_type": result.expectation_config.expectation_type,
                        "success": result.success,
                        "kwargs": result.expectation_config.kwargs
                    }
                    for result in results.run_results
                ]
            }
            
            logger.info(f"Validation completed for {suite_name}: {validation_results['success']}")
            return validation_results
            
        except Exception as e:
            logger.error(f"Validation failed for {suite_name}: {e}")
            return {"success": False, "error": str(e)}


# Predefined expectation suites for Medallion Architecture layers
BRONZE_LAYER_EXPECTATIONS = [
    ExpectationConfiguration(
        expectation_type="expect_table_columns_to_match_ordered_list",
        kwargs={
            "column_list": [
                "id", "source_system", "ingestion_timestamp", "raw_data", 
                "file_path", "checksum", "metadata", "created_at"
            ]
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_table_row_count_to_be_between",
        kwargs={"min_value": 1, "max_value": None}
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_not_be_null",
        kwargs={"column": "ingestion_timestamp"}
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_in_set",
        kwargs={
            "column": "source_system",
            "value_set": ["satellite", "ground_station", "climate_model", "external_api"]
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_json_parseable",
        kwargs={"column": "raw_data"}
    )
]

SILVER_LAYER_EXPECTATIONS = [
    ExpectationConfiguration(
        expectation_type="expect_table_columns_to_match_ordered_list",
        kwargs={
            "column_list": [
                "measurement_id", "location_id", "measurement_type", "value", 
                "unit", "timestamp", "latitude", "longitude", "elevation",
                "source_system", "quality_score", "validation_status", 
                "created_at", "updated_at"
            ]
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_between",
        kwargs={
            "column": "value",
            "min_value": -100,
            "max_value": 100
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_between",
        kwargs={
            "column": "latitude",
            "min_value": -90,
            "max_value": 90
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_between",
        kwargs={
            "column": "longitude",
            "min_value": -180,
            "max_value": 180
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_between",
        kwargs={
            "column": "quality_score",
            "min_value": 0.0,
            "max_value": 1.0
        }
    )
]

GOLD_LAYER_EXPECTATIONS = [
    ExpectationConfiguration(
        expectation_type="expect_table_columns_to_match_ordered_list",
        kwargs={
            "column_list": [
                "indicator_id", "location_id", "risk_type", "risk_score",
                "risk_category", "confidence_level", "calculation_date",
                "geometry", "metadata", "created_at"
            ]
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_between",
        kwargs={
            "column": "risk_score",
            "min_value": 0.0,
            "max_value": 100.0
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_between",
        kwargs={
            "column": "confidence_level",
            "min_value": 0.0,
            "max_value": 1.0
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_in_set",
        kwargs={
            "column": "risk_category",
            "value_set": ["low", "medium", "high", "extreme"]
        }
    ),
    ExpectationConfiguration(
        expectation_type="expect_column_values_to_be_in_set",
        kwargs={
            "column": "risk_type",
            "value_set": ["drought", "flood", "heat_wave", "storm", "wildfire"]
        }
    )
]


# Global Great Expectations configuration instance
ge_config = None


def _get_ge_config():
    """Get or create the global Great Expectations configuration instance"""
    global ge_config
    if ge_config is None:
        ge_config = GreatExpectationsConfig()
    return ge_config


def get_ge_config() -> GreatExpectationsConfig:
    """Get the global Great Expectations configuration instance"""
    return _get_ge_config()


def validate_bronze_layer(df) -> Dict[str, Any]:
    """Validate Bronze layer data"""
    return _get_ge_config().validate_dataframe(df, "bronze.climate_data", BRONZE_LAYER_EXPECTATIONS)


def validate_silver_layer(df) -> Dict[str, Any]:
    """Validate Silver layer data"""
    return _get_ge_config().validate_dataframe(df, "silver.climate_measurements", SILVER_LAYER_EXPECTATIONS)


def validate_gold_layer(df) -> Dict[str, Any]:
    """Validate Gold layer data"""
    return _get_ge_config().validate_dataframe(df, "gold.climate_risk_indicators", GOLD_LAYER_EXPECTATIONS)
