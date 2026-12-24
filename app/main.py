"""Run one simulated or TCP-based network monitoring cycle."""

import argparse

from app.devices.device_config import devices
from app.database.database import get_alert_events, save_monitoring_cycle
from app.monitoring.availability import is_device_available
from app.monitoring.latency import get_simulated_latency_ms
from app.monitoring.tcp_check import check_tcp_service


def display_devices(mode: str = "simulated", timeout: float = 1.0) -> None:
    """Display and persist one simulated or TCP monitoring cycle."""
    report_kind = "TCP SERVICE" if mode == "tcp" else "SIMULATED"
    print(f"\n{report_kind} NETWORK MONITORING REPORT")
    print("-" * 50)

    results = []
    for device in devices:
        if mode == "tcp":
            available, latency = check_tcp_service(
                device["ip"], device["tcp_port"], timeout_seconds=timeout
            )
            latency_label = "TCP connect latency"
            print(f"TCP service port: {device['tcp_port']}")
        else:
            available = is_device_available(device)
            latency = get_simulated_latency_ms(device)
            latency_label = "Simulated latency"
        status = "Online" if available else "Offline"
        latency_text = f"{latency:.1f} ms" if latency is not None else "N/A"
        results.append(
            {
                "name": device["name"],
                "ip": device["ip"],
                "type": device["type"],
                "available": available,
                "latency_ms": latency,
            }
        )
        print(f"Device: {device['name']}")
        print(f"IP Address: {device['ip']}")
        print(f"Type: {device['type']}")
        print(f"Availability: {status}")
        print(f"{latency_label}: {latency_text}")
        print("-" * 50)

    checked_at = save_monitoring_cycle(results)
    print(f"Saved monitoring cycle: {checked_at} UTC")

    for event in get_alert_events(checked_at):
        if event["opened_at"] == checked_at:
            print(
                f"ALERT: {event['name']} ({event['ip_address']}) went offline. "
                f"Incident started at {checked_at} UTC."
            )
        elif event["resolved_at"] == checked_at:
            print(
                f"RECOVERY: {event['name']} ({event['ip_address']}) is responding "
                f"again. Incident resolved at {checked_at} UTC."
            )


def main() -> None:
    """Parse command-line options and run one monitoring cycle."""
    parser = argparse.ArgumentParser(description="Monitor configured network devices.")
    parser.add_argument(
        "--mode",
        choices=("simulated", "tcp"),
        default="simulated",
        help="simulated uses device configuration; tcp connects to each configured service port",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="TCP connection timeout in seconds (default: 1.0)",
    )
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    display_devices(mode=args.mode, timeout=args.timeout)


if __name__ == "__main__":
    main()
