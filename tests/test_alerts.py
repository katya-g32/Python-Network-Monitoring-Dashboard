"""Tests for offline alert creation, duplicate suppression, and recovery."""

import tempfile
import unittest
from pathlib import Path

from app.database.database import get_alerts, save_monitoring_cycle


class AlertLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.database_path = Path(self.temp_dir.name) / "alerts_test.db"

    @staticmethod
    def result(available):
        return {
            "name": "Server 1",
            "ip": "192.168.1.10",
            "type": "server",
            "available": available,
            "latency_ms": 7.8 if available else None,
        }

    def test_first_offline_check_opens_one_active_alert(self):
        checked_at = save_monitoring_cycle(
            [self.result(False)], self.database_path
        )

        alerts = get_alerts(self.database_path)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["name"], "Server 1")
        self.assertEqual(alerts[0]["opened_at"], checked_at)
        self.assertIsNone(alerts[0]["resolved_at"])
        self.assertEqual(get_alerts(self.database_path, active_only=True), alerts)

    def test_repeated_offline_check_does_not_duplicate_active_alert(self):
        save_monitoring_cycle([self.result(False)], self.database_path)
        save_monitoring_cycle([self.result(False)], self.database_path)

        self.assertEqual(len(get_alerts(self.database_path)), 1)
        self.assertEqual(len(get_alerts(self.database_path, active_only=True)), 1)

    def test_online_check_resolves_outage_and_records_recovery_time(self):
        save_monitoring_cycle([self.result(False)], self.database_path)
        recovery_at = save_monitoring_cycle(
            [self.result(True)], self.database_path
        )

        alerts = get_alerts(self.database_path)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["resolved_at"], recovery_at)
        self.assertEqual(get_alerts(self.database_path, active_only=True), [])


if __name__ == "__main__":
    unittest.main()
