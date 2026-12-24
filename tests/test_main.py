"""Tests for one-shot and interval-based monitoring runner behavior."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import call, patch

from app import main as monitoring_main


class MonitoringRunnerTests(unittest.TestCase):
    @patch.object(monitoring_main, "display_devices")
    def test_without_interval_runs_one_simulated_cycle(self, display_devices):
        with patch.object(sys, "argv", ["app.main"]):
            monitoring_main.main()

        display_devices.assert_called_once_with(mode="simulated", timeout=1.0)

    @patch.object(
        monitoring_main.time,
        "sleep",
        side_effect=[None, KeyboardInterrupt],
    )
    @patch.object(monitoring_main, "display_devices")
    def test_interval_repeats_and_ctrl_c_stops_cleanly(
        self, display_devices, sleep
    ):
        output = io.StringIO()
        with (
            patch.object(sys, "argv", ["app.main", "--interval", "5"]),
            redirect_stdout(output),
        ):
            monitoring_main.main()

        self.assertEqual(display_devices.call_count, 2)
        display_devices.assert_called_with(mode="simulated", timeout=1.0)
        self.assertEqual(sleep.call_args_list, [call(5.0), call(5.0)])
        self.assertIn("Monitoring stopped.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
