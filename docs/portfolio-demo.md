# Portfolio Demo: Python Network Monitoring Dashboard

## Project summary

This project is a Python application for monitoring a small network. It supports a simulated mode for repeatable demos and tests, plus an opt-in TCP mode that measures connections to configured service ports. It records observations in SQLite, detects unavailable and recovery transitions, and presents current status and historical latency in a Streamlit dashboard.

The project demonstrates Python modules, SQLite persistence, stateful alert handling, automated tests, and a small data dashboard. Simulation mode never contacts the configured IP addresses. TCP mode does make connection attempts and should only be used after configuring intended targets and ports.

## What it does

- Tracks five illustrative devices with configured online/offline status and latency in simulation mode.
- Optionally attempts TCP connections to each configured service port and measures connect latency.
- Writes timestamped observations to SQLite.
- Opens one alert when a device first goes offline and suppresses repeats during that outage.
- Resolves the alert when the device returns online.
- Optionally sends outage and recovery messages to a Slack-compatible incoming webhook.
- Shows current device status, active alerts, recent recoveries, and latency history in Streamlit.
- Handles inaccessible and corrupt database files with dashboard guidance.
- Tests monitoring, persistence, alert lifecycle, and dashboard behavior using temporary databases.

## Run the demo

From the project root, activate the virtual environment if it is not already active:

```powershell
.venv\Scripts\Activate.ps1
```

Record the initial simulated cycle:

```powershell
python -m app.main
```

Simulation remains the default. To opt into TCP service checks after configuring the addresses and ports in `app/devices/device_config.py`, run:

```powershell
python -m app.main --mode tcp --timeout 1.5
```

TCP availability describes whether the configured service port accepts a connection, not whether the complete device is powered on. Failed or timed-out connections have no latency value.

To keep checking every 30 seconds, add `--interval 30` to either command. Each check completes before the timer starts, so cycles do not overlap. Press Ctrl+C to stop; without `--interval`, the command runs one cycle and exits.

Start the dashboard in a second terminal:

```powershell
python -m streamlit run dashboard/dashboard.py
```

Open the local address printed by Streamlit. The dashboard reads `network_monitor.db`, which the monitoring command creates and updates.

## Demonstrate an outage and recovery

1. In `app/devices/device_config.py`, change Server 1's `status` from `online` to `offline`.
2. Run `python -m app.main`. Server 1 should show `Offline` and `N/A` latency, and the terminal should print an `ALERT` line.
3. Run the command again without changing the status. The device remains offline, but there should be no second `ALERT` for this ongoing incident.
4. Change Server 1's status back to `online` and run the command again. Its configured latency returns and the terminal prints a `RECOVERY` line.
5. Refresh the dashboard. The active alert should be gone, and the incident should appear under recent recoveries.

The alert row keeps both the incident start (`opened_at`) and recovery (`resolved_at`) timestamps. A partial unique index allows only one unresolved alert for each device.

## Optional webhook notifications

To deliver alert transitions to Slack, configure an incoming webhook for a Slack app and set `NETWORK_MONITOR_WEBHOOK_URL` in the terminal before starting the monitoring runner. The URL is a credential, so do not commit it to the project. If it is not configured, the app uses its existing terminal messages. Delivery happens after the cycle is stored; a failed post is reported without undoing the monitoring data. See Slack's [incoming webhook setup guide](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/).

## Run automated tests

```powershell
python -m unittest discover -s tests -v
```

Database-backed tests create temporary SQLite files, so they do not add test observations to the project's `network_monitor.db` history.

## Current scope and next extensions

All bundled IP addresses and service ports are illustrative. Simulation latency is read from configuration and availability comes from the configured status. TCP mode measures a real connection to the configured port; the bundled private addresses are examples and may not exist on the current network.

Possible later extensions include SNMP, device-specific adapters, Docker packaging, and deployment documentation.
