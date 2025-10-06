# Polypad MCP Server - Phase 1 MVP

A minimal proof-of-concept for integrating Mathigon Polypad with MCP (Model Context Protocol) for AI-driven math problem solving.

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Virtual environment already activated and requirements installed
# If not done yet:
# python -m venv venv
# source venv/bin/activate  # or venv\Scripts\activate on Windows
# pip install -r requirements.txt
```

### 2. Start the Server
```bash
python mcp_server/main.py
```

This starts:
- **WebSocket server** on `ws://localhost:8765`
- **HTTP server** on `http://localhost:8080`
- **MCP server** on STDIO (for LLM integration)

### 3. Open the Workspace
Open your browser to: http://localhost:8080/polypad_workspace.html

You should see:
- ✅ Green "Connected" status in top-right
- Empty Polypad workspace
- Debug button in bottom-right

### 4. Test the Connection
```bash
# In another terminal:
python test_server.py
```

## 🧪 Testing with LLM

Once the server is running, you can test with an LLM that supports MCP:

```bash
# Example LLM interaction:
llm "Start a Polypad session"
# Server responds with workspace URL

llm "Create a unit rate problem workspace with 7 hours for 4 lawns"
# LLM should use create_math_workspace tool with appropriate JSON
```

### Expected LLM JSON Format
The LLM should output workspace data like this:
```json
{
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
```

## 🔧 Architecture

```
LLM ←→ MCP Server ←→ WebSocket ←→ HTML Page ←→ Polypad API
     (STDIO)        (8765)        (8080)
```

### Key Components

1. **MCP Tools**:
   - `start_polypad_session` - Initialize workspace
   - `create_math_workspace` - Create problem layout
   - `read_workspace_state` - Get current state

2. **WebSocket Commands**:
   - `load_workspace` - Load tiles into Polypad
   - `create_objects` - Add new objects
   - `read_workspace` - Read current state
   - `clear_workspace` - Clear all tiles

3. **Polypad API Integration**:
   - Direct `polypad.addTile(type, properties)` calls
   - No templates needed - LLM provides proper JSON

## 🐛 Debugging

### Enable Debug Panel
Click the "Debug" button in the workspace to see:
- WebSocket connection events
- Command execution logs
- Tile creation/modification events

### Common Issues

1. **"Disconnected" status**: 
   - Check if server is running
   - Verify WebSocket port 8765 is available

2. **Polypad not loading**:
   - Check browser console for errors
   - Verify internet connection (loads from polypad.org)

3. **Tiles not appearing**:
   - Check debug panel for command errors
   - Verify JSON format matches Polypad API

## 📁 File Structure

```
project/
├── requirements.txt          # Dependencies
├── README.md                # This file
├── test_server.py           # Test script
├── docs/
│   ├── 1.md                 # Original requirements
│   └── architecture_decisions.md
└── mcp_server/
    ├── main.py              # MCP + WebSocket + HTTP server
    └── static/
        └── polypad_workspace.html  # Frontend
```

## 🎯 Next Steps (Phase 2)

- [ ] Add Jinja2 templates for complex API formatting
- [ ] Enhanced error handling and recovery
- [ ] Support for more Polypad tile types
- [ ] Workspace state persistence
- [ ] Better LLM system prompts with examples

## 📚 Polypad API Reference

Basic tile types and properties:
- `number`: `{value: 42, x: 100, y: 100}`
- `text`: `{text: "hello", x: 100, y: 100}`
- `algebra`: `{expression: "x + 5", x: 100, y: 100}`
- `fraction`: `{numerator: 3, denominator: 4, x: 100, y: 100}`

Position coordinates are in pixels from top-left corner.