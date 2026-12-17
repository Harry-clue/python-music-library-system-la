import tempfile
import unittest
from pathlib import Path

from project_tracker.storage import Store
from project_tracker.tracker import Tracker, ValidationError


class TrackerTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = Store(Path(directory.name) / "data.json")
        self.tracker = Tracker(self.store)

    def test_create_user_project_task_and_complete(self) -> None:
        owner = self.tracker.create_user("Ada", "ada@example.com")
        contributor = self.tracker.create_user("Grace", "grace@example.com")
        project = self.tracker.create_project(
            "Compiler", owner.id, "Build a compiler", [contributor.id]
        )
        task = self.tracker.create_task(
            project.id, "Parser", "Write parser", [contributor.id]
        )

        self.assertEqual(project.owner_id, owner.id)
        self.assertIn(project.id, owner.project_ids)
        self.assertIn(task.id, project.task_ids)
        self.assertIn(contributor.id, task.contributor_ids)

        completed = self.tracker.complete_task(task.id)
        self.assertTrue(completed.completed)

        reloaded = Tracker(self.store)
        self.assertTrue(reloaded.tasks[task.id].completed)

    def test_projects_for_user_includes_contributions(self) -> None:
        owner = self.tracker.create_user("Owner", "owner@example.com")
        member = self.tracker.create_user("Member", "member@example.com")
        project = self.tracker.create_project(
            "Shared", owner.id, contributor_ids=[member.id]
        )

        self.assertIn(project.id, [item.id for item in self.tracker.projects_for_user(member.id)])

    def test_duplicate_email_is_rejected(self) -> None:
        self.tracker.create_user("Ada", "ada@example.com")
        with self.assertRaises(ValidationError):
            self.tracker.create_user("Another Ada", "ADA@example.com")


if __name__ == "__main__":
    unittest.main()
