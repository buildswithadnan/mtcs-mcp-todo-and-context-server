"""
Storage layer for MCP Todo & Context Server.
Handles all persistence operations with JSON file backend.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from pathlib import Path
from enum import Enum


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Storage:
    """Manages persistent storage of projects, todos, and context notes."""
    
    def __init__(self, data_file: str = "data/data.json"):
        self.data_file = Path(data_file)
        self._ensure_data_file()
    
    def _ensure_data_file(self):
        """Create data file and directory if they don't exist."""
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.data_file.exists():
            self._write_data({"projects": {}})
    
    def _read_data(self) -> Dict[str, Any]:
        """Read and parse the data file."""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _write_data(self, data: Dict[str, Any]):
        """Write data to the file."""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _get_project(self, data: Dict, project_name: str) -> Dict:
        """Get or create a project."""
        if project_name not in data["projects"]:
            data["projects"][project_name] = {
                "name": project_name,
                "status": "active",
                "context_log": [],
                "todos": []
            }
        return data["projects"][project_name]
    
    def _generate_id(self) -> str:
        """Generate a unique ID for todos."""
        return datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    
    # Todo operations
    
    def create_todo(
        self,
        project_name: str,
        title: str,
        description: str = "",
        priority: str = "medium"
    ) -> Dict[str, Any]:
        """Create a new todo item."""
        data = self._read_data()
        project = self._get_project(data, project_name)
        
        todo = {
            "id": self._generate_id(),
            "title": title,
            "description": description,
            "priority": priority,
            "done": False,
            "created": datetime.utcnow().isoformat(),
            "completed": None
        }
        
        project["todos"].append(todo)
        self._write_data(data)
        return todo
    
    def list_todos(
        self,
        project_name: str,
        filter_status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List todos for a project, optionally filtered by status."""
        data = self._read_data()
        if project_name not in data["projects"]:
            return []
        
        todos = data["projects"][project_name]["todos"]
        
        if filter_status == "open":
            return [t for t in todos if not t["done"]]
        elif filter_status == "done":
            return [t for t in todos if t["done"]]
        else:
            return todos
    
    def complete_todo(self, project_name: str, todo_id: str) -> bool:
        """Mark a todo as complete."""
        data = self._read_data()
        if project_name not in data["projects"]:
            return False
        
        project = data["projects"][project_name]
        for todo in project["todos"]:
            if todo["id"] == todo_id:
                todo["done"] = True
                todo["completed"] = datetime.utcnow().isoformat()
                self._write_data(data)
                return True
        
        return False
    
    def delete_todo(self, project_name: str, todo_id: str) -> bool:
        """Delete a todo by ID."""
        data = self._read_data()
        if project_name not in data["projects"]:
            return False
        
        project = data["projects"][project_name]
        original_length = len(project["todos"])
        project["todos"] = [t for t in project["todos"] if t["id"] != todo_id]
        
        if len(project["todos"]) < original_length:
            self._write_data(data)
            return True
        
        return False
    
    # Context operations
    
    def append_context_note(
        self,
        project_name: str,
        note: str,
        status: Optional[str] = None
    ) -> Dict[str, Any]:
        """Append a context note to a project's history."""
        data = self._read_data()
        project = self._get_project(data, project_name)
        
        if status:
            project["status"] = status
        
        context_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "note": note
        }
        
        project["context_log"].append(context_entry)
        self._write_data(data)
        
        return {
            "project": project_name,
            "status": project["status"],
            "note_added": context_entry
        }
    
    def get_project_summary(
        self,
        project_name: str,
        recent_notes_count: int = 10
    ) -> Dict[str, Any]:
        """Get a project's current status, recent notes, and open todos."""
        data = self._read_data()
        if project_name not in data["projects"]:
            return {
                "project": project_name,
                "exists": False,
                "status": None,
                "recent_notes": [],
                "open_todos": []
            }
        
        project = data["projects"][project_name]
        recent_notes = project["context_log"][-recent_notes_count:] if project["context_log"] else []
        open_todos = [t for t in project["todos"] if not t["done"]]
        
        return {
            "project": project_name,
            "exists": True,
            "status": project["status"],
            "recent_notes": recent_notes,
            "open_todos": open_todos,
            "open_todo_count": len(open_todos),
            "total_notes": len(project["context_log"])
        }
    
    # Project directory operations
    
    def list_projects(self) -> List[Dict[str, Any]]:
        """List all known projects with their status and open todo count."""
        data = self._read_data()
        projects = []
        
        for project_name, project_data in data["projects"].items():
            open_todo_count = sum(1 for t in project_data["todos"] if not t["done"])
            projects.append({
                "name": project_name,
                "status": project_data["status"],
                "open_todo_count": open_todo_count,
                "total_todos": len(project_data["todos"]),
                "total_notes": len(project_data["context_log"])
            })
        
        return projects


# Global storage instance
storage = Storage()
