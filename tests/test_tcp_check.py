"""Unit tests for TCP service checks without making network connections."""

import unittest
from unittest.mock import MagicMock, patch

from app.monitoring.tcp_check import check_tcp_service


class TcpCheckTests(unittest.TestCase):
    @patch("app.monitoring.tcp_check.perf_counter", side_effect=[10.0, 10.01234])
    @patch("app.monitoring.tcp_check.socket.create_connection")
    def test_success_returns_measured_latency_and_closes_socket(
        self, create_connection, _perf_counter
    ):
        connection = MagicMock()
        create_connection.return_value = connection

        available, latency_ms = check_tcp_service(
            "192.0.2.10", 443, timeout_seconds=2.5
        )

        self.assertTrue(available)
        self.assertEqual(latency_ms, 12.34)
        create_connection.assert_called_once_with(
            ("192.0.2.10", 443), timeout=2.5
        )
        connection.__exit__.assert_called_once_with(None, None, None)

    @patch("app.monitoring.tcp_check.socket.create_connection")
    def test_connection_failure_returns_unavailable_without_latency(
        self, create_connection
    ):
        create_connection.side_effect = TimeoutError("connection timed out")

        available, latency_ms = check_tcp_service("192.0.2.10", 443)

        self.assertFalse(available)
        self.assertIsNone(latency_ms)
        create_connection.assert_called_once_with(
            ("192.0.2.10", 443), timeout=1.0
        )


if __name__ == "__main__":
    unittest.main()
