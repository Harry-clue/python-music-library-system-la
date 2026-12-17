# Project Tracker CLI

A Python command-line project tracker with JSON persistence. The application uses classes for users, projects, and tasks, with a one-to-many user/project and project/task relationship model.

## Setup

Python 3.10 or newer is required.

```bash
cd /home/harry/opi_py
python3 -m pip install -r requirements.txt
```

Pipenv is also supported:

```bash
pipenv install
```

If Rich is unavailable, the existing package CLI has a plain-text fallback. The assignment-style entry point uses argparse and is available directly:

```bash
python3 main.py --help
```

## Assignment-style commands

All commands accept `--data PATH` before the command (the default is `data/project_tracker.json`):

```bash
python3 main.py add-user --name "Alex" --email "alex@example.com"
python3 main.py add-project --user "Alex" --title "CLI Tool" --description "Build the CLI" --due-date "2026-12-31"
python3 main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to "Alex"
python3 main.py list-users
python3 main.py list-projects --user "Alex"
python3 main.py list-tasks
python3 main.py complete-task "Implement add-task"
python3 main.py update-project "CLI Tool" --title "CLI Manager" --due-date "2027-01-15"
python3 main.py update-task "Implement add-task" --status completed --assigned-to "Alex"
```

The add-user email is optional; if omitted, one is generated. Projects and tasks are resolved by title/name; IDs are also printed and can be disambiguated when duplicate names exist.

The original package CLI remains available:

```bash
python3 -m project_tracker.main --help
```

## File structure

- `main.py`: assignment-style argparse entry point
- `models/`: compatibility model-package imports
- `project_tracker/models.py`: Person, User, Project, and Task classes
- `project_tracker/storage.py`, `utils/file_io.py`: JSON persistence and file helpers
- `project_tracker/tracker.py`: create/edit/retrieve operations
- `data/`: default JSON storage location
- `tests/`: unit tests

## Persistence and external package

Data is stored as JSON. Missing files create an empty store; malformed JSON and invalid input return CLI errors. Rich is listed in `requirements.txt` and `Pipfile`; the package CLI falls back to plain text if it is not installed.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Known limitations: task/project lookup by name is intentionally ambiguous if duplicate titles are used; IDs should be used when available. The assignment-style CLI currently requires project/task names for updates and completion.
