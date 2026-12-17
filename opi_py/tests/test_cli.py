import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from project_tracker.cli import run


class CliTests(unittest.TestCase):
    def test_cli_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "tracker.json"
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(run(["--data", str(data), "user", "add", "Ada", "ada@example.com"]), 0)
            # Read the generated ID for a project workflow.
            import json

            saved = json.loads(data.read_text())
            user_id = saved["users"][0]["id"]
            with redirect_stdout(output):
                self.assertEqual(
                    run(
                        [
                            "--data",
                            str(data),
                            "project",
                            "add",
                            "Compiler",
                            "--owner",
                            user_id,
                        ]
                    ),
                    0,
                )
            saved = json.loads(data.read_text())
            project_id = saved["projects"][0]["id"]
            with redirect_stdout(output):
                self.assertEqual(
                    run(
                        [
                            "--data",
                            str(data),
                            "task",
                            "add",
                            project_id,
                            "Parser",
                        ]
                    ),
                    0,
                )

    def test_invalid_user_returns_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "tracker.json"
            errors = StringIO()
            with redirect_stderr(errors):
                code = run(["--data", str(data), "user", "add", "Ada", "not-email"])
            self.assertEqual(code, 1)
            self.assertIn("invalid email", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
