#!/usr/bin/env python
# Simple websocket client test script for MystiConnect AI

import asyncio
import websockets
import json
import sys

async def test_websocket_connection():
    """Test connection to the WebSocket server"""
    print("Attempting to connect to WebSocket server on localhost:6789...")
    
    try:
        # Try to connect to the WebSocket server
        async with websockets.connect("ws://localhost:6789") as websocket:
            print("✅ Successfully connected to WebSocket server!")
            
            # Register as a test client
            await websocket.send(json.dumps({
                "type": "register",
                "clientType": "test_client"
            }))
            
            # Wait for response
            print("Waiting for response from server...")
            response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
            print(f"Server response: {response}")
            
            # Send a ping message
            print("Sending ping message...")
            await websocket.send(json.dumps({
                "type": "ping",
                "timestamp": 0
            }))
            
            # Wait for pong response
            pong = await asyncio.wait_for(websocket.recv(), timeout=5.0)
            print(f"Received pong: {pong}")
            
            print("\n✅ WebSocket test completed successfully!")
            return True
            
    except ConnectionRefusedError:
        print("❌ Connection refused: The WebSocket server is not running.")
        print("Try running the server.js file first with: node novaops-discord/server.js")
        return False
        
    except asyncio.TimeoutError:
        print("❌ Connection timeout: The server did not respond in time.")
        return False
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("MystiConnect AI - WebSocket Test")
    print("================================")
    
    result = asyncio.run(test_websocket_connection())
    
    if not result:
        print("\nPossible fixes:")
        print("1. Make sure the WebSocket server is running (node novaops-discord/server.js)")
        print("2. Check if port 6789 is already in use by another application")
        print("3. Make sure your firewall is not blocking the connection")
        print("4. Check the logs in the logs/websocket.log file for errors")
        sys.exit(1) 