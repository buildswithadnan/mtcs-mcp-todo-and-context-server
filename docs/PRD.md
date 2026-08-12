# Product Requirements Document: Todo & Project Context Server (MCP)

**Version:** 1.0  
**Status:** Draft  
**Last Updated:** August 13, 2026

---

## 1. Overview

A lightweight backend service that gives AI clients two core capabilities: managing per-project todo lists, and recording/retrieving running context notes about a project's state. For v1 it's exposed through a single MCP endpoint (for MCP-aware clients like Claude Desktop), deployed as a single web service.

---

## 2. Problem Statement

AI coding/research assistants lose all working context between sessions. Every new conversation starts from zero — no memory of what tasks are pending, what was last worked on, or what decisions were already made on a given project. Re-explaining project state at the start of every session wastes time and is easy to do inconsistently.

There's no lightweight, self-hosted way to give an AI client persistent, structured memory of "what's on my plate" and "where did I leave off," queryable through a standard protocol rather than a bespoke integration per client.

---

## 3. Goals

1. Let a client add, list, complete, and delete todo items, scoped to a named project.
2. Let a client save short context notes about a project's state, and retrieve a summary (status + recent notes + open todos) at the start of a new session.
3. Support multiple projects independently, each with its own todos and context history.
4. Be reachable by MCP clients through a single deployment.
5. Be deployable as a single web service with persistent storage.

---

## 4. Non-Goals

- **Not** a general-purpose project management tool (no assignees, due-date scheduling, Gantt views, subtasks, dependencies).
- **Not** a multi-user/team system in v1 — single-user, single-tenant.
- **Not** building a UI — this is an API-only backend; any dashboard is a future consumer of it.
- **Not** handling authentication/authorization beyond a basic bearer-token gate for v1.

---

## 5. Users

- **Primary:** The developer themselves, connecting their own AI client (e.g. Claude Desktop) to track their own projects across sessions.
- **Secondary:** Any script or lightweight client that wants programmatic todo/context access via MCP protocol.

---

## 6. Functional Requirements

### 6.1 Todo Management

| ID | Requirement |
|----|-------------|
| F1 | Client can create a todo under a named project with title, optional description, and priority (low/medium/high). |
| F2 | Client can list a project's todos, optionally filtered to open-only or done-only. |
| F3 | Client can mark a todo complete by its id. |
| F4 | Client can delete a todo by its id. |
| F5 | Each todo has a system-generated unique id and creation timestamp. |

### 6.2 Project Context

| ID | Requirement |
|----|-------------|
| F6 | Client can append a context note (free text) to a project's history, optionally updating a status label at the same time. |
| F7 | Client can retrieve a project's current status, its N most recent context notes, and its open todos in a single call — the "resume work" summary. |
| F8 | Context notes are append-only and timestamped; nothing is overwritten. |

### 6.3 Project Directory

| ID | Requirement |
|----|-------------|
| F9 | Client can list all known projects with status and open-todo count. |
| F10 | A project is created implicitly the first time a todo or context note references it — no separate "create project" step required. |

### 6.4 Access Protocol

| ID | Requirement |
|----|-------------|
| F11 | All functionality above is exposed as MCP tools over HTTP transport, mounted at a single endpoint, `/mcp`. |
| F12 | A GET `/health` endpoint reports service status. |
| F13 | Only one MCP server/endpoint is exposed for v1. |

---

## 7. Data Model

```
Project
├── name: string (unique key)
├── status: string
├── context_log: [ { timestamp, note } ]   — append-only
└── todos: [ Todo ]

Todo
├── id: string (generated)
├── title: string
├── description: string
├── priority: enum(low, medium, high)
├── done: boolean
├── created: timestamp
└── completed: timestamp (nullable)
```

---

## 8. Non-Functional Requirements

- **Persistence:** Data must survive a process restart (local JSON file on disk — not in-memory only).
- **Latency:** Single-user tool-call workload; no specific SLA needed, but calls should complete well under 1s given the data sizes involved (single-digit MB at most).
- **Portability:** Runs directly via uvicorn on any machine with Python installed in v1; no containerization dependency for now.
- **Simplicity over scale:** v1 explicitly optimizes for one user / one instance, not concurrent multi-instance access.

---

## 9. Tech Stack

| Component | Technology | Notes |
|-----------|-----------|-------|
| **Language** | Python 3.8+ | |
| **Web Framework** | FastAPI | Serves the MCP mount |
| **MCP Layer** | FastMCP (prefecthq/fastmcp) | Official Python SDK with automatic schema generation |
| **Storage (v1)** | JSON file | On mounted volume; swappable later for SQLite/Postgres |
| **Deployment (v1)** | uvicorn | Run directly on host; containerization is a later step |

### 9.1 Project Structure

```
mcp-todo-context-server/
├── app.py              # FastAPI entry point — mounts /mcp and defines /health
├── server.py           # FastMCP instance + tool definitions
├── storage.py          # Persistence layer — reads/writes data.json
├── data/
│   └── data.json       # Runtime data file (auto-created)
├── docs/
│   └── PRD.md          # This document
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

**Architecture Notes:**
- `storage.py` is the only file that touches persistence — everything else calls into it.
- `server.py` wraps each storage function as an `@mcp.tool` and exposes the mcp object; no FastAPI code here.
- `app.py` is the only file that imports FastAPI — mounts mcp from server.py at `/mcp` and defines `/health`.

---

## 10. MCP Tools

The following tools are exposed via the MCP protocol:

### Todo Management Tools

1. **create_todo**
   - **Parameters:** project_name, title, description (optional), priority (optional: low/medium/high)
   - **Returns:** Created todo with id and timestamps

2. **list_todos**
   - **Parameters:** project_name, filter_status (optional: "open"/"done"/null)
   - **Returns:** List of todos matching filter

3. **complete_todo**
   - **Parameters:** project_name, todo_id
   - **Returns:** Success status

4. **delete_todo**
   - **Parameters:** project_name, todo_id
   - **Returns:** Success status

### Context Management Tools

5. **append_context_note**
   - **Parameters:** project_name, note, status (optional)
   - **Returns:** Confirmation with added note

6. **get_project_summary**
   - **Parameters:** project_name, recent_notes_count (default: 10)
   - **Returns:** Status, recent notes, and all open todos

### Project Directory Tools

7. **list_projects**
   - **Parameters:** None
   - **Returns:** All projects with status and todo counts

---

## 11. Technical Implementation Details

### FastMCP Integration

The server uses FastMCP with the following patterns:

```python
# Correct import
from fastmcp import FastMCP

# Initialize MCP server
mcp = FastMCP("Todo & Context Server")

# Define tools with @mcp.tool decorator (no parentheses)
@mcp.tool
def create_todo(project_name: str, title: str) -> dict:
    """Tool description"""
    pass

# Create ASGI app with path="/" since mounting at /mcp
mcp_app = mcp.http_app(path="/")

# FastAPI integration with lifespan
app = FastAPI(lifespan=mcp_app.lifespan)
app.mount("/mcp", mcp_app)
```

**Key Points:**
- Use `@mcp.tool` **without** parentheses for decorator
- Import from `fastmcp` not `mcp.server.fastmcp`
- Pass `mcp_app.lifespan` to FastAPI constructor for session management
- Use `mcp.http_app(path="/")` when mounting at a subpath

---

## 12. Out of Scope for v1

- A separate plain JSON-RPC 2.0 endpoint — deferred; only one MCP endpoint for now
- Multi-user auth, roles, or permissions
- Reminders/notifications, due dates, recurring tasks
- Rich querying/search across context notes
- A web or mobile UI
- Real-time sync (websockets/push) — clients poll/call as needed
- Docker containerization — direct uvicorn deployment only

---

## 13. Open Questions

1. Should context notes support tags/categories (e.g. decision, blocker) for filtering, or stay flat free-text for v1?
2. Is a bearer token sufficient for v1 auth, or is this only ever accessed over localhost / a private network?
3. At what data size (projects, todos, notes) does the JSON-file storage need to move to a real database?

---

## 14. Success Criteria

1. ✅ An AI client can, in one call, retrieve enough context to resume a project without the user re-explaining status.
2. ✅ Todos and context notes persist correctly across server restarts and redeploys.
3. ✅ The MCP endpoint returns correct, spec-compliant responses for all tool operations.
4. ✅ Server starts cleanly with `python app.py` or `uvicorn app:app --reload`.
5. ✅ All 7 MCP tools are accessible and functional from an MCP client.

---

## 15. Future Roadmap

### v1.1 - Enhanced Storage
- SQLite backend option
- Data migration utilities
- Backup/restore functionality

### v1.2 - Enhanced Features
- Tags/categories for context notes
- Search and filtering capabilities
- Due dates for todos (optional)

### v2.0 - Production Ready
- Docker containerization
- Multi-user support with authentication
- Web dashboard UI
- WebSocket support for real-time updates
- API rate limiting and monitoring

---

## 16. Deployment Instructions

### Development
```bash
# Activate virtual environment
.\venv\Scripts\activate

# Run server
python app.py
```

### Production
```bash
# Activate virtual environment
.\venv\Scripts\activate

# Run with uvicorn
uvicorn app:app --host 0.0.0.0 --port 8000
```

---

## 17. References

- [FastMCP Documentation](https://github.com/prefecthq/fastmcp)
- [Model Context Protocol Specification](https://modelcontextprotocol.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Document Control:**
- **Author:** Development Team
- **Reviewers:** [To be added]
- **Approval:** [Pending]
