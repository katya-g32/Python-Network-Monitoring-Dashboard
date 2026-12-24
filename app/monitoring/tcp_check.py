"""Measure availability and connection latency for a configured TCP service."""

import socket
from time import perf_counter
from typing import Optional, Tuple


def check_tcp_service(
    ip_address: str,
    port: int,
    timeout_seconds: float = 1.0,
) -> Tuple[bool, Optional[float]]:
    """Return connection success and elapsed milliseconds for a TCP service.

    A failed connection, including a timeout, is reported as unavailable with
    no latency. The socket is closed immediately after a successful connect.
    This checks the service at the given port, not whether the entire device is
    powered on.
    """
    started_at = perf_counter()
    try:
        with socket.create_connection(
            (ip_address, port), timeout=timeout_seconds
        ):
            elapsed_ms = (perf_counter() - started_at) * 1000
            return True, round(elapsed_ms, 2)
    except OSError:
        return False, None
