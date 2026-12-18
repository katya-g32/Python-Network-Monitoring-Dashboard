"""Print the configured simulated network device inventory and availability."""

from app.devices.device_config import devices
from app.monitoring.availability import is_device_available
from app.monitoring.latency import get_simulated_latency_ms


def display_devices() -> None:
    """Display each device and the result of its simulated availability check."""
    print("\nSIMULATED NETWORK MONITORING REPORT")
    print("-" * 50)

    for device in devices:
        available = is_device_available(device)
        status = "Online" if available else "Offline"
        latency = get_simulated_latency_ms(device)
        latency_text = f"{latency:.1f} ms" if latency is not None else "N/A"
        print(f"Device: {device['name']}")
        print(f"IP Address: {device['ip']}")
        print(f"Type: {device['type']}")
        print(f"Availability: {status}")
        print(f"Simulated latency: {latency_text}")
        print("-" * 50)


if __name__ == "__main__":
    display_devices()
