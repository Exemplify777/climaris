"""
Performance Monitoring Module for Climaris

This module provides performance monitoring and optimization capabilities
for the Climaris platform.
"""

import logging
import time
import psutil
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
import json

logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetric:
    """Data class for performance metrics"""
    name: str
    value: float
    unit: str
    timestamp: datetime
    tags: Dict[str, str] = None

class PerformanceMonitor:
    """Monitor system and application performance"""
    
    def __init__(self, collection_interval: int = 60):
        """
        Initialize performance monitor
        
        Args:
            collection_interval: Interval in seconds for collecting metrics
        """
        self.collection_interval = collection_interval
        self.metrics_history = []
        self.is_monitoring = False
        self.monitor_thread = None
        self.callbacks = []
        logger.info("PerformanceMonitor initialized")
    
    def start_monitoring(self) -> None:
        """Start performance monitoring"""
        if self.is_monitoring:
            logger.warning("Performance monitoring is already running")
            return
        
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("Performance monitoring started")
    
    def stop_monitoring(self) -> None:
        """Stop performance monitoring"""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("Performance monitoring stopped")
    
    def _monitor_loop(self) -> None:
        """Main monitoring loop"""
        while self.is_monitoring:
            try:
                metrics = self._collect_system_metrics()
                self.metrics_history.extend(metrics)
                
                # Keep only last 24 hours of metrics
                cutoff_time = datetime.now() - timedelta(hours=24)
                self.metrics_history = [
                    m for m in self.metrics_history 
                    if m.timestamp > cutoff_time
                ]
                
                # Notify callbacks
                for callback in self.callbacks:
                    try:
                        callback(metrics)
                    except Exception as e:
                        logger.error(f"Error in performance callback: {e}")
                
                time.sleep(self.collection_interval)
                
            except Exception as e:
                logger.error(f"Error in performance monitoring loop: {e}")
                time.sleep(self.collection_interval)
    
    def _collect_system_metrics(self) -> List[PerformanceMetric]:
        """Collect system performance metrics"""
        metrics = []
        timestamp = datetime.now()
        
        try:
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            metrics.append(PerformanceMetric(
                name="cpu_usage",
                value=cpu_percent,
                unit="percent",
                timestamp=timestamp,
                tags={"type": "system"}
            ))
            
            # Memory metrics
            memory = psutil.virtual_memory()
            metrics.append(PerformanceMetric(
                name="memory_usage",
                value=memory.percent,
                unit="percent",
                timestamp=timestamp,
                tags={"type": "system"}
            ))
            
            metrics.append(PerformanceMetric(
                name="memory_available",
                value=memory.available / (1024**3),  # GB
                unit="GB",
                timestamp=timestamp,
                tags={"type": "system"}
            ))
            
            # Disk metrics
            disk = psutil.disk_usage('/')
            metrics.append(PerformanceMetric(
                name="disk_usage",
                value=(disk.used / disk.total) * 100,
                unit="percent",
                timestamp=timestamp,
                tags={"type": "system"}
            ))
            
            metrics.append(PerformanceMetric(
                name="disk_free",
                value=disk.free / (1024**3),  # GB
                unit="GB",
                timestamp=timestamp,
                tags={"type": "system"}
            ))
            
            # Network metrics
            network = psutil.net_io_counters()
            metrics.append(PerformanceMetric(
                name="network_bytes_sent",
                value=network.bytes_sent / (1024**2),  # MB
                unit="MB",
                timestamp=timestamp,
                tags={"type": "network"}
            ))
            
            metrics.append(PerformanceMetric(
                name="network_bytes_recv",
                value=network.bytes_recv / (1024**2),  # MB
                unit="MB",
                timestamp=timestamp,
                tags={"type": "network"}
            ))
            
        except Exception as e:
            logger.error(f"Error collecting system metrics: {e}")
        
        return metrics
    
    def add_callback(self, callback: Callable[[List[PerformanceMetric]], None]) -> None:
        """
        Add a callback function to be called when new metrics are collected
        
        Args:
            callback: Function to call with new metrics
        """
        self.callbacks.append(callback)
    
    def get_current_metrics(self) -> Dict[str, float]:
        """Get current system metrics as a dictionary"""
        metrics = self._collect_system_metrics()
        return {m.name: m.value for m in metrics}
    
    def get_metrics_history(self, hours: int = 1) -> List[PerformanceMetric]:
        """
        Get metrics history for the specified time period
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            List of metrics from the specified time period
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [m for m in self.metrics_history if m.timestamp > cutoff_time]
    
    def get_metrics_summary(self, hours: int = 1) -> Dict[str, Any]:
        """
        Get summary statistics for metrics
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary with summary statistics
        """
        metrics = self.get_metrics_history(hours)
        
        if not metrics:
            return {}
        
        # Group metrics by name
        grouped_metrics = {}
        for metric in metrics:
            if metric.name not in grouped_metrics:
                grouped_metrics[metric.name] = []
            grouped_metrics[metric.name].append(metric.value)
        
        # Calculate statistics for each metric
        summary = {}
        for name, values in grouped_metrics.items():
            if values:
                summary[name] = {
                    'count': len(values),
                    'min': min(values),
                    'max': max(values),
                    'avg': sum(values) / len(values),
                    'unit': metrics[0].unit if metrics else 'unknown'
                }
        
        return summary

class DatabasePerformanceMonitor:
    """Monitor database performance"""
    
    def __init__(self, db_manager):
        """
        Initialize database performance monitor
        
        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager
        self.query_times = []
        logger.info("DatabasePerformanceMonitor initialized")
    
    def monitor_query(self, query: str, params: Optional[Dict] = None) -> Any:
        """
        Monitor a database query execution time
        
        Args:
            query: SQL query to execute
            params: Query parameters
            
        Returns:
            Query result
        """
        start_time = time.time()
        
        try:
            result = self.db_manager.execute_query(query, params, fetch=True)
            execution_time = time.time() - start_time
            
            self.query_times.append({
                'query': query[:100] + '...' if len(query) > 100 else query,
                'execution_time': execution_time,
                'timestamp': datetime.now(),
                'success': True
            })
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            self.query_times.append({
                'query': query[:100] + '...' if len(query) > 100 else query,
                'execution_time': execution_time,
                'timestamp': datetime.now(),
                'success': False,
                'error': str(e)
            })
            
            raise
    
    def get_query_performance_summary(self, hours: int = 1) -> Dict[str, Any]:
        """
        Get query performance summary
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary with query performance statistics
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_queries = [
            q for q in self.query_times 
            if q['timestamp'] > cutoff_time
        ]
        
        if not recent_queries:
            return {
                'total_queries': 0,
                'successful_queries': 0,
                'failed_queries': 0,
                'avg_execution_time': 0,
                'max_execution_time': 0,
                'min_execution_time': 0
            }
        
        successful_queries = [q for q in recent_queries if q['success']]
        failed_queries = [q for q in recent_queries if not q['success']]
        
        execution_times = [q['execution_time'] for q in successful_queries]
        
        return {
            'total_queries': len(recent_queries),
            'successful_queries': len(successful_queries),
            'failed_queries': len(failed_queries),
            'success_rate': len(successful_queries) / len(recent_queries) * 100,
            'avg_execution_time': sum(execution_times) / len(execution_times) if execution_times else 0,
            'max_execution_time': max(execution_times) if execution_times else 0,
            'min_execution_time': min(execution_times) if execution_times else 0
        }

class APIPerformanceMonitor:
    """Monitor API performance"""
    
    def __init__(self):
        """Initialize API performance monitor"""
        self.request_times = []
        self.response_sizes = []
        logger.info("APIPerformanceMonitor initialized")
    
    def monitor_request(self, endpoint: str, method: str, 
                       response_size: int = 0) -> Callable:
        """
        Decorator to monitor API request performance
        
        Args:
            endpoint: API endpoint
            method: HTTP method
            response_size: Response size in bytes
            
        Returns:
            Decorator function
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                start_time = time.time()
                
                try:
                    result = func(*args, **kwargs)
                    execution_time = time.time() - start_time
                    
                    self.request_times.append({
                        'endpoint': endpoint,
                        'method': method,
                        'execution_time': execution_time,
                        'response_size': response_size,
                        'timestamp': datetime.now(),
                        'success': True
                    })
                    
                    return result
                    
                except Exception as e:
                    execution_time = time.time() - start_time
                    
                    self.request_times.append({
                        'endpoint': endpoint,
                        'method': method,
                        'execution_time': execution_time,
                        'response_size': response_size,
                        'timestamp': datetime.now(),
                        'success': False,
                        'error': str(e)
                    })
                    
                    raise
            
            return wrapper
        return decorator
    
    def get_api_performance_summary(self, hours: int = 1) -> Dict[str, Any]:
        """
        Get API performance summary
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary with API performance statistics
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_requests = [
            r for r in self.request_times 
            if r['timestamp'] > cutoff_time
        ]
        
        if not recent_requests:
            return {
                'total_requests': 0,
                'successful_requests': 0,
                'failed_requests': 0,
                'avg_response_time': 0,
                'avg_response_size': 0
            }
        
        successful_requests = [r for r in recent_requests if r['success']]
        failed_requests = [r for r in recent_requests if not r['success']]
        
        response_times = [r['execution_time'] for r in successful_requests]
        response_sizes = [r['response_size'] for r in successful_requests]
        
        # Group by endpoint
        endpoint_stats = {}
        for request in recent_requests:
            endpoint = request['endpoint']
            if endpoint not in endpoint_stats:
                endpoint_stats[endpoint] = {
                    'total_requests': 0,
                    'successful_requests': 0,
                    'avg_response_time': 0
                }
            
            endpoint_stats[endpoint]['total_requests'] += 1
            if request['success']:
                endpoint_stats[endpoint]['successful_requests'] += 1
        
        return {
            'total_requests': len(recent_requests),
            'successful_requests': len(successful_requests),
            'failed_requests': len(failed_requests),
            'success_rate': len(successful_requests) / len(recent_requests) * 100,
            'avg_response_time': sum(response_times) / len(response_times) if response_times else 0,
            'avg_response_size': sum(response_sizes) / len(response_sizes) if response_sizes else 0,
            'endpoint_stats': endpoint_stats
        }

def create_performance_report(monitors: Dict[str, Any]) -> str:
    """
    Create a comprehensive performance report
    
    Args:
        monitors: Dictionary of monitor instances
        
    Returns:
        Formatted performance report
    """
    report = []
    report.append("=" * 80)
    report.append("CLIMARIS PERFORMANCE REPORT")
    report.append("=" * 80)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    
    # System performance
    if 'system' in monitors:
        system_monitor = monitors['system']
        current_metrics = system_monitor.get_current_metrics()
        
        report.append("SYSTEM PERFORMANCE:")
        report.append(f"  CPU Usage: {current_metrics.get('cpu_usage', 0):.1f}%")
        report.append(f"  Memory Usage: {current_metrics.get('memory_usage', 0):.1f}%")
        report.append(f"  Disk Usage: {current_metrics.get('disk_usage', 0):.1f}%")
        report.append(f"  Available Memory: {current_metrics.get('memory_available', 0):.1f} GB")
        report.append(f"  Free Disk Space: {current_metrics.get('disk_free', 0):.1f} GB")
        report.append("")
    
    # Database performance
    if 'database' in monitors:
        db_monitor = monitors['database']
        db_summary = db_monitor.get_query_performance_summary()
        
        report.append("DATABASE PERFORMANCE:")
        report.append(f"  Total Queries: {db_summary['total_queries']}")
        report.append(f"  Success Rate: {db_summary['success_rate']:.1f}%")
        report.append(f"  Avg Execution Time: {db_summary['avg_execution_time']:.3f}s")
        report.append(f"  Max Execution Time: {db_summary['max_execution_time']:.3f}s")
        report.append("")
    
    # API performance
    if 'api' in monitors:
        api_monitor = monitors['api']
        api_summary = api_monitor.get_api_performance_summary()
        
        report.append("API PERFORMANCE:")
        report.append(f"  Total Requests: {api_summary['total_requests']}")
        report.append(f"  Success Rate: {api_summary['success_rate']:.1f}%")
        report.append(f"  Avg Response Time: {api_summary['avg_response_time']:.3f}s")
        report.append(f"  Avg Response Size: {api_summary['avg_response_size']:.1f} bytes")
        report.append("")
    
    report.append("=" * 80)
    
    return "\n".join(report)
