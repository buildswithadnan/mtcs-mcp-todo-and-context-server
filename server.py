"""
MCP server implementation with tool definitions.
Wraps storage operations as MCP tools.
"""

from fastmcp import FastMCP
from storage import storage, Priority
from typing import Optional

# Initialize FastMCP server
mcp = FastMCP("Todo & Context Server")


@mcp.tool
def create_todo(
    project_name: str,
    title: str,
    description: str = "",
    priority: str = "medium"
) -> dict:
    """
    Create a new todo item for a project.
    
    Args:
        project_name: Name of the project
        title: Todo title (required)
        description: Optional detailed description
        priority: Priority level - low, medium, or high (default: medium)
    
    Returns:
        The created todo with id, timestamps, and all fields
    """
    if priority not in ["low", "medium", "high"]:
        return {"error": f"Invalid priority '{priority}'. Must be low, medium, or high."}
    
    try:
        todo = storage.create_todo(project_name, title, description, priority)
        return {
            "success": True,
            "todo": todo,
            "message": f"Todo '{title}' created in project '{project_name}'"
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool
def list_todos(
    project_name: str,
    filter_status: Optional[str] = None
) -> dict:
    """
    List todos for a project.
    
    Args:
        project_name: Name of the project
        filter_status: Optional filter - 'open', 'done', or None for all todos
    
    Returns:
        List of todos matching the filter criteria
    """
    try:
        todos = storage.list_todos(project_name, filter_status)
        return {
            "success": True,
            "project": project_name,
            "filter": filter_status or "all",
            "count": len(todos),
            "todos": todos
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool
def complete_todo(project_name: str, todo_id: str) -> dict:
    """
    Mark a todo as complete.
    
    Args:
        project_name: Name of the project
        todo_id: ID of the todo to complete
    
    Returns:
        Success status and message
    """
    try:
        success = storage.complete_todo(project_name, todo_id)
        if success:
            return {
                "success": True,
                "message": f"Todo {todo_id} marked as complete"
            }
        else:
            return {
                "success": False,
                "message": f"Todo {todo_id} not found in project '{project_name}'"
            }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool
def delete_todo(project_name: str, todo_id: str) -> dict:
    """
    Delete a todo permanently.
    
    Args:
        project_name: Name of the project
        todo_id: ID of the todo to delete
    
    Returns:
        Success status and message
    """
    try:
        success = storage.delete_todo(project_name, todo_id)
        if success:
            return {
                "success": True,
                "message": f"Todo {todo_id} deleted from project '{project_name}'"
            }
        else:
            return {
                "success": False,
                "message": f"Todo {todo_id} not found in project '{project_name}'"
            }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool
def append_context_note(
    project_name: str,
    note: str,
    status: Optional[str] = None
) -> dict:
    """
    Append a context note to a project's history.
    
    Args:
        project_name: Name of the project
        note: Context note text (free-form)
        status: Optional new status label for the project
    
    Returns:
        Confirmation with the added note and updated status
    """
    try:
        result = storage.append_context_note(project_name, note, status)
        return {
            "success": True,
            **result,
            "message": f"Context note added to project '{project_name}'"
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool
def get_project_summary(
    project_name: str,
    recent_notes_count: int = 10
) -> dict:
    """
    Get a comprehensive project summary for resuming work.
    Returns current status, recent context notes, and open todos.
    
    Args:
        project_name: Name of the project
        recent_notes_count: Number of recent notes to include (default: 10)
    
    Returns:
        Project status, recent notes, and open todos
    """
    try:
        summary = storage.get_project_summary(project_name, recent_notes_count)
        return {
            "success": True,
            **summary
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool
def list_projects() -> dict:
    """
    List all known projects with their status and open todo counts.
    
    Returns:
        List of all projects with metadata
    """
    try:
        projects = storage.list_projects()
        return {
            "success": True,
            "count": len(projects),
            "projects": projects
        }
    except Exception as e:
        return {"error": str(e)}
