#!/usr/bin/env python3
"""
WebSocket Test Script for Climaris

This script tests the WebSocket functionality for real-time climate data streaming.
"""

import asyncio
import websockets
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_websocket_connection():
    """Test WebSocket connection and message handling"""
    
    # WebSocket URL (adjust port if needed)
    uri = "ws://localhost:8765"
    
    try:
        logger.info(f"Connecting to WebSocket: {uri}")
        
        async with websockets.connect(uri) as websocket:
            logger.info("✅ Connected to WebSocket successfully!")
            
            # Send ping message
            ping_message = {
                "type": "ping",
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send(json.dumps(ping_message))
            logger.info("📤 Sent ping message")
            
            # Request latest climate data
            data_request = {
                "type": "request_data",
                "data_type": "latest_climate"
            }
            await websocket.send(json.dumps(data_request))
            logger.info("📤 Requested latest climate data")
            
            # Listen for messages for 30 seconds
            logger.info("👂 Listening for messages for 30 seconds...")
            
            try:
                async for message in websocket:
                    data = json.loads(message)
                    logger.info(f"📥 Received message: {data.get('type', 'unknown')}")
                    
                    if data.get('type') == 'pong':
                        logger.info("🏓 Received pong response")
                    elif data.get('type') == 'climate_data_update':
                        logger.info(f"🌡️ Climate data update: {len(data.get('data', []))} records")
                    elif data.get('type') == 'alert':
                        logger.info(f"🚨 Alert received: {data.get('alerts', [])}")
                    elif data.get('type') == 'data_response':
                        logger.info(f"📊 Data response: {len(data.get('data', []))} records")
                    
                    # Break after 30 seconds
                    if datetime.now().timestamp() - start_time > 30:
                        break
                        
            except asyncio.TimeoutError:
                logger.info("⏰ Timeout reached")
                
    except ConnectionRefusedError:
        logger.error("❌ Connection refused. Make sure the FastAPI server is running on port 5001")
    except Exception as e:
        logger.error(f"❌ WebSocket error: {e}")

async def test_multiple_connections():
    """Test multiple WebSocket connections"""
    
    async def client_task(client_id: int):
        uri = f"ws://localhost:8765"
        try:
            async with websockets.connect(uri) as websocket:
                logger.info(f"Client {client_id} connected")
                
                # Send a message
                message = {
                    "type": "ping",
                    "client_id": client_id,
                    "timestamp": datetime.now().isoformat()
                }
                await websocket.send(json.dumps(message))
                
                # Listen for a few messages
                for i in range(5):
                    try:
                        response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                        data = json.loads(response)
                        logger.info(f"Client {client_id} received: {data.get('type')}")
                    except asyncio.TimeoutError:
                        logger.info(f"Client {client_id} timeout")
                        break
                        
        except Exception as e:
            logger.error(f"Client {client_id} error: {e}")
    
    # Create multiple client connections
    tasks = [client_task(i) for i in range(3)]
    await asyncio.gather(*tasks, return_exceptions=True)

def main():
    """Main test function"""
    logger.info("🚀 Starting WebSocket tests for Climaris")
    logger.info("=" * 50)
    
    # Test single connection
    logger.info("Test 1: Single WebSocket connection")
    start_time = datetime.now().timestamp()
    asyncio.run(test_websocket_connection())
    
    logger.info("\n" + "=" * 50)
    
    # Test multiple connections
    logger.info("Test 2: Multiple WebSocket connections")
    asyncio.run(test_multiple_connections())
    
    logger.info("\n🎉 WebSocket tests completed!")

if __name__ == "__main__":
    main()
