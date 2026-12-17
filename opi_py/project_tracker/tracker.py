import re
import uuid
from collections.abc import Iterable

from .models import Project, Task, User
from .storage import Store


class ValidationError(ValueError):
    pass


class Tracker:
    def __init__(self, store: Store) -> None:
        self.store = store
        self.users, self.projects, self.tasks = store.load()

    def save(self) -> None:
        self.store.save(self.users, self.projects, self.tasks)

    @staticmethod
    def _new_id(prefix: str) -> str:
        return f"{prefix}-{uuid.uuid4().hex[:8]}"

    @staticmethod
    def _validate_name(value: str, label: str) -> str:
        value = value.strip()
        if not value:
            raise ValidationError(f"{label} cannot be empty")
        return value

    @staticmethod
    def _validate_email(email: str) -> str:
        email = email.strip()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValidationError("invalid email address")
        return email

    def create_user(self, name: str, email: str) -> User:
        name = self._validate_name(name, "Name")
        email = self._validate_email(email)
        if any(user.email.lower() == email.lower() for user in self.users.values()):
            raise ValidationError("a user with that email already exists")
        user = User(self._new_id("usr"), name, email)
        self.users[user.id] = user
        self.save()
        return user

    def _require_user(self, user_id: str) -> User:
        try:
            return self.users[user_id]
        except KeyError as error:
            raise ValidationError(f"user '{user_id}' was not found") from error

    def _require_project(self, project_id: str) -> Project:
        try:
            return self.projects[project_id]
        except KeyError as error:
            raise ValidationError(f"project '{project_id}' was not found") from error

    def _require_task(self, task_id: str) -> Task:
        try:
            return self.tasks[task_id]
        except KeyError as error:
            raise ValidationError(f"task '{task_id}' was not found") from error

    def create_project(
        self,
        name: str,
        owner_id: str,
        description: str = "",
        contributor_ids: Iterable[str] = (),
    ) -> Project:
        name = self._validate_name(name, "Project name")
        self._require_user(owner_id)
        contributors = list(dict.fromkeys(contributor_ids))
        for user_id in contributors:
            self._require_user(user_id)
        project = Project(
            self._new_id("prj"),
            name,
            owner_id,
            description.strip(),
            contributors,
        )
        self.projects[project.id] = project
        if project.id not in self.users[owner_id].project_ids:
            self.users[owner_id].project_ids.append(project.id)
        self.save()
        return project

    def edit_project(
        self,
        project_id: str,
        name: str | None = None,
        description: str | None = None,
        owner_id: str | None = None,
        contributor_ids: Iterable[str] | None = None,
    ) -> Project:
        project = self._require_project(project_id)
        if name is not None:
            project.name = self._validate_name(name, "Project name")
        if description is not None:
            project.description = description.strip()
        if owner_id is not None:
            self._require_user(owner_id)
            if owner_id != project.owner_id:
                old_owner = self.users[project.owner_id]
                if project_id in old_owner.project_ids:
                    old_owner.project_ids.remove(project_id)
                project.owner_id = owner_id
                if project_id not in self.users[owner_id].project_ids:
                    self.users[owner_id].project_ids.append(project_id)
        if contributor_ids is not None:
            contributors = list(dict.fromkeys(contributor_ids))
            for user_id in contributors:
                self._require_user(user_id)
            project.contributor_ids = contributors
        self.save()
        return project

    def create_task(
        self,
        project_id: str,
        title: str,
        description: str = "",
        contributor_ids: Iterable[str] = (),
    ) -> Task:
        title = self._validate_name(title, "Task title")
        project = self._require_project(project_id)
        contributors = list(dict.fromkeys(contributor_ids))
        for user_id in contributors:
            self._require_user(user_id)
        task = Task(
            self._new_id("tsk"),
            title,
            description.strip(),
            project_id,
            contributors,
        )
        self.tasks[task.id] = task
        project.task_ids.append(task.id)
        self.save()
        return task

    def edit_task(
        self,
        task_id: str,
        title: str | None = None,
        description: str | None = None,
        contributor_ids: Iterable[str] | None = None,
    ) -> Task:
        task = self._require_task(task_id)
        if title is not None:
            task.title = self._validate_name(title, "Task title")
        if description is not None:
            task.description = description.strip()
        if contributor_ids is not None:
            contributors = list(dict.fromkeys(contributor_ids))
            for user_id in contributors:
                self._require_user(user_id)
            task.contributor_ids = contributors
        self.save()
        return task

    def complete_task(self, task_id: str) -> Task:
        task = self._require_task(task_id)
        task.completed = True
        self.save()
        return task

    def projects_for_user(self, user_id: str) -> list[Project]:
        self._require_user(user_id)
        return [
            project
            for project in self.projects.values()
            if project.owner_id == user_id or user_id in project.contributor_ids
        ]
