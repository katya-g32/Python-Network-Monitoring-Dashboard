"""Run one simulated or TCP-based network monitoring cycle."""

import argparse
import time

from app.devices.device_config import devices
from app.database.database import get_alert_events, save_monitoring_cycle
from app.monitoring.availability import is_device_available
from app.monitoring.latency import get_simulated_latency_ms
from app.monitoring.tcp_check import check_tcp_service
from app.notifications.webhook import send_webhook_notification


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
            message = (
                f"ALERT: {event['name']} ({event['ip_address']}) went offline. "
                f"Incident started at {checked_at} UTC."
            )
        elif event["resolved_at"] == checked_at:
            message = (
                f"RECOVERY: {event['name']} ({event['ip_address']}) is responding "
                f"again. Incident resolved at {checked_at} UTC."
            )
        else:
            continue

        print(message)
        delivery = send_webhook_notification(message)
        if delivery is True:
            print("Notification delivered to the configured webhook.")
        elif delivery is False:
            print(
                "Webhook notification failed; the monitoring cycle and alert "
                "remain saved."
            )


def main() -> None:
    """Parse command-line options and run one or repeated monitoring cycles."""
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
    parser.add_argument(
        "--interval",
        type=float,
        help=(
            "repeat monitoring and wait this many seconds after each completed "
            "cycle; omit to run once"
        ),
    )
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    if args.interval is not None and args.interval <= 0:
        parser.error("--interval must be greater than zero")

    if args.interval is None:
        display_devices(mode=args.mode, timeout=args.timeout)
        return

    try:
        while True:
            display_devices(mode=args.mode, timeout=args.timeout)
            print(
                f"Next monitoring cycle in {args.interval:g} seconds. "
                "Press Ctrl+C to stop."
            )
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")


if __name__ == "__main__":
    main()
