#!/usr/bin/env python3
"""
Polypad MCP Server - Phase 1 MVP
Direct JSON passing, no templates, minimal session management
"""

import asyncio
import json
import uuid
import websockets
import threading
import http.server
import socketserver
from pathlib import Path
from typing import Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple connection tracking (WebSocket connection = session)
active_connections: Dict[str, Any] = {}

class HttpHandler(http.server.SimpleHTTPRequestHandler):
  """Serve static files from the static directory"""
  def __init__(self, *args, **kwargs):
    static_dir = Path(__file__).parent / "static"
    super().__init__(*args, directory=str(static_dir), **kwargs)
  
  def log_message(self, format, *args):
    # Suppress HTTP server logs for cleaner output
    pass

def start_http_server():
  """Start HTTP server to serve the Polypad HTML page"""
  try:
    with socketserver.TCPServer(("", 8080), HttpHandler) as httpd:
      logger.info("HTTP server running on http://localhost:8080")
      httpd.serve_forever()
  except Exception as e:
    logger.error(f"HTTP server error: {e}")

async def handle_websocket(websocket):
  """Handle WebSocket connections from the HTML page"""
  connection_id = str(uuid.uuid4())
  active_connections[connection_id] = websocket
  logger.info(f"New WebSocket connection: {connection_id}")
  
  try:
    async for message in websocket:
      try:
        data = json.loads(message)
        logger.info(f"Received: {data}")
        logger.info(f"Message type: '{data.get('type')}'")
        
        if data.get("type") == "connect":
          # Simple connection acknowledgment
          await websocket.send(json.dumps({
            "type": "connected",
            "connection_id": connection_id,
            "status": "ready"
          }))
        
        elif data.get("type") == "command":
          # Forward command to all other connected clients (HTML pages)
          logger.info(f"Broadcasting command: {data.get('command')} to {len(active_connections)-1} other clients")
          logger.info(f"Total connections: {len(active_connections)}")
          logger.info(f"Connection IDs: {list(active_connections.keys())}")
          
          forwarded = 0
          for conn_id, conn in active_connections.items():
            if conn != websocket:  # Don't send back to sender
              try:
                await conn.send(json.dumps(data))
                logger.info(f"Successfully sent command to connection {conn_id}")
                forwarded += 1
              except Exception as e:
                logger.error(f"Failed to send to {conn_id}: {e}")
          
          logger.info(f"Forwarded to {forwarded} connections")
          
        elif data.get("type") == "response":
          # Handle responses from HTML page (for MCP tools)
          logger.info(f"Command response: {data}")
        
      except json.JSONDecodeError:
        logger.error(f"Invalid JSON received: {message}")
      except Exception as e:
        logger.error(f"Error handling message: {e}")
        
  except websockets.exceptions.ConnectionClosed:
    logger.info(f"WebSocket connection closed: {connection_id}")
  finally:
    active_connections.pop(connection_id, None)

async def send_command_to_workspace(command_data: Dict[str, Any]) -> Dict[str, Any]:
  """Send command to the active workspace and wait for response"""
  if not active_connections:
    return {"error": "No active workspace connections"}
  
  # For MVP, send to the first available connection
  connection = next(iter(active_connections.values()))
  
  try:
    message_id = str(uuid.uuid4())
    command_data["message_id"] = message_id
    command_data["type"] = "command"
    
    await connection.send(json.dumps(command_data))
    logger.info(f"Sent command: {command_data['command']}")
    
    # For MVP, return success immediately
    # In Phase 2, we could wait for actual response
    return {"success": True, "message_id": message_id}
    
  except Exception as e:
    logger.error(f"Error sending command: {e}")
    return {"error": str(e)}

# MCP Server Implementation
import sys
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

app = Server("polypad-mcp")

@app.list_tools()
async def list_tools() -> list[Tool]:
  """List available MCP tools"""
  return [
    Tool(
      name="start_polypad_session",
      description="Start a new Polypad workspace session",
      inputSchema={
        "type": "object",
        "properties": {
          "user_id": {
            "type": "string",
            "description": "User identifier (optional)",
            "default": "default"
          }
        }
      }
    ),
    Tool(
      name="create_math_workspace",
      description="Create a math problem workspace in Polypad",
      inputSchema={
        "type": "object",
        "properties": {
          "problem_description": {
            "type": "string",
            "description": "Natural language description of the math problem"
          },
          "workspace_data": {
            "type": "object",
            "description": "Polypad workspace configuration with tiles array",
            "properties": {
              "tiles": {
                "type": "array",
                "items": {
                  "type": "object",
                  "properties": {
                    "type": {
                      "type": "string",
                      "description": "Tile type: number, text, algebra, fraction, etc."
                    },
                    "properties": {
                      "type": "object",
                      "description": "Tile-specific properties (value, text, x, y, etc.)"
                    }
                  }
                }
              }
            }
          }
        },
        "required": ["problem_description", "workspace_data"]
      }
    ),
    Tool(
      name="read_workspace_state",
      description="Read current state of the Polypad workspace",
      inputSchema={
        "type": "object",
        "properties": {}
      }
    )
  ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
  """Handle MCP tool calls"""
  
  if name == "start_polypad_session":
    user_id = arguments.get("user_id", "default")
    session_id = f"sess_{uuid.uuid4().hex[:12]}"
    
    result = {
      "success": True,
      "session_id": session_id,
      "workspace_url": "http://localhost:8080/polypad_workspace.html",
      "instructions": [
        "1. Open this URL in your browser:",
        "   http://localhost:8080/polypad_workspace.html",
        "2. Connection will happen automatically",
        "3. Start creating math problems with create_math_workspace tool"
      ],
      "connection_status": f"Active connections: {len(active_connections)}"
    }
    
    return [TextContent(type="text", text=json.dumps(result, indent=2))]
  
  elif name == "create_math_workspace":
    problem_description = arguments["problem_description"]
    workspace_data = arguments["workspace_data"]
    
    command = {
      "command": "load_workspace",
      "payload": workspace_data,
      "problem_description": problem_description
    }
    
    result = await send_command_to_workspace(command)
    
    return [TextContent(type="text", text=json.dumps({
      "problem": problem_description,
      "workspace_created": result.get("success", False),
      "tiles_count": len(workspace_data.get("tiles", [])),
      "result": result
    }, indent=2))]
  
  elif name == "read_workspace_state":
    command = {
      "command": "read_workspace",
      "payload": {}
    }
    
    result = await send_command_to_workspace(command)
    
    return [TextContent(type="text", text=json.dumps({
      "workspace_state": result
    }, indent=2))]
  
  else:
    return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
  """Main server startup"""
  # Start HTTP server in background thread
  http_thread = threading.Thread(target=start_http_server, daemon=True)
  http_thread.start()
  
  # Start WebSocket server in background
  websocket_server = await websockets.serve(handle_websocket, "localhost", 8765)
  logger.info("WebSocket server running on ws://localhost:8765")
  
  # Start MCP server
  async with stdio_server() as (read_stream, write_stream):
    await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
  asyncio.run(main())