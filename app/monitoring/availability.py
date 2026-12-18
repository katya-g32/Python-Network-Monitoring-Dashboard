"""Simulated device availability checks."""


def is_device_available(device: dict[str, str]) -> bool:
    """Return whether a device is configured as online in the simulation.

    This reads the device's simulated status; it does not contact its IP address.
    """
    return device["status"].lower() == "online"
