"""
WebSocket Routes for Climaris API

This module provides FastAPI WebSocket endpoints for real-time climate data streaming.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.responses import HTMLResponse
import logging
from typing import Dict, Any

from websocket_handler import WebSocketHandler
from data.database import DatabaseManager
from ml.model_manager import ModelManager

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/ws", tags=["websocket"])

# Global WebSocket handler instance
websocket_handler = None

def get_websocket_handler() -> WebSocketHandler:
    """Get or create WebSocket handler instance"""
    global websocket_handler
    if websocket_handler is None:
        db_manager = DatabaseManager(mock_mode=True)
        model_manager = ModelManager(experiment_name="climaris_realtime", mock_mode=True)
        websocket_handler = WebSocketHandler(db_manager, model_manager)
    return websocket_handler

@router.websocket("/climate-data")
async def websocket_climate_data(websocket: WebSocket):
    """WebSocket endpoint for real-time climate data streaming"""
    handler = get_websocket_handler()
    await handler.handle_websocket(websocket, room='climate_data')

@router.websocket("/alerts")
async def websocket_alerts(websocket: WebSocket):
    """WebSocket endpoint for climate alerts"""
    handler = get_websocket_handler()
    await handler.handle_websocket(websocket, room='alerts')

@router.websocket("/ml-predictions")
async def websocket_ml_predictions(websocket: WebSocket):
    """WebSocket endpoint for ML predictions"""
    handler = get_websocket_handler()
    await handler.handle_websocket(websocket, room='ml_predictions')

@router.websocket("/dashboard")
async def websocket_dashboard(websocket: WebSocket):
    """WebSocket endpoint for dashboard updates"""
    handler = get_websocket_handler()
    await handler.handle_websocket(websocket, room='dashboard')

@router.get("/test-page")
async def websocket_test_page():
    """Simple HTML page to test WebSocket connections"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Climaris WebSocket Test</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .container { max-width: 800px; margin: 0 auto; }
            .status { padding: 10px; margin: 10px 0; border-radius: 5px; }
            .connected { background-color: #d4edda; color: #155724; }
            .disconnected { background-color: #f8d7da; color: #721c24; }
            .message { background-color: #f8f9fa; padding: 10px; margin: 5px 0; border-radius: 3px; }
            .controls { margin: 20px 0; }
            button { padding: 10px 20px; margin: 5px; border: none; border-radius: 3px; cursor: pointer; }
            .btn-primary { background-color: #007bff; color: white; }
            .btn-danger { background-color: #dc3545; color: white; }
            #messages { height: 400px; overflow-y: auto; border: 1px solid #ccc; padding: 10px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🌍 Climaris WebSocket Test</h1>
            
            <div id="status" class="status disconnected">
                Disconnected
            </div>
            
            <div class="controls">
                <button id="connectBtn" class="btn-primary" onclick="connect()">Connect</button>
                <button id="disconnectBtn" class="btn-danger" onclick="disconnect()">Disconnect</button>
                <button onclick="sendPing()">Send Ping</button>
                <button onclick="requestData()">Request Data</button>
            </div>
            
            <h3>Messages:</h3>
            <div id="messages"></div>
        </div>

        <script>
            let ws = null;
            const status = document.getElementById('status');
            const messages = document.getElementById('messages');
            const connectBtn = document.getElementById('connectBtn');
            const disconnectBtn = document.getElementById('disconnectBtn');

            function connect() {
                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                const wsUrl = `${protocol}//${window.location.host}/ws/climate-data`;
                
                ws = new WebSocket(wsUrl);
                
                ws.onopen = function(event) {
                    status.textContent = 'Connected to Climate Data Stream';
                    status.className = 'status connected';
                    connectBtn.disabled = true;
                    disconnectBtn.disabled = false;
                    addMessage('Connected to WebSocket');
                };
                
                ws.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    addMessage(`Received: ${JSON.stringify(data, null, 2)}`);
                };
                
                ws.onclose = function(event) {
                    status.textContent = 'Disconnected';
                    status.className = 'status disconnected';
                    connectBtn.disabled = false;
                    disconnectBtn.disabled = true;
                    addMessage('Disconnected from WebSocket');
                };
                
                ws.onerror = function(error) {
                    addMessage(`Error: ${error}`);
                };
            }

            function disconnect() {
                if (ws) {
                    ws.close();
                }
            }

            function sendPing() {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({type: 'ping'}));
                    addMessage('Sent ping');
                }
            }

            function requestData() {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({
                        type: 'request_data',
                        data_type: 'latest_climate'
                    }));
                    addMessage('Requested latest climate data');
                }
            }

            function addMessage(message) {
                const div = document.createElement('div');
                div.className = 'message';
                div.textContent = `${new Date().toLocaleTimeString()}: ${message}`;
                messages.appendChild(div);
                messages.scrollTop = messages.scrollHeight;
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@router.get("/stats")
async def get_websocket_stats():
    """Get WebSocket connection statistics"""
    handler = get_websocket_handler()
    return handler.get_connection_stats()

@router.post("/broadcast-alert")
async def broadcast_alert(alert: Dict[str, Any]):
    """Broadcast an alert to all connected clients"""
    handler = get_websocket_handler()
    await handler.broadcast_alert(alert)
    return {"message": "Alert broadcasted successfully"}

@router.post("/broadcast-status")
async def broadcast_system_status(status: Dict[str, Any]):
    """Broadcast system status to dashboard clients"""
    handler = get_websocket_handler()
    await handler.broadcast_system_status(status)
    return {"message": "Status broadcasted successfully"}
