"""Tests for SQLite device and monitoring history persistence."""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from app.database.database import get_monitoring_history, save_monitoring_cycle


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.database_path = Path(self.temp_dir.name) / "test_monitor.db"

    @staticmethod
    def result(name, ip, device_type, available, latency_ms):
        return {
            "name": name,
            "ip": ip,
            "type": device_type,
            "available": available,
            "latency_ms": latency_ms,
        }

    def test_missing_database_returns_empty_history_without_creating_file(self):
        self.assertEqual(get_monitoring_history(self.database_path), [])
        self.assertFalse(self.database_path.exists())

    def test_saves_device_rows_and_timestamped_monitoring_results(self):
        results = [
            self.result("Router 1", "192.168.1.1", "router", True, 4.2),
            self.result("Server 1", "192.168.1.10", "server", False, None),
        ]

        checked_at = save_monitoring_cycle(results, self.database_path)
        history = get_monitoring_history(self.database_path)

        self.assertEqual(len(history), 2)
        self.assertTrue(checked_at.endswith("+00:00"))
        by_ip = {record["ip_address"]: record for record in history}
        self.assertEqual(by_ip["192.168.1.1"]["is_available"], 1)
        self.assertEqual(by_ip["192.168.1.1"]["latency_ms"], 4.2)
        self.assertEqual(by_ip["192.168.1.10"]["is_available"], 0)
        self.assertIsNone(by_ip["192.168.1.10"]["latency_ms"])
        self.assertTrue(all(record["checked_at"] == checked_at for record in history))

    def test_repeated_cycles_update_device_without_losing_history(self):
        first = self.result("Router", "192.168.1.1", "router", True, 4.2)
        updated = self.result("Core Router", "192.168.1.1", "router", False, None)

        save_monitoring_cycle([first], self.database_path)
        save_monitoring_cycle([updated], self.database_path)
        history = get_monitoring_history(self.database_path)
        filtered_history = get_monitoring_history(
            self.database_path, device_ip="192.168.1.1"
        )

        with closing(sqlite3.connect(self.database_path)) as connection:
            device_count = connection.execute("SELECT COUNT(*) FROM devices").fetchone()[0]

        self.assertEqual(device_count, 1)
        self.assertEqual(len(history), 2)
        self.assertEqual(len(filtered_history), 2)
        self.assertEqual({record["name"] for record in history}, {"Core Router"})
        self.assertEqual({record["is_available"] for record in history}, {0, 1})


if __name__ == "__main__":
    unittest.main()
