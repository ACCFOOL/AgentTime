"""Offline boundary checks; temporary minimal inputs are not benchmark tasks."""
import json
import tempfile
import unittest
from pathlib import Path
from agenttime.cli import main, prepare


class EntryPointTests(unittest.TestCase):
    def test_preparation_does_not_create_execution_directory(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            task = base / "task"
            task.mkdir()
            (task / "instruction.md").write_text("")
            (task / "task.toml").write_text("")
            out = base / "job.json"
            args = ["prepare", "--task", str(task), "--budget", "600", "--model", "test-only",
                    "--jobs-dir", str(base / "runs"), "--name", "dry", "--output", str(out)]
            self.assertEqual(main(args), 0)
            self.assertFalse((base / "runs").exists())
            self.assertEqual(main(["validate", "--config", str(out)]), 0)
            self.assertEqual(main(args), 2)  # no silent config overwrite
            cfg = json.loads(out.read_text())
            self.assertTrue(cfg["agents"][0]["time_budget_aware"])
            self.assertEqual(cfg["agents"][0]["override_timeout_sec"], 600)

    def test_decrease_cannot_be_misrepresented_as_fixed_45min(self):
        with self.assertRaises(ValueError):
            prepare(".", 2700, "test-only", ".", "dry")

    def test_missing_task_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                prepare(td, 600, "test-only", td, "dry")


if __name__ == "__main__":
    unittest.main()
