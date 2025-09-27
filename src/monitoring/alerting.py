"""
Alerting System for Climaris

This module provides alerting capabilities for data quality issues,
system health problems, and climate risk indicators.
"""

import logging
import smtplib
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests

logger = logging.getLogger(__name__)

class AlertManager:
    """Manager for handling alerts and notifications"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the alert manager
        
        Args:
            config: Configuration dictionary for alerting
        """
        self.config = config or self._get_default_config()
        self.alert_history = []
        self.alert_rules = self._load_alert_rules()
        logger.info("AlertManager initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration for alerting"""
        return {
            'email': {
                'enabled': False,
                'smtp_server': 'localhost',
                'smtp_port': 587,
                'username': '',
                'password': '',
                'from_address': 'alerts@climaris.com',
                'to_addresses': ['admin@climaris.com']
            },
            'slack': {
                'enabled': False,
                'webhook_url': '',
                'channel': '#alerts'
            },
            'webhook': {
                'enabled': False,
                'url': '',
                'headers': {}
            }
        }
    
    def _load_alert_rules(self) -> Dict[str, Any]:
        """Load alert rules and thresholds"""
        return {
            'data_quality': {
                'quality_score_threshold': 0.7,
                'missing_data_threshold': 0.1,
                'anomaly_threshold': 3.0  # Standard deviations
            },
            'system_health': {
                'cpu_usage_threshold': 80.0,
                'memory_usage_threshold': 85.0,
                'disk_usage_threshold': 90.0,
                'response_time_threshold': 5.0  # seconds
            },
            'climate_risk': {
                'extreme_temperature_threshold': 40.0,  # Celsius
                'extreme_precipitation_threshold': 100.0,  # mm/day
                'high_wind_threshold': 30.0,  # m/s
                'risk_score_threshold': 0.8
            },
            'data_ingestion': {
                'failure_rate_threshold': 0.05,  # 5%
                'delay_threshold': 3600,  # 1 hour in seconds
                'volume_drop_threshold': 0.5  # 50% drop
            }
        }
    
    def check_data_quality_alert(self, quality_score: float, 
                                measurement_count: int) -> Optional[Dict[str, Any]]:
        """
        Check if data quality alert should be triggered
        
        Args:
            quality_score: Overall data quality score (0-1)
            measurement_count: Number of measurements processed
            
        Returns:
            Alert dictionary if triggered, None otherwise
        """
        threshold = self.alert_rules['data_quality']['quality_score_threshold']
        
        if quality_score < threshold:
            alert = {
                'type': 'data_quality',
                'severity': 'high' if quality_score < 0.5 else 'medium',
                'title': 'Data Quality Alert',
                'message': f'Data quality score {quality_score:.2f} is below threshold {threshold}',
                'details': {
                    'quality_score': quality_score,
                    'threshold': threshold,
                    'measurement_count': measurement_count,
                    'timestamp': datetime.now().isoformat()
                }
            }
            return alert
        
        return None
    
    def check_system_health_alert(self, metrics: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Check if system health alerts should be triggered
        
        Args:
            metrics: Dictionary of system metrics
            
        Returns:
            List of triggered alerts
        """
        alerts = []
        rules = self.alert_rules['system_health']
        
        # Check CPU usage
        if 'cpu_usage' in metrics and metrics['cpu_usage'] > rules['cpu_usage_threshold']:
            alerts.append({
                'type': 'system_health',
                'severity': 'high' if metrics['cpu_usage'] > 95 else 'medium',
                'title': 'High CPU Usage Alert',
                'message': f'CPU usage {metrics["cpu_usage"]:.1f}% exceeds threshold {rules["cpu_usage_threshold"]}%',
                'details': {
                    'metric': 'cpu_usage',
                    'value': metrics['cpu_usage'],
                    'threshold': rules['cpu_usage_threshold'],
                    'timestamp': datetime.now().isoformat()
                }
            })
        
        # Check memory usage
        if 'memory_usage' in metrics and metrics['memory_usage'] > rules['memory_usage_threshold']:
            alerts.append({
                'type': 'system_health',
                'severity': 'high' if metrics['memory_usage'] > 95 else 'medium',
                'title': 'High Memory Usage Alert',
                'message': f'Memory usage {metrics["memory_usage"]:.1f}% exceeds threshold {rules["memory_usage_threshold"]}%',
                'details': {
                    'metric': 'memory_usage',
                    'value': metrics['memory_usage'],
                    'threshold': rules['memory_usage_threshold'],
                    'timestamp': datetime.now().isoformat()
                }
            })
        
        # Check disk usage
        if 'disk_usage' in metrics and metrics['disk_usage'] > rules['disk_usage_threshold']:
            alerts.append({
                'type': 'system_health',
                'severity': 'high' if metrics['disk_usage'] > 95 else 'medium',
                'title': 'High Disk Usage Alert',
                'message': f'Disk usage {metrics["disk_usage"]:.1f}% exceeds threshold {rules["disk_usage_threshold"]}%',
                'details': {
                    'metric': 'disk_usage',
                    'value': metrics['disk_usage'],
                    'threshold': rules['disk_usage_threshold'],
                    'timestamp': datetime.now().isoformat()
                }
            })
        
        return alerts
    
    def check_climate_risk_alert(self, risk_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Check if climate risk alerts should be triggered
        
        Args:
            risk_data: Dictionary containing climate risk data
            
        Returns:
            List of triggered alerts
        """
        alerts = []
        rules = self.alert_rules['climate_risk']
        
        # Check extreme temperature
        if 'temperature' in risk_data and risk_data['temperature'] > rules['extreme_temperature_threshold']:
            alerts.append({
                'type': 'climate_risk',
                'severity': 'critical',
                'title': 'Extreme Temperature Alert',
                'message': f'Extreme temperature {risk_data["temperature"]:.1f}°C detected',
                'details': {
                    'location': risk_data.get('location', 'Unknown'),
                    'temperature': risk_data['temperature'],
                    'threshold': rules['extreme_temperature_threshold'],
                    'timestamp': datetime.now().isoformat()
                }
            })
        
        # Check extreme precipitation
        if 'precipitation' in risk_data and risk_data['precipitation'] > rules['extreme_precipitation_threshold']:
            alerts.append({
                'type': 'climate_risk',
                'severity': 'critical',
                'title': 'Extreme Precipitation Alert',
                'message': f'Extreme precipitation {risk_data["precipitation"]:.1f}mm/day detected',
                'details': {
                    'location': risk_data.get('location', 'Unknown'),
                    'precipitation': risk_data['precipitation'],
                    'threshold': rules['extreme_precipitation_threshold'],
                    'timestamp': datetime.now().isoformat()
                }
            })
        
        # Check high wind
        if 'wind_speed' in risk_data and risk_data['wind_speed'] > rules['high_wind_threshold']:
            alerts.append({
                'type': 'climate_risk',
                'severity': 'high',
                'title': 'High Wind Alert',
                'message': f'High wind speed {risk_data["wind_speed"]:.1f}m/s detected',
                'details': {
                    'location': risk_data.get('location', 'Unknown'),
                    'wind_speed': risk_data['wind_speed'],
                    'threshold': rules['high_wind_threshold'],
                    'timestamp': datetime.now().isoformat()
                }
            })
        
        # Check risk score
        if 'risk_score' in risk_data and risk_data['risk_score'] > rules['risk_score_threshold']:
            alerts.append({
                'type': 'climate_risk',
                'severity': 'high',
                'title': 'High Climate Risk Alert',
                'message': f'High climate risk score {risk_data["risk_score"]:.2f} detected',
                'details': {
                    'location': risk_data.get('location', 'Unknown'),
                    'risk_score': risk_data['risk_score'],
                    'threshold': rules['risk_score_threshold'],
                    'timestamp': datetime.now().isoformat()
                }
            })
        
        return alerts
    
    def send_alert(self, alert: Dict[str, Any]) -> bool:
        """
        Send an alert through configured channels
        
        Args:
            alert: Alert dictionary to send
            
        Returns:
            True if alert was sent successfully
        """
        try:
            # Add to alert history
            alert['sent_at'] = datetime.now().isoformat()
            self.alert_history.append(alert)
            
            # Send via email
            if self.config['email']['enabled']:
                self._send_email_alert(alert)
            
            # Send via Slack
            if self.config['slack']['enabled']:
                self._send_slack_alert(alert)
            
            # Send via webhook
            if self.config['webhook']['enabled']:
                self._send_webhook_alert(alert)
            
            logger.info(f"Alert sent successfully: {alert['title']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send alert: {e}")
            return False
    
    def _send_email_alert(self, alert: Dict[str, Any]) -> None:
        """Send alert via email"""
        email_config = self.config['email']
        
        msg = MIMEMultipart()
        msg['From'] = email_config['from_address']
        msg['To'] = ', '.join(email_config['to_addresses'])
        msg['Subject'] = f"[{alert['severity'].upper()}] {alert['title']}"
        
        body = f"""
Alert Type: {alert['type']}
Severity: {alert['severity']}
Title: {alert['title']}
Message: {alert['message']}

Details:
{json.dumps(alert['details'], indent=2)}

Timestamp: {alert['sent_at']}
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
            if email_config['username'] and email_config['password']:
                server.starttls()
                server.login(email_config['username'], email_config['password'])
            server.send_message(msg)
    
    def _send_slack_alert(self, alert: Dict[str, Any]) -> None:
        """Send alert via Slack webhook"""
        slack_config = self.config['slack']
        
        # Determine color based on severity
        color_map = {
            'critical': '#FF0000',  # Red
            'high': '#FF6600',      # Orange
            'medium': '#FFCC00',    # Yellow
            'low': '#00CC00'        # Green
        }
        
        payload = {
            'channel': slack_config['channel'],
            'attachments': [{
                'color': color_map.get(alert['severity'], '#000000'),
                'title': alert['title'],
                'text': alert['message'],
                'fields': [
                    {'title': 'Type', 'value': alert['type'], 'short': True},
                    {'title': 'Severity', 'value': alert['severity'], 'short': True},
                    {'title': 'Timestamp', 'value': alert['sent_at'], 'short': False}
                ],
                'footer': 'Climaris Alert System'
            }]
        }
        
        response = requests.post(slack_config['webhook_url'], json=payload)
        response.raise_for_status()
    
    def _send_webhook_alert(self, alert: Dict[str, Any]) -> None:
        """Send alert via webhook"""
        webhook_config = self.config['webhook']
        
        headers = {
            'Content-Type': 'application/json',
            **webhook_config['headers']
        }
        
        response = requests.post(
            webhook_config['url'],
            json=alert,
            headers=headers
        )
        response.raise_for_status()
    
    def get_alert_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get alert history for the specified time period
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            List of alerts from the specified time period
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        return [
            alert for alert in self.alert_history
            if datetime.fromisoformat(alert['sent_at']) > cutoff_time
        ]
    
    def get_alert_summary(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get summary of alerts for the specified time period
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary with alert summary statistics
        """
        recent_alerts = self.get_alert_history(hours)
        
        if not recent_alerts:
            return {
                'total_alerts': 0,
                'by_type': {},
                'by_severity': {},
                'most_common': None
            }
        
        # Count by type
        by_type = {}
        for alert in recent_alerts:
            alert_type = alert['type']
            by_type[alert_type] = by_type.get(alert_type, 0) + 1
        
        # Count by severity
        by_severity = {}
        for alert in recent_alerts:
            severity = alert['severity']
            by_severity[severity] = by_severity.get(severity, 0) + 1
        
        # Find most common alert
        most_common = max(by_type.items(), key=lambda x: x[1]) if by_type else None
        
        return {
            'total_alerts': len(recent_alerts),
            'by_type': by_type,
            'by_severity': by_severity,
            'most_common': most_common,
            'time_period_hours': hours
        }
