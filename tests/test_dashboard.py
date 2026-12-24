"""Headless Streamlit tests using isolated temporary SQLite databases."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app.database.database import save_monitoring_cycle


DASHBOARD_PATH = Path(__file__).resolve().parents[1] / "dashboard" / "dashboard.py"


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.database_path = Path(self.temp_dir.name) / "dashboard_test.db"

    def run_dashboard(self):
        with patch.dict(os.environ, {"NETWORK_MONITOR_DB": str(self.database_path)}):
            return AppTest.from_file(str(DASHBOARD_PATH)).run(timeout=10)

    def test_empty_database_shows_instructions_without_error(self):
        app = self.run_dashboard()

        self.assertFalse(app.exception)
        self.assertEqual(len(app.info), 1)
        self.assertIn("No monitoring history yet", app.info[0].value)

    def test_unavailable_database_path_shows_recovery_guidance(self):
        # An existing directory cannot be opened by SQLite as a database file.
        self.database_path = Path(self.temp_dir.name)

        app = self.run_dashboard()

        self.assertFalse(app.exception)
        self.assertEqual(len(app.error), 1)
        self.assertIn("could not read its SQLite database", app.error[0].value)
        self.assertTrue(any("Details:" in item.value for item in app.caption))

    def test_corrupt_database_shows_recovery_guidance(self):
        self.database_path.write_text("not a SQLite database", encoding="utf-8")

        app = self.run_dashboard()

        self.assertFalse(app.exception)
        self.assertEqual(len(app.error), 1)
        self.assertIn("restore it from a backup", app.error[0].value)
        self.assertTrue(any("Details:" in item.value for item in app.caption))

    def test_dashboard_renders_latest_summary_and_offline_device(self):
        save_monitoring_cycle(
            [
                {
                    "name": "Router 1",
                    "ip": "192.168.1.1",
                    "type": "router",
                    "available": True,
                    "latency_ms": 4.2,
                },
                {
                    "name": "Server 1",
                    "ip": "192.168.1.10",
                    "type": "server",
                    "available": False,
                    "latency_ms": None,
                },
            ],
            self.database_path,
        )

        app = self.run_dashboard()

        self.assertFalse(app.exception)
        self.assertEqual(
            [metric.value for metric in app.metric],
            ["2", "1", "1", "4.2 ms", "1"],
        )
        rows = app.dataframe[0].value.to_dict("records")
        server = next(row for row in rows if row["Device"] == "Server 1")
        self.assertEqual(server["Status"], "Offline")
        self.assertEqual(server["Simulated latency"], "N/A")


if __name__ == "__main__":
    unittest.main()
