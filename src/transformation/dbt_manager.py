"""
dbt Manager for Climaris

This module provides utilities for managing dbt transformations
across the Medallion Architecture layers.
"""

import os
import subprocess
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class DbtManager:
    """Manager for dbt operations in Climaris"""
    
    def __init__(self, project_dir: str = "dbt", profiles_dir: Optional[str] = None):
        """
        Initialize dbt manager
        
        Args:
            project_dir: Path to dbt project directory
            profiles_dir: Path to dbt profiles directory
        """
        self.project_dir = Path(project_dir).resolve()
        self.profiles_dir = Path(profiles_dir).resolve() if profiles_dir else self.project_dir
        
        if not self.project_dir.exists():
            raise ValueError(f"dbt project directory does not exist: {self.project_dir}")
        
        if not self.profiles_dir.exists():
            raise ValueError(f"dbt profiles directory does not exist: {self.profiles_dir}")
        
        self.dbt_project_yml = self.project_dir / "dbt_project.yml"
        if not self.dbt_project_yml.exists():
            raise ValueError(f"dbt_project.yml not found in: {self.project_dir}")
    
    def _run_dbt_command(self, command: List[str], capture_output: bool = True) -> Dict[str, Any]:
        """
        Run a dbt command
        
        Args:
            command: List of command arguments
            capture_output: Whether to capture command output
            
        Returns:
            Dictionary with command results
        """
        try:
            env = os.environ.copy()
            env['DBT_PROFILES_DIR'] = str(self.profiles_dir)
            
            cmd = ['dbt'] + command
            logger.info(f"Running dbt command: {' '.join(cmd)}")
            
            if capture_output:
                result = subprocess.run(
                    cmd,
                    cwd=self.project_dir,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=300  # 5 minute timeout
                )
                
                return {
                    'success': result.returncode == 0,
                    'returncode': result.returncode,
                    'stdout': result.stdout,
                    'stderr': result.stderr,
                    'command': ' '.join(cmd)
                }
            else:
                result = subprocess.run(
                    cmd,
                    cwd=self.project_dir,
                    env=env,
                    timeout=300
                )
                
                return {
                    'success': result.returncode == 0,
                    'returncode': result.returncode,
                    'command': ' '.join(cmd)
                }
                
        except subprocess.TimeoutExpired:
            logger.error(f"dbt command timed out: {' '.join(command)}")
            return {
                'success': False,
                'error': 'Command timed out',
                'command': ' '.join(command)
            }
        except Exception as e:
            logger.error(f"dbt command failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'command': ' '.join(command)
            }
    
    def deps(self) -> Dict[str, Any]:
        """Install dbt dependencies"""
        return self._run_dbt_command(['deps'])
    
    def debug(self) -> Dict[str, Any]:
        """Run dbt debug to check configuration"""
        return self._run_dbt_command(['debug'])
    
    def run(self, models: Optional[List[str]] = None, target: str = "dev") -> Dict[str, Any]:
        """
        Run dbt models
        
        Args:
            models: List of model names to run (None for all)
            target: Target environment
            
        Returns:
            Dictionary with run results
        """
        command = ['run', '--target', target]
        
        if models:
            command.extend(['--models'] + models)
        
        return self._run_dbt_command(command)
    
    def test(self, models: Optional[List[str]] = None, target: str = "dev") -> Dict[str, Any]:
        """
        Run dbt tests
        
        Args:
            models: List of model names to test (None for all)
            target: Target environment
            
        Returns:
            Dictionary with test results
        """
        command = ['test', '--target', target]
        
        if models:
            command.extend(['--models'] + models)
        
        return self._run_dbt_command(command)
    
    def seed(self, target: str = "dev") -> Dict[str, Any]:
        """
        Run dbt seeds
        
        Args:
            target: Target environment
            
        Returns:
            Dictionary with seed results
        """
        return self._run_dbt_command(['seed', '--target', target])
    
    def snapshot(self, target: str = "dev") -> Dict[str, Any]:
        """
        Run dbt snapshots
        
        Args:
            target: Target environment
            
        Returns:
            Dictionary with snapshot results
        """
        return self._run_dbt_command(['snapshot', '--target', target])
    
    def docs_generate(self) -> Dict[str, Any]:
        """Generate dbt documentation"""
        return self._run_dbt_command(['docs', 'generate'])
    
    def docs_serve(self, port: int = 8080) -> Dict[str, Any]:
        """
        Serve dbt documentation
        
        Args:
            port: Port to serve documentation on
            
        Returns:
            Dictionary with serve results
        """
        return self._run_dbt_command(['docs', 'serve', '--port', str(port)], capture_output=False)
    
    def run_medallion_pipeline(self, target: str = "dev") -> Dict[str, Any]:
        """
        Run the complete Medallion Architecture pipeline
        
        Args:
            target: Target environment
            
        Returns:
            Dictionary with pipeline results
        """
        logger.info("Starting Medallion Architecture pipeline")
        
        results = {
            'start_time': datetime.now().isoformat(),
            'target': target,
            'steps': {}
        }
        
        # Step 1: Install dependencies
        logger.info("Step 1: Installing dbt dependencies")
        deps_result = self.deps()
        results['steps']['deps'] = deps_result
        
        if not deps_result['success']:
            logger.error("Failed to install dependencies")
            results['success'] = False
            results['error'] = 'Dependencies installation failed'
            return results
        
        # Step 2: Run staging models
        logger.info("Step 2: Running staging models")
        staging_result = self.run(['staging'], target)
        results['steps']['staging'] = staging_result
        
        if not staging_result['success']:
            logger.error("Failed to run staging models")
            results['success'] = False
            results['error'] = 'Staging models failed'
            return results
        
        # Step 3: Run Silver layer models
        logger.info("Step 3: Running Silver layer models")
        silver_result = self.run(['silver'], target)
        results['steps']['silver'] = silver_result
        
        if not silver_result['success']:
            logger.error("Failed to run Silver layer models")
            results['success'] = False
            results['error'] = 'Silver layer models failed'
            return results
        
        # Step 4: Test Silver layer
        logger.info("Step 4: Testing Silver layer")
        silver_test_result = self.test(['silver'], target)
        results['steps']['silver_tests'] = silver_test_result
        
        if not silver_test_result['success']:
            logger.warning("Silver layer tests failed")
        
        # Step 5: Run Gold layer models
        logger.info("Step 5: Running Gold layer models")
        gold_result = self.run(['gold'], target)
        results['steps']['gold'] = gold_result
        
        if not gold_result['success']:
            logger.error("Failed to run Gold layer models")
            results['success'] = False
            results['error'] = 'Gold layer models failed'
            return results
        
        # Step 6: Test Gold layer
        logger.info("Step 6: Testing Gold layer")
        gold_test_result = self.test(['gold'], target)
        results['steps']['gold_tests'] = gold_test_result
        
        if not gold_test_result['success']:
            logger.warning("Gold layer tests failed")
        
        # Step 7: Generate documentation
        logger.info("Step 7: Generating documentation")
        docs_result = self.docs_generate()
        results['steps']['docs'] = docs_result
        
        results['end_time'] = datetime.now().isoformat()
        results['success'] = True
        
        logger.info("Medallion Architecture pipeline completed successfully")
        return results
    
    def get_model_status(self, target: str = "dev") -> Dict[str, Any]:
        """
        Get status of dbt models
        
        Args:
            target: Target environment
            
        Returns:
            Dictionary with model status
        """
        return self._run_dbt_command(['ls', '--target', target, '--output', 'json'])
    
    def compile_models(self, models: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Compile dbt models without running them
        
        Args:
            models: List of model names to compile (None for all)
            
        Returns:
            Dictionary with compilation results
        """
        command = ['compile']
        
        if models:
            command.extend(['--models'] + models)
        
        return self._run_dbt_command(command)
    
    def show_model_sql(self, model_name: str) -> Dict[str, Any]:
        """
        Show compiled SQL for a specific model
        
        Args:
            model_name: Name of the model
            
        Returns:
            Dictionary with compiled SQL
        """
        return self._run_dbt_command(['show', '--models', model_name])


# Global dbt manager instance
dbt_manager = DbtManager()


def get_dbt_manager() -> DbtManager:
    """Get the global dbt manager instance"""
    return dbt_manager


def run_bronze_to_silver_transformation() -> Dict[str, Any]:
    """Run Bronze to Silver layer transformation"""
    return dbt_manager.run(['staging', 'silver'])


def run_silver_to_gold_transformation() -> Dict[str, Any]:
    """Run Silver to Gold layer transformation"""
    return dbt_manager.run(['gold'])


def run_complete_pipeline() -> Dict[str, Any]:
    """Run the complete Medallion Architecture pipeline"""
    return dbt_manager.run_medallion_pipeline()


def test_data_quality() -> Dict[str, Any]:
    """Run data quality tests"""
    return dbt_manager.test()
