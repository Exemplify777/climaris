"""
Admin Panel for Climaris

This module provides an admin panel for system management,
monitoring, and configuration.
"""

from flask import Flask, render_template, jsonify, request, redirect, url_for, flash
from flask_cors import CORS
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import sys
import os
from pathlib import Path

# Add src to Python path
src_path = str(Path(__file__).parent.parent)
sys.path.insert(0, src_path)

from data.database import DatabaseManager
from monitoring.alerting import AlertManager
from monitoring.performance import PerformanceMonitor
from monitoring.metrics import ClimateMetrics
from security.auth import AuthManager
from backup.backup_manager import BackupManager
from notifications.notification_manager import NotificationManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)
app.secret_key = 'your-secret-key-change-in-production'

# Initialize components
db_manager = DatabaseManager()
alert_manager = AlertManager()
performance_monitor = PerformanceMonitor()
climate_metrics = ClimateMetrics()
auth_manager = AuthManager()
backup_manager = BackupManager()
notification_manager = NotificationManager()

@app.route('/admin')
def admin_dashboard():
    """Admin dashboard page"""
    return render_template('admin/dashboard.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = auth_manager.authenticate_user(username, password)
        if user and user['role'] == 'admin':
            # Generate tokens
            tokens = auth_manager.generate_tokens(user)
            # Store in session (in production, use secure session management)
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials or insufficient permissions', 'error')
    
    return render_template('admin/login.html')

@app.route('/api/admin/overview')
def admin_overview():
    """Get admin overview data"""
    try:
        # System health
        current_metrics = performance_monitor.get_current_metrics()
        
        # Alert summary
        alert_summary = alert_manager.get_alert_summary(hours=24)
        
        # Backup status
        backup_status = backup_manager.get_backup_status()
        
        # Notification status
        notification_status = notification_manager.get_notification_status()
        
        # Database statistics
        db_stats = {
            'total_measurements': 0,
            'total_stations': 0,
            'total_alerts': 0,
            'data_quality_score': 0.0
        }
        
        try:
            # Get measurement count
            result = db_manager.execute_query(
                "SELECT COUNT(*) as count FROM bronze.climate_measurements",
                fetch=True
            )
            if result is not None and not result.empty:
                db_stats['total_measurements'] = int(result.iloc[0]['count'])
            
            # Get station count
            result = db_manager.execute_query(
                "SELECT COUNT(*) as count FROM bronze.climate_stations",
                fetch=True
            )
            if result is not None and not result.empty:
                db_stats['total_stations'] = int(result.iloc[0]['count'])
            
            # Get alert count
            result = db_manager.execute_query(
                "SELECT COUNT(*) as count FROM monitoring.system_alerts",
                fetch=True
            )
            if result is not None and not result.empty:
                db_stats['total_alerts'] = int(result.iloc[0]['count'])
            
        except Exception as e:
            logger.warning(f"Error getting database statistics: {e}")
        
        overview = {
            'system_health': {
                'cpu_usage': current_metrics.get('cpu_usage', 0),
                'memory_usage': current_metrics.get('memory_usage', 0),
                'disk_usage': current_metrics.get('disk_usage', 0),
                'status': 'healthy' if current_metrics.get('cpu_usage', 0) < 80 else 'warning'
            },
            'alerts': {
                'total_alerts': alert_summary['total_alerts'],
                'critical_alerts': alert_summary['by_severity'].get('critical', 0),
                'high_alerts': alert_summary['by_severity'].get('high', 0),
                'medium_alerts': alert_summary['by_severity'].get('medium', 0),
                'low_alerts': alert_summary['by_severity'].get('low', 0)
            },
            'database': db_stats,
            'backup': backup_status,
            'notifications': notification_status,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(overview)
        
    except Exception as e:
        logger.error(f"Error getting admin overview: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users')
def admin_users():
    """Get user management data"""
    try:
        users = auth_manager.list_users()
        
        return jsonify({
            'success': True,
            'data': users,
            'count': len(users)
        })
        
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        role = data.get('role', 'viewer')
        
        if not all([username, password, email]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        success = auth_manager.create_user(username, password, email, role)
        
        if success:
            return jsonify({'success': True, 'message': 'User created successfully'})
        else:
            return jsonify({'error': 'Failed to create user'}), 400
            
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users/<username>', methods=['PUT'])
def update_user(username):
    """Update user information"""
    try:
        data = request.get_json()
        
        success = auth_manager.update_user(username, **data)
        
        if success:
            return jsonify({'success': True, 'message': 'User updated successfully'})
        else:
            return jsonify({'error': 'Failed to update user'}), 400
            
    except Exception as e:
        logger.error(f"Error updating user: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users/<username>', methods=['DELETE'])
def delete_user(username):
    """Delete a user"""
    try:
        success = auth_manager.delete_user(username)
        
        if success:
            return jsonify({'success': True, 'message': 'User deleted successfully'})
        else:
            return jsonify({'error': 'Failed to delete user'}), 400
            
    except Exception as e:
        logger.error(f"Error deleting user: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/alerts')
def admin_alerts():
    """Get alerts management data"""
    try:
        hours = int(request.args.get('hours', 24))
        alerts = alert_manager.get_alert_history(hours)
        
        return jsonify({
            'success': True,
            'data': alerts,
            'count': len(alerts)
        })
        
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/backups')
def admin_backups():
    """Get backup management data"""
    try:
        backups = backup_manager.list_backups()
        
        return jsonify({
            'success': True,
            'data': backups,
            'count': len(backups)
        })
        
    except Exception as e:
        logger.error(f"Error getting backups: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/backups/create', methods=['POST'])
def create_backup():
    """Create a new backup"""
    try:
        data = request.get_json()
        backup_type = data.get('type', 'full')
        
        if backup_type == 'database':
            backup_path = backup_manager.create_database_backup('climaris')
        elif backup_type == 'files':
            backup_path = backup_manager.create_files_backup()
        elif backup_type == 'full':
            backup_path = backup_manager.create_full_backup()
        else:
            return jsonify({'error': 'Invalid backup type'}), 400
        
        if backup_path:
            return jsonify({
                'success': True,
                'message': 'Backup created successfully',
                'backup_path': backup_path
            })
        else:
            return jsonify({'error': 'Failed to create backup'}), 500
            
    except Exception as e:
        logger.error(f"Error creating backup: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/performance')
def admin_performance():
    """Get performance monitoring data"""
    try:
        hours = int(request.args.get('hours', 1))
        
        # Get performance summary
        performance_summary = performance_monitor.get_metrics_summary(hours)
        
        # Get recent metrics
        recent_metrics = performance_monitor.get_metrics_history(hours)
        
        # Get ML model performance
        ml_performance = climate_metrics.get_metrics_summary()
        
        performance_data = {
            'current_metrics': performance_monitor.get_current_metrics(),
            'summary': performance_summary,
            'recent_trends': {
                'cpu_usage': [m.value for m in recent_metrics if m.name == 'cpu_usage'],
                'memory_usage': [m.value for m in recent_metrics if m.name == 'memory_usage'],
                'timestamps': [m.timestamp.isoformat() for m in recent_metrics if m.name == 'cpu_usage']
            },
            'ml_metrics': ml_performance
        }
        
        return jsonify(performance_data)
        
    except Exception as e:
        logger.error(f"Error getting performance data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/database/stats')
def admin_database_stats():
    """Get database statistics"""
    try:
        stats = {}
        
        # Get table sizes
        table_sizes_query = """
        SELECT 
            schemaname,
            tablename,
            pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
            pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
        FROM pg_tables 
        WHERE schemaname IN ('bronze', 'silver', 'gold', 'ml', 'monitoring', 'auth')
        ORDER BY size_bytes DESC
        """
        
        result = db_manager.execute_query(table_sizes_query, fetch=True)
        if result is not None and not result.empty:
            stats['table_sizes'] = result.to_dict('records')
        
        # Get row counts
        row_counts = {}
        tables = [
            ('bronze', 'climate_stations'),
            ('bronze', 'climate_measurements'),
            ('silver', 'processed_climate_data'),
            ('gold', 'climate_risk_indicators'),
            ('gold', 'climate_statistics'),
            ('ml', 'ml_models'),
            ('ml', 'ml_predictions'),
            ('monitoring', 'system_alerts'),
            ('monitoring', 'data_ingestion_logs'),
            ('auth', 'users')
        ]
        
        for schema, table in tables:
            try:
                count_query = f"SELECT COUNT(*) as count FROM {schema}.{table}"
                result = db_manager.execute_query(count_query, fetch=True)
                if result is not None and not result.empty:
                    row_counts[f"{schema}.{table}"] = int(result.iloc[0]['count'])
            except Exception as e:
                logger.warning(f"Error getting row count for {schema}.{table}: {e}")
                row_counts[f"{schema}.{table}"] = 0
        
        stats['row_counts'] = row_counts
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        logger.error(f"Error getting database statistics: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/system/logs')
def admin_system_logs():
    """Get system logs"""
    try:
        log_type = request.args.get('type', 'all')
        limit = int(request.args.get('limit', 100))
        
        logs = []
        
        if log_type in ['all', 'ingestion']:
            # Get ingestion logs
            ingestion_query = f"""
            SELECT 
                ingestion_id,
                source_system,
                status,
                records_processed,
                records_successful,
                records_failed,
                start_time,
                end_time,
                duration_seconds,
                error_message
            FROM monitoring.data_ingestion_logs
            ORDER BY start_time DESC
            LIMIT {limit}
            """
            
            result = db_manager.execute_query(ingestion_query, fetch=True)
            if result is not None and not result.empty:
                logs.extend(result.to_dict('records'))
        
        if log_type in ['all', 'api']:
            # Get API access logs
            api_query = f"""
            SELECT 
                endpoint,
                method,
                status_code,
                response_time_ms,
                ip_address,
                created_at
            FROM monitoring.api_access_logs
            ORDER BY created_at DESC
            LIMIT {limit}
            """
            
            result = db_manager.execute_query(api_query, fetch=True)
            if result is not None and not result.empty:
                logs.extend(result.to_dict('records'))
        
        return jsonify({
            'success': True,
            'data': logs,
            'count': len(logs)
        })
        
    except Exception as e:
        logger.error(f"Error getting system logs: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/notifications/send', methods=['POST'])
def send_notification():
    """Send a test notification"""
    try:
        data = request.get_json()
        
        template_name = data.get('template', 'system_health_alert')
        recipients = data.get('recipients', ['admin@climaris.com'])
        priority = data.get('priority', 'medium')
        
        # Sample data for notification
        notification_data = {
            'component': 'Test Component',
            'metric': 'CPU Usage',
            'current_value': 75.5,
            'threshold': 80.0,
            'status': 'Warning',
            'timestamp': datetime.now().isoformat()
        }
        
        success = notification_manager.send_notification(
            template_name, notification_data, recipients
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Test notification sent successfully'
            })
        else:
            return jsonify({'error': 'Failed to send notification'}), 500
            
    except Exception as e:
        logger.error(f"Error sending notification: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/system/restart', methods=['POST'])
def restart_system():
    """Restart system services (placeholder)"""
    try:
        # This is a placeholder - in production, you would implement
        # actual service restart logic
        return jsonify({
            'success': True,
            'message': 'System restart initiated (placeholder)'
        })
        
    except Exception as e:
        logger.error(f"Error restarting system: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    logger.info("Starting Climaris Admin Panel...")
    app.run(host='0.0.0.0', port=5004, debug=True)
