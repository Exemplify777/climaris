"""
WebSocket Handler for Real-time Climate Data Updates

This module provides WebSocket support for real-time climate data streaming,
live monitoring dashboards, and push notifications.
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Set, Any, Optional
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.websockets import WebSocketState
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

class ConnectionManager:
    """Manages WebSocket connections and broadcasting"""
    
    def __init__(self):
        # Store active connections by room/topic
        self.active_connections: Dict[str, Set[WebSocket]] = {
            'climate_data': set(),
            'alerts': set(),
            'dashboard': set(),
            'ml_predictions': set()
        }
        # Store connection metadata
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
        
    async def connect(self, websocket: WebSocket, room: str = 'dashboard'):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        self.active_connections[room].add(websocket)
        self.connection_metadata[websocket] = {
            'room': room,
            'connected_at': datetime.now(),
            'last_ping': datetime.now()
        }
        logger.info(f"WebSocket connected to room: {room}")
        
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        metadata = self.connection_metadata.get(websocket, {})
        room = metadata.get('room', 'dashboard')
        
        if websocket in self.active_connections[room]:
            self.active_connections[room].remove(websocket)
        
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
            
        logger.info(f"WebSocket disconnected from room: {room}")
        
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific WebSocket connection"""
        try:
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.send_text(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)
            
    async def broadcast_to_room(self, message: str, room: str):
        """Broadcast a message to all connections in a room"""
        if room not in self.active_connections:
            logger.warning(f"Room {room} not found")
            return
            
        disconnected = set()
        for websocket in self.active_connections[room].copy():
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_text(message)
                else:
                    disconnected.add(websocket)
            except Exception as e:
                logger.error(f"Error broadcasting to room {room}: {e}")
                disconnected.add(websocket)
                
        # Clean up disconnected connections
        for websocket in disconnected:
            self.disconnect(websocket)
            
    async def broadcast_to_all(self, message: str):
        """Broadcast a message to all active connections"""
        for room in self.active_connections:
            await self.broadcast_to_room(message, room)

class ClimateDataStreamer:
    """Streams real-time climate data updates"""
    
    def __init__(self, connection_manager: ConnectionManager, db_manager):
        self.connection_manager = connection_manager
        self.db_manager = db_manager
        self.is_streaming = False
        self.streaming_task = None
        
    async def start_streaming(self):
        """Start streaming climate data updates"""
        if self.is_streaming:
            return
            
        self.is_streaming = True
        self.streaming_task = asyncio.create_task(self._stream_data())
        logger.info("Climate data streaming started")
        
    async def stop_streaming(self):
        """Stop streaming climate data updates"""
        self.is_streaming = False
        if self.streaming_task:
            self.streaming_task.cancel()
            try:
                await self.streaming_task
            except asyncio.CancelledError:
                pass
        logger.info("Climate data streaming stopped")
        
    async def _stream_data(self):
        """Main streaming loop"""
        while self.is_streaming:
            try:
                # Get latest climate data
                latest_data = await self._get_latest_climate_data()
                
                if latest_data:
                    # Broadcast to climate_data room
                    message = json.dumps({
                        'type': 'climate_data_update',
                        'timestamp': datetime.now().isoformat(),
                        'data': latest_data
                    })
                    await self.connection_manager.broadcast_to_room(message, 'climate_data')
                    
                    # Check for alerts
                    alerts = await self._check_alerts(latest_data)
                    if alerts:
                        alert_message = json.dumps({
                            'type': 'alert',
                            'timestamp': datetime.now().isoformat(),
                            'alerts': alerts
                        })
                        await self.connection_manager.broadcast_to_room(alert_message, 'alerts')
                
                # Wait before next update
                await asyncio.sleep(30)  # Update every 30 seconds
                
            except Exception as e:
                logger.error(f"Error in streaming loop: {e}")
                await asyncio.sleep(5)  # Wait before retrying
                
    async def _get_latest_climate_data(self) -> Optional[List[Dict]]:
        """Get the latest climate data from database"""
        try:
            # Query for latest measurements from the last 5 minutes
            query = """
                SELECT 
                    station_id,
                    measurement_type,
                    value,
                    unit,
                    latitude,
                    longitude,
                    timestamp
                FROM climate_measurements 
                WHERE timestamp >= NOW() - INTERVAL '5 minutes'
                ORDER BY timestamp DESC
                LIMIT 100
            """
            
            result = self.db_manager.execute_query(query, fetch=True)
            if result is not None and not result.empty:
                return result.to_dict('records')
            return None
            
        except Exception as e:
            logger.error(f"Error getting latest climate data: {e}")
            return None
            
    async def _check_alerts(self, data: List[Dict]) -> List[Dict]:
        """Check for climate alerts based on data"""
        alerts = []
        
        for record in data:
            # Temperature alerts
            if record.get('measurement_type') == 'temperature':
                temp = record.get('value', 0)
                if temp > 40:  # High temperature alert
                    alerts.append({
                        'type': 'high_temperature',
                        'severity': 'warning',
                        'message': f"High temperature detected: {temp}°C at {record.get('station_id')}",
                        'station_id': record.get('station_id'),
                        'value': temp
                    })
                elif temp < -20:  # Low temperature alert
                    alerts.append({
                        'type': 'low_temperature',
                        'severity': 'warning',
                        'message': f"Low temperature detected: {temp}°C at {record.get('station_id')}",
                        'station_id': record.get('station_id'),
                        'value': temp
                    })
            
            # Humidity alerts
            elif record.get('measurement_type') == 'humidity':
                humidity = record.get('value', 0)
                if humidity > 90:  # High humidity alert
                    alerts.append({
                        'type': 'high_humidity',
                        'severity': 'info',
                        'message': f"High humidity detected: {humidity}% at {record.get('station_id')}",
                        'station_id': record.get('station_id'),
                        'value': humidity
                    })
        
        return alerts

class MLPredictionStreamer:
    """Streams real-time ML predictions"""
    
    def __init__(self, connection_manager: ConnectionManager, model_manager):
        self.connection_manager = connection_manager
        self.model_manager = model_manager
        self.is_streaming = False
        self.streaming_task = None
        
    async def start_streaming(self):
        """Start streaming ML predictions"""
        if self.is_streaming:
            return
            
        self.is_streaming = True
        self.streaming_task = asyncio.create_task(self._stream_predictions())
        logger.info("ML prediction streaming started")
        
    async def stop_streaming(self):
        """Stop streaming ML predictions"""
        self.is_streaming = False
        if self.streaming_task:
            self.streaming_task.cancel()
            try:
                await self.streaming_task
            except asyncio.CancelledError:
                pass
        logger.info("ML prediction streaming stopped")
        
    async def _stream_predictions(self):
        """Main prediction streaming loop"""
        while self.is_streaming:
            try:
                # Generate predictions (simplified for demo)
                predictions = await self._generate_predictions()
                
                if predictions:
                    message = json.dumps({
                        'type': 'ml_prediction',
                        'timestamp': datetime.now().isoformat(),
                        'predictions': predictions
                    })
                    await self.connection_manager.broadcast_to_room(message, 'ml_predictions')
                
                # Wait before next prediction
                await asyncio.sleep(300)  # Update every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in prediction streaming loop: {e}")
                await asyncio.sleep(30)  # Wait before retrying
                
    async def _generate_predictions(self) -> Optional[List[Dict]]:
        """Generate ML predictions"""
        try:
            # This is a simplified example - in reality, you'd use the actual model
            predictions = [
                {
                    'station_id': 'KJFK',
                    'prediction_type': 'temperature_24h',
                    'predicted_value': 25.5,
                    'confidence': 0.85,
                    'timestamp': datetime.now().isoformat()
                },
                {
                    'station_id': 'KLAX',
                    'prediction_type': 'precipitation_probability',
                    'predicted_value': 0.3,
                    'confidence': 0.72,
                    'timestamp': datetime.now().isoformat()
                }
            ]
            return predictions
            
        except Exception as e:
            logger.error(f"Error generating predictions: {e}")
            return None

class WebSocketHandler:
    """Main WebSocket handler for the Climaris platform"""
    
    def __init__(self, db_manager, model_manager):
        self.connection_manager = ConnectionManager()
        self.climate_streamer = ClimateDataStreamer(self.connection_manager, db_manager)
        self.ml_streamer = MLPredictionStreamer(self.connection_manager, model_manager)
        
    async def handle_websocket(self, websocket: WebSocket, room: str = 'dashboard'):
        """Handle a WebSocket connection"""
        await self.connection_manager.connect(websocket, room)
        
        # Start streaming if this is the first connection
        if len(self.connection_manager.active_connections[room]) == 1:
            if room == 'climate_data':
                await self.climate_streamer.start_streaming()
            elif room == 'ml_predictions':
                await self.ml_streamer.start_streaming()
        
        try:
            while True:
                # Keep connection alive and handle incoming messages
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                await self._handle_message(websocket, message)
                
        except WebSocketDisconnect:
            self.connection_manager.disconnect(websocket)
            
            # Stop streaming if no more connections in this room
            if len(self.connection_manager.active_connections[room]) == 0:
                if room == 'climate_data':
                    await self.climate_streamer.stop_streaming()
                elif room == 'ml_predictions':
                    await self.ml_streamer.stop_streaming()
                    
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
            self.connection_manager.disconnect(websocket)
            
    async def _handle_message(self, websocket: WebSocket, message: Dict):
        """Handle incoming WebSocket messages"""
        message_type = message.get('type')
        
        if message_type == 'ping':
            # Respond to ping with pong
            await self.connection_manager.send_personal_message(
                json.dumps({'type': 'pong', 'timestamp': datetime.now().isoformat()}),
                websocket
            )
            
        elif message_type == 'subscribe':
            # Handle subscription to specific data types
            data_type = message.get('data_type', 'all')
            logger.info(f"Client subscribed to: {data_type}")
            
        elif message_type == 'request_data':
            # Handle data requests
            data_type = message.get('data_type')
            if data_type == 'latest_climate':
                latest_data = await self.climate_streamer._get_latest_climate_data()
                response = {
                    'type': 'data_response',
                    'data_type': 'latest_climate',
                    'data': latest_data,
                    'timestamp': datetime.now().isoformat()
                }
                await self.connection_manager.send_personal_message(
                    json.dumps(response), websocket
                )
                
    async def broadcast_alert(self, alert: Dict):
        """Broadcast an alert to all connected clients"""
        message = json.dumps({
            'type': 'alert',
            'timestamp': datetime.now().isoformat(),
            'alert': alert
        })
        await self.connection_manager.broadcast_to_room(message, 'alerts')
        
    async def broadcast_system_status(self, status: Dict):
        """Broadcast system status updates"""
        message = json.dumps({
            'type': 'system_status',
            'timestamp': datetime.now().isoformat(),
            'status': status
        })
        await self.connection_manager.broadcast_to_room(message, 'dashboard')
        
    def get_connection_stats(self) -> Dict:
        """Get connection statistics"""
        stats = {
            'total_connections': sum(len(conns) for conns in self.connection_manager.active_connections.values()),
            'connections_by_room': {
                room: len(conns) for room, conns in self.connection_manager.active_connections.items()
            },
            'is_climate_streaming': self.climate_streamer.is_streaming,
            'is_ml_streaming': self.ml_streamer.is_streaming
        }
        return stats
