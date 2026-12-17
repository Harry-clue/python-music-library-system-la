import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import main


class AssignmentCliTests(unittest.TestCase):
    def test_assignment_command_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "tracker.json"
            for argv in (
                ["--data", str(data), "add-user", "--name", "Alex"],
                [
                    "--data",
                    str(data),
                    "add-project",
                    "--user",
                    "Alex",
                    "--title",
                    "CLI Tool",
                ],
                [
                    "--data",
                    str(data),
                    "add-task",
                    "--project",
                    "CLI Tool",
                    "--title",
                    "Implement add-task",
                ],
            ):
                with redirect_stdout(StringIO()):
                    self.assertEqual(main.run(argv), 0)

            saved = json.loads(data.read_text())
            self.assertEqual(saved["users"][0]["name"], "Alex")
            self.assertEqual(saved["projects"][0]["title"], "CLI Tool")
            self.assertEqual(saved["tasks"][0]["title"], "Implement add-task")

            with redirect_stdout(StringIO()):
                self.assertEqual(
                    main.run(["--data", str(data), "complete-task", "Implement add-task"]),
                    0,
                )
            saved = json.loads(data.read_text())
            self.assertTrue(saved["tasks"][0]["completed"])


if __name__ == "__main__":
    unittest.main()
