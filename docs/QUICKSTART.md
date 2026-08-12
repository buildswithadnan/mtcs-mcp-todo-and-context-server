# Quick Start Guide

## Installation

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate virtual environment:**
   
   Windows (PowerShell):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   
   Windows (CMD):
   ```cmd
   venv\Scripts\activate.bat
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Server

### Development Mode (with auto-reload)
```bash
python app.py
```

### Production Mode
```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Testing the Server

1. **Check health endpoint:**
   ```bash
   curl http://localhost:8000/health
   ```

2. **View API documentation:**
   Open your browser to: `http://localhost:8000/docs`

3. **MCP endpoint is at:**
   `http://localhost:8000/mcp`

## Connecting AI Clients

### Claude Desktop

Add to your MCP settings file:

```json
{
  "mcpServers": {
    "todo-context": {
      "command": "uvicorn",
      "args": ["app:app", "--host", "localhost", "--port", "8000"],
      "cwd": "/path/to/mcp-todo-context-server",
      "env": {}
    }
  }
}
```

## Available MCP Tools

1. **create_todo** - Create a new todo
2. **list_todos** - List project todos
3. **complete_todo** - Mark todo as done
4. **delete_todo** - Delete a todo
5. **append_context_note** - Add context note
6. **get_project_summary** - Get resume-work summary
7. **list_projects** - List all projects

## Example Usage

### Create a Todo
```json
{
  "project_name": "my-app",
  "title": "Implement authentication",
  "description": "Add JWT-based auth",
  "priority": "high"
}
```

### Get Project Summary
```json
{
  "project_name": "my-app",
  "recent_notes_count": 5
}
```

## Data Storage

Data is stored in `data/data.json` and persists across restarts.

## Troubleshooting

### Port already in use
Change the port in app.py or use:
```bash
uvicorn app:app --port 8001
```

### Virtual environment issues
Make sure you're in the activated venv:
- Windows: You should see `(venv)` in your prompt
- Run `where python` to verify you're using the venv Python

### Import errors
Reinstall dependencies:
```bash
pip install --upgrade -r requirements.txt
```
