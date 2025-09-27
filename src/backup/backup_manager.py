"""
Backup and Recovery Manager for Climaris

This module provides automated backup and recovery capabilities
for the Climaris platform.
"""

import logging
import os
import shutil
import gzip
import json
import subprocess
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
import schedule
import threading
import time

logger = logging.getLogger(__name__)

class BackupManager:
    """Manager for backup and recovery operations"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize backup manager
        
        Args:
            config: Backup configuration
        """
        self.config = config or self._get_default_config()
        self.backup_dir = Path(self.config['backup_directory'])
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Start backup scheduler
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("BackupManager initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default backup configuration"""
        return {
            'backup_directory': './backups',
            'retention_days': 30,
            'compression': True,
            'encryption': False,
            'encryption_key': None,
            'schedules': {
                'database': '0 2 * * *',  # Daily at 2 AM
                'files': '0 3 * * *',     # Daily at 3 AM
                'full': '0 0 * * 0'       # Weekly on Sunday
            },
            'databases': {
                'climaris': {
                    'host': 'localhost',
                    'port': 5432,
                    'username': 'climaris',
                    'password': 'climaris',
                    'database': 'climaris'
                }
            },
            'directories': [
                '/app/data',
                '/app/logs',
                '/app/config'
            ],
            'exclude_patterns': [
                '*.tmp',
                '*.log',
                '__pycache__',
                '.git'
            ]
        }
    
    def _run_scheduler(self):
        """Run backup scheduler"""
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"Error in backup scheduler: {e}")
                time.sleep(60)
    
    def create_database_backup(self, database_name: str) -> Optional[str]:
        """
        Create a database backup
        
        Args:
            database_name: Name of database to backup
            
        Returns:
            Path to backup file if successful, None otherwise
        """
        try:
            if database_name not in self.config['databases']:
                logger.error(f"Database '{database_name}' not configured")
                return None
            
            db_config = self.config['databases'][database_name]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"{database_name}_backup_{timestamp}.sql"
            backup_path = self.backup_dir / backup_filename
            
            # Create pg_dump command
            cmd = [
                'pg_dump',
                '-h', db_config['host'],
                '-p', str(db_config['port']),
                '-U', db_config['username'],
                '-d', db_config['database'],
                '-f', str(backup_path)
            ]
            
            # Set password via environment variable
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            # Run pg_dump
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"Database backup failed: {result.stderr}")
                return None
            
            # Compress if enabled
            if self.config['compression']:
                compressed_path = f"{backup_path}.gz"
                with open(backup_path, 'rb') as f_in:
                    with gzip.open(compressed_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                
                os.remove(backup_path)
                backup_path = Path(compressed_path)
            
            # Create backup metadata
            metadata = {
                'type': 'database',
                'database': database_name,
                'timestamp': datetime.now().isoformat(),
                'size': backup_path.stat().st_size,
                'compressed': self.config['compression'],
                'encrypted': self.config['encryption']
            }
            
            metadata_path = backup_path.with_suffix('.json')
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Database backup created: {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            logger.error(f"Error creating database backup: {e}")
            return None
    
    def create_files_backup(self) -> Optional[str]:
        """
        Create a files backup
        
        Returns:
            Path to backup file if successful, None otherwise
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"files_backup_{timestamp}.tar.gz"
            backup_path = self.backup_dir / backup_filename
            
            # Create tar command
            cmd = ['tar', '-czf', str(backup_path)]
            
            # Add directories
            for directory in self.config['directories']:
                if os.path.exists(directory):
                    cmd.append(directory)
            
            # Add exclude patterns
            for pattern in self.config['exclude_patterns']:
                cmd.extend(['--exclude', pattern])
            
            # Run tar
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"Files backup failed: {result.stderr}")
                return None
            
            # Create backup metadata
            metadata = {
                'type': 'files',
                'timestamp': datetime.now().isoformat(),
                'size': backup_path.stat().st_size,
                'directories': self.config['directories'],
                'exclude_patterns': self.config['exclude_patterns']
            }
            
            metadata_path = backup_path.with_suffix('.json')
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Files backup created: {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            logger.error(f"Error creating files backup: {e}")
            return None
    
    def create_full_backup(self) -> Optional[str]:
        """
        Create a full system backup
        
        Returns:
            Path to backup file if successful, None otherwise
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"full_backup_{timestamp}.tar.gz"
            backup_path = self.backup_dir / backup_filename
            
            # Create full backup directory
            full_backup_dir = self.backup_dir / f"full_backup_{timestamp}"
            full_backup_dir.mkdir(exist_ok=True)
            
            # Backup databases
            for db_name in self.config['databases']:
                db_backup = self.create_database_backup(db_name)
                if db_backup:
                    shutil.copy2(db_backup, full_backup_dir)
            
            # Backup files
            files_backup = self.create_files_backup()
            if files_backup:
                shutil.copy2(files_backup, full_backup_dir)
            
            # Create tar of full backup
            cmd = ['tar', '-czf', str(backup_path), str(full_backup_dir)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"Full backup failed: {result.stderr}")
                return None
            
            # Clean up temporary directory
            shutil.rmtree(full_backup_dir)
            
            # Create backup metadata
            metadata = {
                'type': 'full',
                'timestamp': datetime.now().isoformat(),
                'size': backup_path.stat().st_size,
                'databases': list(self.config['databases'].keys()),
                'directories': self.config['directories']
            }
            
            metadata_path = backup_path.with_suffix('.json')
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Full backup created: {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            logger.error(f"Error creating full backup: {e}")
            return None
    
    def restore_database(self, backup_path: str, database_name: str) -> bool:
        """
        Restore a database from backup
        
        Args:
            backup_path: Path to backup file
            database_name: Name of database to restore
            
        Returns:
            True if restore successful, False otherwise
        """
        try:
            if database_name not in self.config['databases']:
                logger.error(f"Database '{database_name}' not configured")
                return False
            
            db_config = self.config['databases'][database_name]
            backup_file = Path(backup_path)
            
            # Check if backup exists
            if not backup_file.exists():
                logger.error(f"Backup file not found: {backup_path}")
                return False
            
            # Decompress if needed
            if backup_file.suffix == '.gz':
                decompressed_path = backup_file.with_suffix('')
                with gzip.open(backup_file, 'rb') as f_in:
                    with open(decompressed_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                restore_file = decompressed_path
            else:
                restore_file = backup_file
            
            # Create restore command
            cmd = [
                'psql',
                '-h', db_config['host'],
                '-p', str(db_config['port']),
                '-U', db_config['username'],
                '-d', db_config['database'],
                '-f', str(restore_file)
            ]
            
            # Set password via environment variable
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            # Run psql
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"Database restore failed: {result.stderr}")
                return False
            
            # Clean up decompressed file if created
            if backup_file.suffix == '.gz' and restore_file.exists():
                os.remove(restore_file)
            
            logger.info(f"Database restored from: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error restoring database: {e}")
            return False
    
    def restore_files(self, backup_path: str, target_dir: str = None) -> bool:
        """
        Restore files from backup
        
        Args:
            backup_path: Path to backup file
            target_dir: Target directory for restore
            
        Returns:
            True if restore successful, False otherwise
        """
        try:
            backup_file = Path(backup_path)
            
            if not backup_file.exists():
                logger.error(f"Backup file not found: {backup_path}")
                return False
            
            # Use current directory if target not specified
            if target_dir is None:
                target_dir = '/app'
            
            # Create restore command
            cmd = ['tar', '-xzf', str(backup_file), '-C', target_dir]
            
            # Run tar
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"Files restore failed: {result.stderr}")
                return False
            
            logger.info(f"Files restored from: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error restoring files: {e}")
            return False
    
    def list_backups(self, backup_type: str = None) -> List[Dict[str, Any]]:
        """
        List available backups
        
        Args:
            backup_type: Type of backup to list (database, files, full)
            
        Returns:
            List of backup information
        """
        backups = []
        
        for backup_file in self.backup_dir.glob('*'):
            if backup_file.is_file() and not backup_file.name.endswith('.json'):
                metadata_file = backup_file.with_suffix('.json')
                
                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    if backup_type is None or metadata.get('type') == backup_type:
                        backups.append({
                            'filename': backup_file.name,
                            'path': str(backup_file),
                            'size': backup_file.stat().st_size,
                            'created': datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat(),
                            'metadata': metadata
                        })
        
        # Sort by creation time (newest first)
        backups.sort(key=lambda x: x['created'], reverse=True)
        
        return backups
    
    def cleanup_old_backups(self) -> int:
        """
        Clean up old backups based on retention policy
        
        Returns:
            Number of backups cleaned up
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=self.config['retention_days'])
            cleaned_count = 0
            
            for backup_file in self.backup_dir.glob('*'):
                if backup_file.is_file() and not backup_file.name.endswith('.json'):
                    file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
                    
                    if file_time < cutoff_date:
                        # Remove backup file and metadata
                        backup_file.unlink()
                        metadata_file = backup_file.with_suffix('.json')
                        if metadata_file.exists():
                            metadata_file.unlink()
                        
                        cleaned_count += 1
                        logger.info(f"Cleaned up old backup: {backup_file.name}")
            
            logger.info(f"Cleaned up {cleaned_count} old backups")
            return cleaned_count
            
        except Exception as e:
            logger.error(f"Error cleaning up old backups: {e}")
            return 0
    
    def setup_scheduled_backups(self):
        """Set up scheduled backups"""
        try:
            # Schedule database backups
            schedule.every().day.at("02:00").do(self.create_database_backup, 'climaris')
            
            # Schedule files backups
            schedule.every().day.at("03:00").do(self.create_files_backup)
            
            # Schedule full backups
            schedule.every().sunday.at("00:00").do(self.create_full_backup)
            
            # Schedule cleanup
            schedule.every().day.at("04:00").do(self.cleanup_old_backups)
            
            logger.info("Scheduled backups configured")
            
        except Exception as e:
            logger.error(f"Error setting up scheduled backups: {e}")
    
    def get_backup_status(self) -> Dict[str, Any]:
        """
        Get backup status information
        
        Returns:
            Dictionary with backup status
        """
        try:
            backups = self.list_backups()
            
            # Count by type
            type_counts = {}
            total_size = 0
            
            for backup in backups:
                backup_type = backup['metadata'].get('type', 'unknown')
                type_counts[backup_type] = type_counts.get(backup_type, 0) + 1
                total_size += backup['size']
            
            # Get latest backup of each type
            latest_backups = {}
            for backup in backups:
                backup_type = backup['metadata'].get('type', 'unknown')
                if backup_type not in latest_backups:
                    latest_backups[backup_type] = backup
            
            return {
                'total_backups': len(backups),
                'type_counts': type_counts,
                'total_size': total_size,
                'latest_backups': latest_backups,
                'retention_days': self.config['retention_days'],
                'backup_directory': str(self.backup_dir)
            }
            
        except Exception as e:
            logger.error(f"Error getting backup status: {e}")
            return {}
