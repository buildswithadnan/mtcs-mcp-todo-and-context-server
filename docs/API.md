# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "MCP Todo & Context Server",
  "version": "1.0.0"
}
```

### Root Information
```http
GET /
```

**Response:**
```json
{
  "service": "MCP Todo & Context Server",
  "version": "1.0.0",
  "endpoints": {
    "mcp": "/mcp - MCP protocol endpoint",
    "health": "/health - Health check"
  },
  "documentation": "/docs - API documentation"
}
```

### MCP Endpoint
```http
POST /mcp
```

The MCP endpoint handles Model Context Protocol requests. Connect MCP clients to this endpoint.

## MCP Tools Reference

### 1. create_todo

**Description:** Create a new todo item for a project.

**Parameters:**
- `project_name` (string, required): Name of the project
- `title` (string, required): Todo title
- `description` (string, optional): Detailed description
- `priority` (string, optional): Priority level - "low", "medium", or "high" (default: "medium")

**Returns:**
```json
{
  "success": true,
  "todo": {
    "id": "20260813103000123456",
    "title": "Implement authentication",
    "description": "Add JWT-based auth",
    "priority": "high",
    "done": false,
    "created": "2026-08-13T10:30:00.000Z",
    "completed": null
  },
  "message": "Todo 'Implement authentication' created in project 'my-app'"
}
```

### 2. list_todos

**Description:** List todos for a project.

**Parameters:**
- `project_name` (string, required): Name of the project
- `filter_status` (string, optional): Filter - "open", "done", or null for all todos

**Returns:**
```json
{
  "success": true,
  "project": "my-app",
  "filter": "open",
  "count": 2,
  "todos": [
    {
      "id": "20260813103000123456",
      "title": "Implement authentication",
      "description": "Add JWT-based auth",
      "priority": "high",
      "done": false,
      "created": "2026-08-13T10:30:00.000Z",
      "completed": null
    }
  ]
}
```

### 3. complete_todo

**Description:** Mark a todo as complete.

**Parameters:**
- `project_name` (string, required): Name of the project
- `todo_id` (string, required): ID of the todo to complete

**Returns:**
```json
{
  "success": true,
  "message": "Todo 20260813103000123456 marked as complete"
}
```

### 4. delete_todo

**Description:** Delete a todo permanently.

**Parameters:**
- `project_name` (string, required): Name of the project
- `todo_id` (string, required): ID of the todo to delete

**Returns:**
```json
{
  "success": true,
  "message": "Todo 20260813103000123456 deleted from project 'my-app'"
}
```

### 5. append_context_note

**Description:** Append a context note to a project's history.

**Parameters:**
- `project_name` (string, required): Name of the project
- `note` (string, required): Context note text (free-form)
- `status` (string, optional): Optional new status label for the project

**Returns:**
```json
{
  "success": true,
  "project": "my-app",
  "status": "in-progress",
  "note_added": {
    "timestamp": "2026-08-13T10:30:00.000Z",
    "note": "Completed user authentication module"
  },
  "message": "Context note added to project 'my-app'"
}
```

### 6. get_project_summary

**Description:** Get a comprehensive project summary for resuming work.

**Parameters:**
- `project_name` (string, required): Name of the project
- `recent_notes_count` (integer, optional): Number of recent notes to include (default: 10)

**Returns:**
```json
{
  "success": true,
  "project": "my-app",
  "exists": true,
  "status": "in-progress",
  "recent_notes": [
    {
      "timestamp": "2026-08-13T10:30:00.000Z",
      "note": "Completed user authentication module"
    }
  ],
  "open_todos": [
    {
      "id": "20260813103000123456",
      "title": "Add password reset",
      "description": "Implement email-based password reset",
      "priority": "high",
      "done": false,
      "created": "2026-08-13T10:30:00.000Z",
      "completed": null
    }
  ],
  "open_todo_count": 1,
  "total_notes": 5
}
```

### 7. list_projects

**Description:** List all known projects.

**Parameters:** None

**Returns:**
```json
{
  "success": true,
  "count": 2,
  "projects": [
    {
      "name": "my-app",
      "status": "in-progress",
      "open_todo_count": 1,
      "total_todos": 3,
      "total_notes": 5
    },
    {
      "name": "another-project",
      "status": "active",
      "open_todo_count": 0,
      "total_todos": 2,
      "total_notes": 10
    }
  ]
}
```

## Error Responses

All tools return error responses in the following format:

```json
{
  "error": "Error message describing what went wrong"
}
```

Common errors:
- Invalid priority value (must be "low", "medium", or "high")
- Todo not found for given project and ID
- Project not found (for operations requiring existing projects)

## Data Storage

All data is persisted in `data/data.json` with the following structure:

```json
{
  "projects": {
    "project-name": {
      "name": "project-name",
      "status": "active",
      "context_log": [
        {
          "timestamp": "2026-08-13T10:30:00.000Z",
          "note": "Context note text"
        }
      ],
      "todos": [
        {
          "id": "20260813103000123456",
          "title": "Todo title",
          "description": "Description",
          "priority": "medium",
          "done": false,
          "created": "2026-08-13T10:30:00.000Z",
          "completed": null
        }
      ]
    }
  }
}
```

## Client Integration

### MCP Client Configuration (Claude Desktop)

```json
{
  "mcpServers": {
    "todo-context": {
      "command": "uvicorn",
      "args": ["app:app", "--host", "localhost", "--port", "8000"],
      "cwd": "/path/to/mcp-todo-context-server"
    }
  }
}
```

### Testing with curl

```bash
# Health check
curl http://localhost:8000/health

# View OpenAPI docs
open http://localhost:8000/docs
```
