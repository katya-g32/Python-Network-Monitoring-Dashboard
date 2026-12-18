"""Read simulated latency values for configured devices."""

from typing import Optional

from app.monitoring.availability import is_device_available


def get_simulated_latency_ms(device: dict) -> Optional[float]:
    """Return configured latency in milliseconds, or None if offline.

    This returns illustrative configuration data; it does not time a network
    request. Offline devices have no response latency in this simulation.
    """
    if not is_device_available(device):
        return None

    return device["latency_ms"]
