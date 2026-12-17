"""Domain objects for the project tracker."""

from datetime import datetime
from typing import Any


def now_iso() -> str:
    """Return the current local time in ISO format."""
    return datetime.now().isoformat(timespec="seconds")


class Person:
    """Base person object providing a shared name property."""

    id_counter = 0

    def __init__(self, name: str, person_id: str | None = None) -> None:
        type(self).id_counter += 1
        self.id = person_id or f"{type(self).__name__.lower()}-{type(self).id_counter}"
        self.name = name

    @property
    def name(self) -> str:
        """The person's display name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("name cannot be empty")
        self._name = value


class User(Person):
    """A project tracker user."""

    id_counter = 0

    def __init__(
        self, id: str, name: str, email: str, project_ids: list[str] | None = None
    ) -> None:
        super().__init__(name, id)
        self.email = email
        self.project_ids = project_ids or []

    @property
    def email(self) -> str:
        """The user's email address."""
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if "@" not in value:
            raise ValueError("invalid email address")
        self._email = value.strip()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "User":
        """Create a user from serialized dictionary data."""
        return cls(
            data["id"], data["name"], data["email"], list(data.get("project_ids", []))
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the user."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
        }

    def __str__(self) -> str:
        return f"{self.name} <{self.email}> ({self.id})"


class Project:
    """A project owned by a user and containing tasks."""

    id_counter = 0

    def __init__(
        self,
        id: str,
        name: str,
        owner_id: str,
        description: str = "",
        contributor_ids: list[str] | None = None,
        task_ids: list[str] | None = None,
        created_at: str | None = None,
        due_date: str = "",
    ) -> None:
        type(self).id_counter += 1
        self.id = id
        self.name = name
        self.owner_id = owner_id
        self.description = description
        self.contributor_ids = contributor_ids or []
        self.task_ids = task_ids or []
        self.created_at = created_at or now_iso()
        self.due_date = due_date

    @property
    def title(self) -> str:
        """The project title (serialized compatibility name)."""
        return self.name

    @title.setter
    def title(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("title cannot be empty")
        self.name = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("project name cannot be empty")
        self._name = value

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Project":
        """Create a project from serialized dictionary data."""
        name = data.get("title", data.get("name", ""))
        return cls(
            data["id"],
            name,
            data["owner_id"],
            data.get("description", ""),
            list(data.get("contributor_ids", [])),
            list(data.get("task_ids", [])),
            data.get("created_at"),
            data.get("due_date", ""),
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the project."""
        return {
            "id": self.id,
            "name": self.name,
            "title": self.name,
            "owner_id": self.owner_id,
            "description": self.description,
            "due_date": self.due_date,
            "contributor_ids": self.contributor_ids,
            "task_ids": self.task_ids,
            "created_at": self.created_at,
        }

    def __str__(self) -> str:
        due = f", due {self.due_date}" if self.due_date else ""
        return f"{self.title} ({self.id}{due})"


class Task:
    """A task belonging to a project."""

    id_counter = 0

    def __init__(
        self,
        id: str,
        title: str,
        description: str = "",
        project_id: str = "",
        contributor_ids: list[str] | None = None,
        completed: bool = False,
        created_at: str | None = None,
        assigned_to: str = "",
    ) -> None:
        type(self).id_counter += 1
        self.id = id
        self.title = title
        self.description = description
        self.project_id = project_id
        self.contributor_ids = contributor_ids or []
        self.completed = completed
        self.created_at = created_at or now_iso()
        self.assigned_to = assigned_to

    @property
    def status(self) -> str:
        """A human-readable task status."""
        return "completed" if self.completed else "pending"

    @status.setter
    def status(self, value: str) -> None:
        if value not in ("pending", "completed"):
            raise ValueError("status must be 'pending' or 'completed'")
        self.completed = value == "completed"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        """Create a task from serialized dictionary data."""
        completed = data.get("completed", data.get("status") == "completed")
        return cls(
            data["id"],
            data["title"],
            data.get("description", ""),
            data.get("project_id", ""),
            list(data.get("contributor_ids", [])),
            bool(completed),
            data.get("created_at"),
            data.get("assigned_to", ""),
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the task."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "project_id": self.project_id,
            "contributor_ids": self.contributor_ids,
            "assigned_to": self.assigned_to,
            "completed": self.completed,
            "status": self.status,
            "created_at": self.created_at,
        }

    def __str__(self) -> str:
        assigned = f", assigned to {self.assigned_to}" if self.assigned_to else ""
        return f"{self.title} [{self.status}{assigned}] ({self.id})"
