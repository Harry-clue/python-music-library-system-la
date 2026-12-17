import json
from pathlib import Path
from typing import Any

from .models import Project, Task, User


class Store:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> tuple[dict[str, User], dict[str, Project], dict[str, Task]]:
        if not self.path.exists():
            return {}, {}, {}
        with self.path.open("r", encoding="utf-8") as file:
            data: dict[str, Any] = json.load(file)
        users = {item["id"]: User.from_dict(item) for item in data.get("users", [])}
        projects = {
            item["id"]: Project.from_dict(item) for item in data.get("projects", [])
        }
        tasks = {item["id"]: Task.from_dict(item) for item in data.get("tasks", [])}
        return users, projects, tasks

    def save(
        self,
        users: dict[str, User],
        projects: dict[str, Project],
        tasks: dict[str, Task],
    ) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "users": [user.to_dict() for user in users.values()],
            "projects": [project.to_dict() for project in projects.values()],
            "tasks": [task.to_dict() for task in tasks.values()],
        }
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        with temporary.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
        temporary.replace(self.path)
