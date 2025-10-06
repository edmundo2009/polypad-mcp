# Architecture Decisions for Polypad MCP POC

## Key Lessons from Snap Project
1. **LLM does the intelligent work**: All intent parsing, problem understanding, and orchestration should be handled by the LLM via system prompts and schemas
2. **Templates for API formatting**: Jinja2 was crucial for converting LLM output into Snap's rigid XML format
3. **Keep server logic minimal**: The MCP server should be a thin layer for communication, not business logic

## Decision Analysis

### 1. Session Management - SIMPLIFIED
**Old Snap approach**: Complex session tracking with tokens, state persistence
**Polypad approach**: Minimal or no session management needed

**Reasoning**:
- Polypad API is stateless and well-documented
- Each workspace interaction can be independent
- No complex state synchronization needed
- Direct WebSocket connection eliminates session complexity

**Decision**: Use lightweight connection tracking only (WebSocket connection = session)

### 2. Jinja2 Templates - REPURPOSED
**Old Snap approach**: Convert LLM JSON → rigid Snap XML format
**Polypad approach**: Convert LLM JSON → Polypad API calls

**Reasoning**:
- Polypad API expects specific JSON structures for tiles/objects
- LLM output needs formatting into exact API parameters
- Templates ensure consistent API call formatting
- Easier to maintain API call patterns

**Decision**: Keep Jinja2 for LLM-to-API formatting, not XML but JSON templates

### 3. Math Problem Parsing - LLM-DRIVEN
**Approach**: LLM handles all problem understanding via system prompts

**LLM Responsibilities**:
- Parse natural language math problems
- Identify problem types (unit rate, algebra, geometry, etc.)
- Generate appropriate Polypad workspace layouts
- Output structured JSON for template processing

**Server Responsibilities**:
- Format LLM JSON using templates
- Execute Polypad API calls
- Handle WebSocket communication

## Proposed Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LLM (Claude/GPT)                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ System Prompt:                                         │ │
│  │ "Parse math problem, output Polypad workspace JSON"    │ │
│  │                                                         │ │
│  │ Input: "7 hours for 4 lawns, rate for 35 hours?"      │ │
│  │ Output: {                                              │ │
│  │   "problem_type": "unit_rate",                         │ │
│  │   "tiles": [                                           │ │
│  │     {"type": "number", "value": 7, "x": 100, "y": 100}│ │
│  │     {"type": "text", "text": "hours", "x": 150, ...}  │ │
│  │   ]                                                    │ │
│  │ }                                                      │ │
│  └────────────────────────────────────────────────────────┘ │
└───────────────────────────┬──────────────────────────────────┘
              │ MCP Protocol (STDIO)
              ▼
┌─────────────────────────────────────────────────────────────┐
│                   MCP Server (Python)                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ 1. Receive LLM JSON                                    │ │
│  │ 2. Apply Jinja2 template:                             │ │
│  │    polypad_workspace.j2 → WebSocket commands          │ │
│  │ 3. Send to HTML page via WebSocket                    │ │
│  │ 4. Serve static HTML page via HTTP                    │ │
│  └────────────────────────────────────────────────────────┘ │
└───────────────────────────┬──────────────────────────────────┘
              │ WebSocket + HTTP
              ▼
┌─────────────────────────────────────────────────────────────┐
│              Custom HTML Page + Polypad                     │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ const polypad = new Polypad('#container');            │ │
│  │                                                         │ │
│  │ ws.onmessage = (msg) => {                             │ │
│  │   const commands = JSON.parse(msg.data);              │ │
│  │   commands.forEach(cmd => {                           │ │
│  │     polypad.addTile(cmd.type, cmd.properties);        │ │
│  │   });                                                  │ │
│  │ };                                                     │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Implementation Strategy

### Phase 1: Minimal Viable POC
1. **Simple WebSocket server** - No session management
2. **Basic HTML page** - Polypad embedding + WebSocket client
3. **Direct JSON passing** - Skip templates initially
4. **Single math problem type** - Unit rate problems only

### Phase 2: Template Integration
1. **Add Jinja2 templates** for API call formatting
2. **LLM system prompt** for structured JSON output
3. **Multiple problem types** support

### Phase 3: Enhanced Features
1. **Workspace state persistence** (if needed)
2. **Error handling and recovery**
3. **UI improvements**

## File Structure (Simplified)
```
project/
├── requirements.txt ✓
├── docs/
│   ├── 1.md ✓
│   └── architecture_decisions.md ✓
├── mcp_server/
│   ├── main.py (WebSocket + HTTP server)
│   ├── templates/ (optional for Phase 2)
│   │   └── polypad_workspace.j2
│   └── static/
│       └── polypad_workspace.html
└── README.md
```

## Key Decisions Summary
- ✅ **Minimal session management**: WebSocket connection = session
- ✅ **Keep Jinja2**: For LLM JSON → Polypad API formatting
- ✅ **LLM-driven parsing**: All intelligence in system prompts
- ✅ **Thin server layer**: Just communication and formatting
- ✅ **Direct embedding**: No browser extension complexity