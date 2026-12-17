import argparse
import sys

try:
    from rich.console import Console
    from rich.table import Table

    RICH = True
except ImportError:
    RICH = False

from .storage import Store
from .tracker import Tracker, ValidationError


def csv_ids(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def display_table(headers: list[str], rows: list[list[str]]) -> None:
    if RICH:
        console = Console()
        table = Table(*headers)
        for row in rows:
            table.add_row(*row)
        console.print(table)
    else:
        widths = [max(len(headers[i]), *(len(row[i]) for row in rows)) if rows else len(headers[i]) for i in range(len(headers))]
        print("  ".join(headers[i].ljust(widths[i]) for i in range(len(headers))))
        print("  ".join("-" * widths[i] for i in range(len(headers))))
        for row in rows:
            print("  ".join(row[i].ljust(widths[i]) for i in range(len(headers))))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage users, projects, and tasks."
    )
    parser.add_argument(
        "--data",
        default="data/project_tracker.json",
        help="JSON data file (default: data/project_tracker.json)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    user = subparsers.add_parser("user", help="Manage users")
    user_sub = user.add_subparsers(dest="user_command", required=True)
    user_add = user_sub.add_parser("add")
    user_add.add_argument("name")
    user_add.add_argument("email")
    user_sub.add_parser("list")

    project = subparsers.add_parser("project", help="Manage projects")
    project_sub = project.add_subparsers(dest="project_command", required=True)
    project_add = project_sub.add_parser("add")
    project_add.add_argument("name")
    project_add.add_argument("--owner", required=True)
    project_add.add_argument("--description", default="")
    project_add.add_argument("--contributors", default="")
    project_edit = project_sub.add_parser("edit")
    project_edit.add_argument("project_id")
    project_edit.add_argument("--name")
    project_edit.add_argument("--description")
    project_edit.add_argument("--owner")
    project_edit.add_argument("--contributors")
    project_list = project_sub.add_parser("list")
    project_list.add_argument("--owner")
    project_list.add_argument("--search")

    task = subparsers.add_parser("task", help="Manage tasks")
    task_sub = task.add_subparsers(dest="task_command", required=True)
    task_add = task_sub.add_parser("add")
    task_add.add_argument("project_id")
    task_add.add_argument("title")
    task_add.add_argument("--description", default="")
    task_add.add_argument("--contributors", default="")
    task_edit = task_sub.add_parser("edit")
    task_edit.add_argument("task_id")
    task_edit.add_argument("--title")
    task_edit.add_argument("--description")
    task_edit.add_argument("--contributors")
    task_complete = task_sub.add_parser("complete")
    task_complete.add_argument("task_id")
    task_list = task_sub.add_parser("list")
    task_list.add_argument("--project")

    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    tracker = Tracker(Store(args.data))
    try:
        if args.command == "user":
            if args.user_command == "add":
                user = tracker.create_user(args.name, args.email)
                print(f"Created user {user.id}: {user.name}")
            else:
                display_table(
                    ["ID", "Name", "Email"],
                    [[u.id, u.name, u.email] for u in tracker.users.values()],
                )

        elif args.command == "project":
            if args.project_command == "add":
                project = tracker.create_project(
                    args.name,
                    args.owner,
                    args.description,
                    csv_ids(args.contributors),
                )
                print(f"Created project {project.id}: {project.name}")
            elif args.project_command == "edit":
                contributors = csv_ids(args.contributors) if args.contributors is not None else None
                project = tracker.edit_project(
                    args.project_id,
                    args.name,
                    args.description,
                    args.owner,
                    contributors,
                )
                print(f"Updated project {project.id}")
            else:
                projects = list(tracker.projects.values())
                if args.owner:
                    projects = tracker.projects_for_user(args.owner)
                if args.search:
                    needle = args.search.lower()
                    projects = [
                        project
                        for project in projects
                        if needle in project.name.lower()
                        or needle in project.description.lower()
                    ]
                display_table(
                    ["ID", "Name", "Owner", "Description"],
                    [
                        [p.id, p.name, p.owner_id, p.description]
                        for p in projects
                    ],
                )

        elif args.command == "task":
            if args.task_command == "add":
                task = tracker.create_task(
                    args.project_id,
                    args.title,
                    args.description,
                    csv_ids(args.contributors),
                )
                print(f"Created task {task.id}: {task.title}")
            elif args.task_command == "edit":
                contributors = csv_ids(args.contributors) if args.contributors is not None else None
                task = tracker.edit_task(
                    args.task_id, args.title, args.description, contributors
                )
                print(f"Updated task {task.id}")
            elif args.task_command == "complete":
                task = tracker.complete_task(args.task_id)
                print(f"Completed task {task.id}: {task.title}")
            else:
                tasks = list(tracker.tasks.values())
                if args.project:
                    tasks = [task for task in tasks if task.project_id == args.project]
                display_table(
                    ["ID", "Title", "Project", "Complete", "Contributors"],
                    [
                        [
                            t.id,
                            t.title,
                            t.project_id,
                            "yes" if t.completed else "no",
                            ",".join(t.contributor_ids),
                        ]
                        for t in tasks
                    ],
                )
    except ValidationError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0
