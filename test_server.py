#!/usr/bin/env python3
"""
Quick test script to verify the MCP server works
Run this to test the server without LLM integration
"""

import asyncio
import json
import websockets

async def test_websocket_connection():
  """Test direct WebSocket connection to the server"""
  try:
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
      print("✅ Connected to WebSocket server")
      
      # Test connection handshake
      await websocket.send(json.dumps({
        "type": "connect",
        "test": True
      }))
      
      response = await websocket.recv()
      data = json.loads(response)
      print(f"✅ Handshake response: {data}")
      
      # Test workspace command
      test_workspace = {
        "command": "load_workspace",
        "payload": {
          "tiles": [
            {
              "type": "number",
              "properties": {"value": 7, "x": 100, "y": 100}
            },
            {
              "type": "text", 
              "properties": {"text": "hours", "x": 200, "y": 100}
            },
            {
              "type": "number",
              "properties": {"value": 4, "x": 100, "y": 200}
            },
            {
              "type": "text",
              "properties": {"text": "lawns", "x": 200, "y": 200}
            }
          ]
        }
      }
      
      await websocket.send(json.dumps(test_workspace))
      print("✅ Sent test workspace command")
      
      # Wait a bit for any responses
      try:
        response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
        data = json.loads(response)
        print(f"✅ Workspace response: {data}")
      except asyncio.TimeoutError:
        print("⏰ No immediate response (normal for MVP)")
      
  except Exception as e:
    print(f"❌ WebSocket test failed: {e}")

def test_http_server():
  """Test HTTP server availability"""
  import urllib.request
  try:
    response = urllib.request.urlopen("http://localhost:8080/polypad_workspace.html")
    if response.status == 200:
      print("✅ HTTP server serving HTML page")
    else:
      print(f"❌ HTTP server returned status: {response.status}")
  except Exception as e:
    print(f"❌ HTTP server test failed: {e}")

async def main():
  print("🧪 Testing Polypad MCP Server...")
  print("\n1. Testing HTTP server:")
  test_http_server()
  
  print("\n2. Testing WebSocket connection:")
  await test_websocket_connection()
  
  print("\n✨ Test complete!")
  print("\n📋 Next steps:")
  print("1. Start the server: python mcp_server/main.py")
  print("2. Open browser: http://localhost:8080/polypad_workspace.html")
  print("3. Check connection status in top-right corner")
  print("4. Use Debug panel to see WebSocket messages")

if __name__ == "__main__":
  asyncio.run(main())