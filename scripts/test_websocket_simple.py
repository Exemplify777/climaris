#!/usr/bin/env python3
"""
Simple WebSocket Test for Climaris

This script creates a simple WebSocket server to test the WebSocket functionality.
"""

import asyncio
import websockets
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def handle_client(websocket, path):
    """Handle WebSocket client connections"""
    logger.info(f"Client connected from {websocket.remote_address}")
    
    try:
        async for message in websocket:
            data = json.loads(message)
            logger.info(f"Received: {data}")
            
            # Echo back the message
            response = {
                "type": "echo",
                "original_message": data,
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send(json.dumps(response))
            
            # Send a climate data update
            climate_update = {
                "type": "climate_data_update",
                "timestamp": datetime.now().isoformat(),
                "data": [
                    {
                        "station_id": "KJFK",
                        "measurement_type": "temperature",
                        "value": 25.5,
                        "unit": "C",
                        "timestamp": datetime.now().isoformat()
                    }
                ]
            }
            await websocket.send(json.dumps(climate_update))
            
    except websockets.exceptions.ConnectionClosed:
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"Error handling client: {e}")

async def main():
    """Main function to start WebSocket server"""
    logger.info("Starting WebSocket server on localhost:8765")
    
    server = await websockets.serve(handle_client, "localhost", 8765)
    logger.info("WebSocket server started successfully!")
    
    # Keep the server running
    await server.wait_closed()

if __name__ == "__main__":
    asyncio.run(main())
