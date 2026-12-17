"""Command-line entry point for the project tracker."""

import argparse
import sys
from pathlib import Path

from project_tracker.storage import Store
from project_tracker.tracker import Tracker, ValidationError


def find_by_name(items, name: str):
    """Find an object by name/title, or raise a validation error."""
    matches = [item for item in items if getattr(item, "name", getattr(item, "title", "")) == name]
    if not matches:
        raise ValidationError(f"object '{name}' was not found")
    if len(matches) > 1:
        raise ValidationError(f"multiple objects named '{name}' were found; use an ID")
    return matches[0]


def build_parser() -> argparse.ArgumentParser:
    """Build the assignment-style argparse command tree."""
    parser = argparse.ArgumentParser(description="Manage users, projects, and tasks.")
    parser.add_argument("--data", default="data/project_tracker.json")
    commands = parser.add_subparsers(dest="command", required=True)

    add_user = commands.add_parser("add-user")
    add_user.add_argument("--name", required=True)
    add_user.add_argument("--email", default="")

    add_project = commands.add_parser("add-project")
    add_project.add_argument("--user", required=True)
    add_project.add_argument("--title", required=True)
    add_project.add_argument("--description", default="")
    add_project.add_argument("--due-date", default="")

    add_task = commands.add_parser("add-task")
    add_task.add_argument("--project", required=True)
    add_task.add_argument("--title", required=True)
    add_task.add_argument("--description", default="")
    add_task.add_argument("--assigned-to", default="")

    list_projects = commands.add_parser("list-projects")
    list_projects.add_argument("--user")

    commands.add_parser("list-users")
    commands.add_parser("list-tasks")

    complete_task = commands.add_parser("complete-task")
    complete_task.add_argument("task")

    update_project = commands.add_parser("update-project")
    update_project.add_argument("project")
    update_project.add_argument("--title")
    update_project.add_argument("--description")
    update_project.add_argument("--due-date")

    update_task = commands.add_parser("update-task")
    update_task.add_argument("task")
    update_task.add_argument("--title")
    update_task.add_argument("--description")
    update_task.add_argument("--status")
    update_task.add_argument("--assigned-to")
    return parser


def run(argv: list[str] | None = None) -> int:
    """Run one CLI invocation and return a process exit code."""
    args = build_parser().parse_args(argv)
    tracker = Tracker(Store(args.data))
    try:
        if args.command == "add-user":
            email = args.email or f"{args.name.lower().replace(' ', '.')}@example.com"
            user = tracker.create_user(args.name, email)
            print(f"Created user: {user}")
        elif args.command == "add-project":
            user = find_by_name(tracker.users.values(), args.user)
            project = tracker.create_project(args.title, user.id, args.description)
            project.due_date = args.due_date
            tracker.save()
            print(f"Created project: {project}")
        elif args.command == "add-task":
            project = find_by_name(tracker.projects.values(), args.project)
            task = tracker.create_task(project.id, args.title, args.description)
            task.assigned_to = args.assigned_to
            tracker.save()
            print(f"Created task: {task}")
        elif args.command == "list-users":
            for user in tracker.users.values():
                print(user)
        elif args.command == "list-projects":
            projects = list(tracker.projects.values())
            if args.user:
                user = find_by_name(tracker.users.values(), args.user)
                projects = tracker.projects_for_user(user.id)
            for project in projects:
                print(project)
        elif args.command == "list-tasks":
            for task in tracker.tasks.values():
                print(task)
        elif args.command == "complete-task":
            task = find_by_name(tracker.tasks.values(), args.task)
            tracker.complete_task(task.id)
            print(f"Completed task: {task}")
        elif args.command == "update-project":
            project = find_by_name(tracker.projects.values(), args.project)
            tracker.edit_project(
                project.id,
                name=args.title,
                description=args.description,
            )
            if args.due_date is not None:
                project.due_date = args.due_date
                tracker.save()
            print(f"Updated project: {project}")
        elif args.command == "update-task":
            task = find_by_name(tracker.tasks.values(), args.task)
            tracker.edit_task(task.id, args.title, args.description)
            if args.status:
                task.status = args.status
            if args.assigned_to is not None:
                task.assigned_to = args.assigned_to
            tracker.save()
            print(f"Updated task: {task}")
    except (ValidationError, ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
