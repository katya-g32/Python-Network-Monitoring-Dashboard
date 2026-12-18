"""Unit tests for simulated device availability and latency."""

import unittest

from app.monitoring.availability import is_device_available
from app.monitoring.latency import get_simulated_latency_ms


class AvailabilityTests(unittest.TestCase):
    def test_online_device_is_available(self):
        device = {"status": "online"}

        self.assertTrue(is_device_available(device))

    def test_offline_device_is_unavailable(self):
        device = {"status": "offline"}

        self.assertFalse(is_device_available(device))

    def test_status_check_ignores_letter_case(self):
        device = {"status": "ONLINE"}

        self.assertTrue(is_device_available(device))


class SimulatedLatencyTests(unittest.TestCase):
    def test_online_device_returns_configured_latency(self):
        device = {"status": "online", "latency_ms": 7.8}

        self.assertEqual(get_simulated_latency_ms(device), 7.8)

    def test_offline_device_has_no_latency(self):
        device = {"status": "offline", "latency_ms": 7.8}

        self.assertIsNone(get_simulated_latency_ms(device))


if __name__ == "__main__":
    unittest.main()
