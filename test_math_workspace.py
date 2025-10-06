#!/usr/bin/env python3
"""
Test script to send math workspace commands to the Polypad interface
This simulates what the LLM would send via MCP tools
"""

import asyncio
import json
import websockets

async def test_math_problem():
  """Test creating a unit rate math problem workspace"""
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
      print(f"✅ Handshake: {data}")
      
      # Test unit rate problem: "7 hours for 4 lawns, how many lawns in 35 hours?"
      unit_rate_workspace = {
        "type": "command",
        "command": "load_workspace",
        "message_id": "test-001",
        "payload": {
          "tiles": [
            # Given information
            {
              "type": "number",
              "properties": {"value": 7, "x": 100, "y": 100}
            },
            {
              "type": "text", 
              "properties": {"text": "hours", "x": 200, "y": 100}
            },
            {
              "type": "text",
              "properties": {"text": "for", "x": 300, "y": 100}
            },
            {
              "type": "number",
              "properties": {"value": 4, "x": 400, "y": 100}
            },
            {
              "type": "text",
              "properties": {"text": "lawns", "x": 500, "y": 100}
            },
            
            # Question setup
            {
              "type": "text",
              "properties": {"text": "Rate:", "x": 100, "y": 200}
            },
            {
              "type": "fraction",
              "properties": {"numerator": 4, "denominator": 7, "x": 200, "y": 200}
            },
            {
              "type": "text",
              "properties": {"text": "lawns/hour", "x": 350, "y": 200}
            },
            
            # Question
            {
              "type": "text",
              "properties": {"text": "In 35 hours:", "x": 100, "y": 300}
            },
            {
              "type": "number",
              "properties": {"value": 35, "x": 250, "y": 300}
            },
            {
              "type": "text",
              "properties": {"text": "× (4/7) = ?", "x": 350, "y": 300}
            }
          ]
        },
        "problem_description": "Unit rate problem: 7 hours for 4 lawns, how many lawns in 35 hours?"
      }
      
      print("📊 Sending unit rate problem workspace...")
      await websocket.send(json.dumps(unit_rate_workspace))
      
      # Wait for response
      try:
        response = await asyncio.wait_for(websocket.recv(), timeout=3.0)
        data = json.loads(response)
        print(f"✅ Workspace response: {data}")
      except asyncio.TimeoutError:
        print("⏰ No immediate response (normal for current setup)")
      
      # Test reading workspace
      print("\n📖 Testing read workspace...")
      read_command = {
        "type": "command",
        "command": "read_workspace",
        "message_id": "test-002",
        "payload": {}
      }
      
      await websocket.send(json.dumps(read_command))
      
      # Wait a bit to see the tiles in the browser
      print("\n🎯 Check your browser to see the math tiles!")
      print("   Open: http://localhost:8080/polypad_workspace.html")
      print("   Click 'Debug' to see the tile creation logs")
      
      await asyncio.sleep(2)
      
  except Exception as e:
    print(f"❌ Test failed: {e}")

async def test_simple_algebra():
  """Test creating a simple algebra problem"""
  try:
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
      print("\n🧮 Testing algebra problem...")
      
      algebra_workspace = {
        "type": "command",
        "command": "load_workspace",
        "message_id": "test-003",
        "payload": {
          "tiles": [
            {
              "type": "text",
              "properties": {"text": "Solve:", "x": 100, "y": 100}
            },
            {
              "type": "algebra",
              "properties": {"expression": "2x + 5 = 13", "x": 200, "y": 100}
            },
            {
              "type": "text",
              "properties": {"text": "Step 1:", "x": 100, "y": 200}
            },
            {
              "type": "algebra",
              "properties": {"expression": "2x = 13 - 5", "x": 200, "y": 200}
            },
            {
              "type": "text",
              "properties": {"text": "Step 2:", "x": 100, "y": 300}
            },
            {
              "type": "algebra",
              "properties": {"expression": "2x = 8", "x": 200, "y": 300}
            },
            {
              "type": "text",
              "properties": {"text": "Answer:", "x": 100, "y": 400}
            },
            {
              "type": "algebra",
              "properties": {"expression": "x = 4", "x": 200, "y": 400}
            }
          ]
        },
        "problem_description": "Solve linear equation: 2x + 5 = 13"
      }
      
      await websocket.send(json.dumps(algebra_workspace))
      print("✅ Sent algebra problem")
      
      await asyncio.sleep(1)
      
  except Exception as e:
    print(f"❌ Algebra test failed: {e}")

async def main():
  print("🧪 Testing Math Workspace Commands...")
  print("Make sure the server is running: python mcp_server/main.py")
  print("And browser is open: http://localhost:8080/polypad_workspace.html\n")
  
  await test_math_problem()
  await test_simple_algebra()
  
  print("\n✨ Tests complete!")
  print("\n📋 What you should see in browser:")
  print("1. Fallback Polypad interface with math tiles")
  print("2. Debug panel showing tile creation")
  print("3. Connected status in top-right")

if __name__ == "__main__":
  asyncio.run(main())