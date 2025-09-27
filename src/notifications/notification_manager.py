"""
Notification Manager for Climaris

This module provides notification capabilities including email,
SMS, and webhook notifications for alerts and system events.
"""

import logging
import smtplib
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import threading
import time
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class NotificationType(Enum):
    """Notification types"""
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    SLACK = "slack"
    TEAMS = "teams"

class NotificationPriority(Enum):
    """Notification priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class NotificationTemplate:
    """Notification template"""
    name: str
    subject: str
    body: str
    notification_type: NotificationType
    priority: NotificationPriority

class NotificationManager:
    """Manager for sending notifications"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize notification manager
        
        Args:
            config: Notification configuration
        """
        self.config = config or self._get_default_config()
        self.templates = self._load_templates()
        self.notification_queue = []
        self.is_processing = False
        self.worker_thread = None
        
        # Start notification worker
        self.start_worker()
        
        logger.info("NotificationManager initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default notification configuration"""
        return {
            'email': {
                'enabled': False,
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'username': '',
                'password': '',
                'from_address': 'noreply@climaris.com',
                'use_tls': True
            },
            'sms': {
                'enabled': False,
                'provider': 'twilio',
                'account_sid': '',
                'auth_token': '',
                'from_number': ''
            },
            'webhook': {
                'enabled': False,
                'url': '',
                'headers': {},
                'timeout': 30
            },
            'slack': {
                'enabled': False,
                'webhook_url': '',
                'channel': '#alerts',
                'username': 'Climaris Bot'
            },
            'teams': {
                'enabled': False,
                'webhook_url': '',
                'timeout': 30
            },
            'retry_attempts': 3,
            'retry_delay': 60,  # seconds
            'batch_size': 10,
            'processing_interval': 5  # seconds
        }
    
    def _load_templates(self) -> Dict[str, NotificationTemplate]:
        """Load notification templates"""
        templates = {
            'data_quality_alert': NotificationTemplate(
                name='data_quality_alert',
                subject='🚨 Data Quality Alert - Climaris',
                body="""
                <h2>Data Quality Alert</h2>
                <p><strong>Alert Type:</strong> {alert_type}</p>
                <p><strong>Severity:</strong> {severity}</p>
                <p><strong>Message:</strong> {message}</p>
                <p><strong>Quality Score:</strong> {quality_score:.2f}</p>
                <p><strong>Threshold:</strong> {threshold:.2f}</p>
                <p><strong>Timestamp:</strong> {timestamp}</p>
                <p><strong>Details:</strong></p>
                <ul>
                    <li>Measurement Count: {measurement_count}</li>
                    <li>Source System: {source_system}</li>
                </ul>
                <p>Please investigate this issue immediately.</p>
                """,
                notification_type=NotificationType.EMAIL,
                priority=NotificationPriority.HIGH
            ),
            'system_health_alert': NotificationTemplate(
                name='system_health_alert',
                subject='⚠️ System Health Alert - Climaris',
                body="""
                <h2>System Health Alert</h2>
                <p><strong>Component:</strong> {component}</p>
                <p><strong>Metric:</strong> {metric}</p>
                <p><strong>Current Value:</strong> {current_value:.1f}%</p>
                <p><strong>Threshold:</strong> {threshold:.1f}%</p>
                <p><strong>Status:</strong> {status}</p>
                <p><strong>Timestamp:</strong> {timestamp}</p>
                <p>System performance is degraded. Please check the affected component.</p>
                """,
                notification_type=NotificationType.EMAIL,
                priority=NotificationPriority.MEDIUM
            ),
            'climate_risk_alert': NotificationTemplate(
                name='climate_risk_alert',
                subject='🌡️ Climate Risk Alert - Climaris',
                body="""
                <h2>Climate Risk Alert</h2>
                <p><strong>Location:</strong> {location}</p>
                <p><strong>Risk Type:</strong> {risk_type}</p>
                <p><strong>Risk Score:</strong> {risk_score:.2f}</p>
                <p><strong>Risk Category:</strong> {risk_category}</p>
                <p><strong>Confidence Level:</strong> {confidence_level:.2f}</p>
                <p><strong>Timestamp:</strong> {timestamp}</p>
                <p><strong>Details:</strong></p>
                <ul>
                    <li>Temperature: {temperature:.1f}°C</li>
                    <li>Humidity: {humidity:.1f}%</li>
                    <li>Pressure: {pressure:.1f} hPa</li>
                </ul>
                <p>Please take appropriate action based on the risk level.</p>
                """,
                notification_type=NotificationType.EMAIL,
                priority=NotificationPriority.CRITICAL
            ),
            'ml_model_training_complete': NotificationTemplate(
                name='ml_model_training_complete',
                subject='✅ ML Model Training Complete - Climaris',
                body="""
                <h2>ML Model Training Complete</h2>
                <p><strong>Model Name:</strong> {model_name}</p>
                <p><strong>Model Type:</strong> {model_type}</p>
                <p><strong>Training Status:</strong> {status}</p>
                <p><strong>Performance Metrics:</strong></p>
                <ul>
                    <li>R² Score: {r2_score:.4f}</li>
                    <li>RMSE: {rmse:.4f}</li>
                    <li>MAE: {mae:.4f}</li>
                </ul>
                <p><strong>Training Duration:</strong> {duration:.1f} minutes</p>
                <p><strong>Timestamp:</strong> {timestamp}</p>
                <p>The model is now ready for deployment.</p>
                """,
                notification_type=NotificationType.EMAIL,
                priority=NotificationPriority.LOW
            )
        }
        
        return templates
    
    def start_worker(self):
        """Start notification worker thread"""
        if not self.is_processing:
            self.is_processing = True
            self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
            self.worker_thread.start()
            logger.info("Notification worker started")
    
    def stop_worker(self):
        """Stop notification worker thread"""
        self.is_processing = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)
        logger.info("Notification worker stopped")
    
    def _worker_loop(self):
        """Notification worker loop"""
        while self.is_processing:
            try:
                if self.notification_queue:
                    # Process notifications in batches
                    batch = self.notification_queue[:self.config['batch_size']]
                    self.notification_queue = self.notification_queue[self.config['batch_size']:]
                    
                    for notification in batch:
                        self._send_notification(notification)
                
                time.sleep(self.config['processing_interval'])
                
            except Exception as e:
                logger.error(f"Error in notification worker: {e}")
                time.sleep(self.config['processing_interval'])
    
    def send_notification(self, template_name: str, data: Dict[str, Any], 
                         recipients: List[str], priority: NotificationPriority = None) -> bool:
        """
        Send a notification
        
        Args:
            template_name: Name of the notification template
            data: Data to fill in the template
            recipients: List of recipient addresses
            priority: Notification priority
            
        Returns:
            True if notification queued successfully
        """
        try:
            if template_name not in self.templates:
                logger.error(f"Template '{template_name}' not found")
                return False
            
            template = self.templates[template_name]
            
            # Determine priority
            if priority is None:
                priority = template.priority
            
            # Create notification
            notification = {
                'template': template,
                'data': data,
                'recipients': recipients,
                'priority': priority,
                'created_at': datetime.now(),
                'attempts': 0
            }
            
            # Add to queue
            self.notification_queue.append(notification)
            
            logger.info(f"Notification queued: {template_name} to {len(recipients)} recipients")
            return True
            
        except Exception as e:
            logger.error(f"Error queuing notification: {e}")
            return False
    
    def _send_notification(self, notification: Dict[str, Any]):
        """Send a single notification"""
        try:
            template = notification['template']
            data = notification['data']
            recipients = notification['recipients']
            priority = notification['priority']
            
            # Fill template
            subject = template.subject.format(**data)
            body = template.body.format(**data)
            
            # Send based on template type
            if template.notification_type == NotificationType.EMAIL:
                success = self._send_email(recipients, subject, body, priority)
            elif template.notification_type == NotificationType.SMS:
                success = self._send_sms(recipients, body, priority)
            elif template.notification_type == NotificationType.WEBHOOK:
                success = self._send_webhook(recipients[0], data, priority)
            elif template.notification_type == NotificationType.SLACK:
                success = self._send_slack(recipients[0], subject, body, priority)
            elif template.notification_type == NotificationType.TEAMS:
                success = self._send_teams(recipients[0], subject, body, priority)
            else:
                logger.error(f"Unsupported notification type: {template.notification_type}")
                success = False
            
            if success:
                logger.info(f"Notification sent successfully: {template.name}")
            else:
                # Retry logic
                notification['attempts'] += 1
                if notification['attempts'] < self.config['retry_attempts']:
                    logger.warning(f"Notification failed, retrying ({notification['attempts']}/{self.config['retry_attempts']})")
                    # Add back to queue with delay
                    threading.Timer(
                        self.config['retry_delay'],
                        lambda: self.notification_queue.append(notification)
                    ).start()
                else:
                    logger.error(f"Notification failed after {self.config['retry_attempts']} attempts")
            
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
    
    def _send_email(self, recipients: List[str], subject: str, body: str, priority: NotificationPriority) -> bool:
        """Send email notification"""
        try:
            if not self.config['email']['enabled']:
                logger.warning("Email notifications are disabled")
                return False
            
            email_config = self.config['email']
            
            msg = MIMEMultipart('alternative')
            msg['From'] = email_config['from_address']
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = subject
            
            # Add HTML body
            html_body = MIMEText(body, 'html')
            msg.attach(html_body)
            
            # Send email
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                if email_config['use_tls']:
                    server.starttls()
                
                if email_config['username'] and email_config['password']:
                    server.login(email_config['username'], email_config['password'])
                
                server.send_message(msg)
            
            logger.info(f"Email sent to {len(recipients)} recipients")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    def _send_sms(self, recipients: List[str], message: str, priority: NotificationPriority) -> bool:
        """Send SMS notification"""
        try:
            if not self.config['sms']['enabled']:
                logger.warning("SMS notifications are disabled")
                return False
            
            # This is a placeholder for SMS implementation
            # In a real implementation, you would use a service like Twilio
            logger.info(f"SMS would be sent to {len(recipients)} recipients: {message[:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            return False
    
    def _send_webhook(self, webhook_url: str, data: Dict[str, Any], priority: NotificationPriority) -> bool:
        """Send webhook notification"""
        try:
            if not self.config['webhook']['enabled']:
                logger.warning("Webhook notifications are disabled")
                return False
            
            webhook_config = self.config['webhook']
            
            payload = {
                'priority': priority.value,
                'timestamp': datetime.now().isoformat(),
                'data': data
            }
            
            response = requests.post(
                webhook_url,
                json=payload,
                headers=webhook_config['headers'],
                timeout=webhook_config['timeout']
            )
            
            response.raise_for_status()
            logger.info(f"Webhook sent to {webhook_url}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending webhook: {e}")
            return False
    
    def _send_slack(self, webhook_url: str, subject: str, body: str, priority: NotificationPriority) -> bool:
        """Send Slack notification"""
        try:
            if not self.config['slack']['enabled']:
                logger.warning("Slack notifications are disabled")
                return False
            
            slack_config = self.config['slack']
            
            # Determine color based on priority
            color_map = {
                NotificationPriority.LOW: '#36a64f',      # Green
                NotificationPriority.MEDIUM: '#ffcc00',   # Yellow
                NotificationPriority.HIGH: '#ff6600',     # Orange
                NotificationPriority.CRITICAL: '#ff0000'  # Red
            }
            
            payload = {
                'channel': slack_config['channel'],
                'username': slack_config['username'],
                'attachments': [{
                    'color': color_map.get(priority, '#000000'),
                    'title': subject,
                    'text': body,
                    'footer': 'Climaris Notification System',
                    'ts': int(datetime.now().timestamp())
                }]
            }
            
            response = requests.post(webhook_url, json=payload)
            response.raise_for_status()
            
            logger.info(f"Slack notification sent to {slack_config['channel']}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending Slack notification: {e}")
            return False
    
    def _send_teams(self, webhook_url: str, subject: str, body: str, priority: NotificationPriority) -> bool:
        """Send Microsoft Teams notification"""
        try:
            if not self.config['teams']['enabled']:
                logger.warning("Teams notifications are disabled")
                return False
            
            teams_config = self.config['teams']
            
            # Determine color based on priority
            color_map = {
                NotificationPriority.LOW: '00ff00',      # Green
                NotificationPriority.MEDIUM: 'ffff00',   # Yellow
                NotificationPriority.HIGH: 'ff6600',     # Orange
                NotificationPriority.CRITICAL: 'ff0000'  # Red
            }
            
            payload = {
                '@type': 'MessageCard',
                '@context': 'http://schema.org/extensions',
                'themeColor': color_map.get(priority, '000000'),
                'summary': subject,
                'sections': [{
                    'activityTitle': subject,
                    'activitySubtitle': f'Priority: {priority.value.upper()}',
                    'text': body,
                    'markdown': True
                }]
            }
            
            response = requests.post(
                webhook_url,
                json=payload,
                timeout=teams_config['timeout']
            )
            
            response.raise_for_status()
            logger.info(f"Teams notification sent to {webhook_url}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending Teams notification: {e}")
            return False
    
    def get_notification_status(self) -> Dict[str, Any]:
        """Get notification system status"""
        return {
            'is_processing': self.is_processing,
            'queue_size': len(self.notification_queue),
            'templates_loaded': len(self.templates),
            'config': {
                'email_enabled': self.config['email']['enabled'],
                'sms_enabled': self.config['sms']['enabled'],
                'webhook_enabled': self.config['webhook']['enabled'],
                'slack_enabled': self.config['slack']['enabled'],
                'teams_enabled': self.config['teams']['enabled']
            }
        }
    
    def add_template(self, template: NotificationTemplate):
        """Add a new notification template"""
        self.templates[template.name] = template
        logger.info(f"Template '{template.name}' added")
    
    def remove_template(self, template_name: str):
        """Remove a notification template"""
        if template_name in self.templates:
            del self.templates[template_name]
            logger.info(f"Template '{template_name}' removed")
        else:
            logger.warning(f"Template '{template_name}' not found")
    
    def clear_queue(self):
        """Clear notification queue"""
        self.notification_queue.clear()
        logger.info("Notification queue cleared")
