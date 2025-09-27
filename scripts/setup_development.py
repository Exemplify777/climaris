#!/usr/bin/env python3
"""
Development Environment Setup Script for Climaris

This script sets up the complete Climaris development environment including:
- Dependency checks
- Database initialization
- Component validation
- Test execution
"""

import sys
import os
import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from data.database import DatabaseManager
from validation.great_expectations_manager import GreatExpectationsManager
from ml.model_manager import ModelManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ClimarisSetup:
    """Setup manager for Climaris development environment"""
    
    def __init__(self):
        """Initialize the setup manager"""
        self.setup_status = {}
        self.required_packages = [
            'pandas', 'numpy', 'sqlalchemy', 'psycopg2-binary',
            'great-expectations', 'scikit-learn', 'mlflow'
        ]
    
    def check_python_version(self) -> bool:
        """Check if Python version is compatible"""
        logger.info("Checking Python version...")
        
        version = sys.version_info
        if version.major == 3 and version.minor >= 9:
            logger.info(f"Python {version.major}.{version.minor}.{version.micro} is compatible")
            self.setup_status['python_version'] = True
            return True
        else:
            logger.error(f"Python {version.major}.{version.minor}.{version.micro} is not compatible. Python 3.9+ required.")
            self.setup_status['python_version'] = False
            return False
    
    def check_dependencies(self) -> bool:
        """Check if required packages are installed"""
        logger.info("Checking required packages...")
        
        # Package name mapping for import
        package_imports = {
            'pandas': 'pandas',
            'numpy': 'numpy', 
            'sqlalchemy': 'sqlalchemy',
            'psycopg2-binary': 'psycopg2',
            'great-expectations': 'great_expectations',
            'scikit-learn': 'sklearn',
            'mlflow': 'mlflow'
        }
        
        missing_packages = []
        for package, import_name in package_imports.items():
            try:
                __import__(import_name)
                logger.info(f"✓ {package}")
            except ImportError:
                logger.warning(f"✗ {package} - not installed")
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"Missing packages: {', '.join(missing_packages)}")
            logger.info("Install missing packages with: pip install -r requirements/dev.txt")
            self.setup_status['dependencies'] = False
            return False
        else:
            logger.info("All required packages are installed")
            self.setup_status['dependencies'] = True
            return True
    
    def check_database_connection(self) -> bool:
        """Check database connectivity"""
        logger.info("Checking database connection...")
        
        try:
            db_manager = DatabaseManager()
            if db_manager.test_connection():
                logger.info("✓ Database connection successful")
                self.setup_status['database_connection'] = True
                return True
            else:
                logger.error("✗ Database connection failed")
                self.setup_status['database_connection'] = False
                return False
        except Exception as e:
            logger.error(f"✗ Database connection error: {e}")
            logger.info("Make sure PostgreSQL is running and accessible")
            self.setup_status['database_connection'] = False
            return False
    
    def validate_components(self) -> bool:
        """Validate core components"""
        logger.info("Validating core components...")
        
        try:
            # Test Great Expectations Manager
            ge_manager = GreatExpectationsManager()
            logger.info("✓ Great Expectations Manager initialized")
            
            # Test Model Manager
            model_manager = ModelManager()
            logger.info("✓ Model Manager initialized")
            
            self.setup_status['components'] = True
            return True
            
        except Exception as e:
            logger.error(f"✗ Component validation failed: {e}")
            self.setup_status['components'] = False
            return False
    
    def run_tests(self) -> bool:
        """Run the test suite"""
        logger.info("Running test suite...")
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', 'tests/unit/', '-v'],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent.parent
            )
            
            if result.returncode == 0:
                logger.info("✓ All tests passed")
                self.setup_status['tests'] = True
                return True
            else:
                logger.error(f"✗ Tests failed: {result.stderr}")
                self.setup_status['tests'] = False
                return False
                
        except Exception as e:
            logger.error(f"✗ Test execution failed: {e}")
            self.setup_status['tests'] = False
            return False
    
    def check_docker_services(self) -> bool:
        """Check if Docker services are available"""
        logger.info("Checking Docker services...")
        
        try:
            # Check if Docker is running
            result = subprocess.run(['docker', 'info'], capture_output=True, text=True)
            if result.returncode != 0:
                logger.warning("✗ Docker is not running or not accessible")
                self.setup_status['docker_services'] = False
                return False
            
            # Check if docker-compose is available
            result = subprocess.run(['docker-compose', '--version'], capture_output=True, text=True)
            if result.returncode != 0:
                logger.warning("✗ docker-compose is not available")
                self.setup_status['docker_services'] = False
                return False
            
            logger.info("✓ Docker services are available")
            self.setup_status['docker_services'] = True
            return True
            
        except FileNotFoundError:
            logger.warning("✗ Docker or docker-compose not found")
            self.setup_status['docker_services'] = False
            return False
    
    def print_setup_summary(self):
        """Print a summary of the setup status"""
        logger.info("\n" + "="*50)
        logger.info("CLIMARIS SETUP SUMMARY")
        logger.info("="*50)
        
        for component, status in self.setup_status.items():
            status_icon = "✓" if status else "✗"
            status_text = "PASSED" if status else "FAILED"
            logger.info(f"{status_icon} {component.replace('_', ' ').title()}: {status_text}")
        
        logger.info("="*50)
        
        if all(self.setup_status.values()):
            logger.info("🎉 Climaris development environment is ready!")
            logger.info("\nNext steps:")
            logger.info("1. Start services: docker-compose -f docker-compose.dev.yml up -d")
            logger.info("2. Initialize database: python scripts/init_database.py")
            logger.info("3. Run initial ingestion: python scripts/run_initial_ingestion.py")
        else:
            logger.info("⚠️  Some components need attention before proceeding")
            logger.info("\nFailed components:")
            for component, status in self.setup_status.items():
                if not status:
                    logger.info(f"  - {component.replace('_', ' ').title()}")
    
    def run_setup(self) -> bool:
        """Run the complete setup process"""
        logger.info("Starting Climaris development environment setup...")
        
        # Run all checks
        checks = [
            self.check_python_version,
            self.check_dependencies,
            self.check_docker_services,
            self.check_database_connection,
            self.validate_components,
            self.run_tests
        ]
        
        for check in checks:
            if not check():
                logger.error(f"Setup failed at: {check.__name__}")
                break
        
        # Print summary
        self.print_setup_summary()
        
        return all(self.setup_status.values())


def main():
    """Main function"""
    try:
        setup = ClimarisSetup()
        success = setup.run_setup()
        
        if success:
            logger.info("Setup completed successfully!")
            sys.exit(0)
        else:
            logger.error("Setup failed. Please address the issues above.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Setup failed with unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
