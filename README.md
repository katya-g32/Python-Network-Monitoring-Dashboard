# Python Network Monitoring Dashboard

A staged project for monitoring a simulated network. It includes a five-device inventory, simulated monitoring report, SQLite history, a Streamlit dashboard, and outage/recovery alerts.

## Project plan

### Milestone 1: simulated monitoring engine

- [x] Use Python 3.11 or newer. Python 3.13.17 is installed for this project.
- [x] Create the project virtual environment with Python 3.13.17.
- [x] Create the initial application and device package structure.
- [x] Configure five illustrative simulated devices.
- [x] Print the device inventory in the terminal.
- [x] Report simulated availability from each device's configured status.
- [x] Add fixed simulated latency values for online devices; show no latency when a device is offline.
- [x] Combine availability and latency into one terminal report.
- [x] Store device details and timestamped monitoring results in SQLite.
- [x] Manually change Server 1 to offline, inspect the report, then restore it and confirm its latency returns.
- [x] Add automated unit tests for simulated availability and latency.

All device IPs, statuses, and latency values are illustrative. The current milestone does not contact devices or measure live network response time.

### Milestone 2: dashboard

- [x] Display the latest saved device status and latency from SQLite.
- [x] Show device counts and average online latency.
- [x] Chart historical latency with device and time-range filters.
- [x] Install Python 3.11+ and Streamlit in the project environment, then launch and review the dashboard.
- [x] Add automated dashboard and database tests using temporary SQLite files.

### Milestone 3: automated availability alerts

- [x] Create one alert when a device first goes offline.
- [x] Suppress repeat alerts while the same outage remains active.
- [x] Resolve the alert and record recovery time when the device returns online.
- [x] Show new outage/recovery events in the terminal and active/recent alerts in the dashboard.
- [x] Add automated tests for outage transitions, duplicate suppression, and recovery using temporary SQLite databases.

To demonstrate the flow, set a device status to `offline` in `app/devices/device_config.py` and run `python -m app.main`. The first offline run opens an alert; later offline runs do not create duplicates. Set the device back to `online` and run again to resolve the alert and report recovery.

### Next milestones

1. [x] Add automated tests for alert transitions, duplicate suppression, and recovery.
2. [x] Improve dashboard handling of inaccessible and corrupt SQLite databases.
3. [x] Prepare portfolio documentation, an architecture diagram, and demo materials.
4. [x] Add an opt-in TCP service availability check while keeping simulation as the default.
5. [x] Add an optional monitoring interval and graceful Ctrl+C shutdown.
6. [x] Add optional outage and recovery notifications through a Slack-compatible webhook.
7. Consider ICMP checks, SNMP, device integrations, and Docker as later extensions.

Portfolio resources:

- [Portfolio demo guide](docs/portfolio-demo.md)
- [Architecture and data flow](docs/architecture.md)

## Setup

The dashboard uses Streamlit and Python 3.11 or newer. The project environment is Python 3.13.17. On Windows, create and activate the environment, then install the pinned dependency:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If `py -3.13` does not find the interpreter, use the full path to its `python.exe` to create `.venv`. You can run commands without activating the environment by using `.venv\Scripts\python.exe` in place of `python`.

Run the simulated report from the project root (this remains the default and does not contact any devices):

```powershell
python -m app.main
```

The optional TCP mode attempts a real connection to each device's configured `tcp_port` and records the measured connection time:

```powershell
python -m app.main --mode tcp --timeout 1.5
```

Before using TCP mode, replace the illustrative IP addresses and ports in `app/devices/device_config.py` with devices and services you are authorized to monitor. A successful TCP connection means that service port accepted a connection; a timeout or refused connection is reported as unavailable. It does not prove that a device is powered off.

To repeat checks every 30 seconds, add `--interval 30`. The interval is the pause after a complete cycle; checks run one at a time. Press Ctrl+C to stop cleanly. Omitting `--interval` runs one cycle and exits:

```powershell
python -m app.main --mode tcp --timeout 1.5 --interval 30
```

The same interval option works with simulation, which remains the default:

```powershell
python -m app.main --interval 30
```

## Optional notifications

The runner can send new outage and recovery events to a Slack-compatible incoming webhook. Create an incoming webhook for a Slack app, then set its URL in the environment; keep the URL private and out of source control. In PowerShell, set it for the current terminal session:

```powershell
$env:NETWORK_MONITOR_WEBHOOK_URL = "<your incoming webhook URL>"
python -m app.main --interval 30
```

If the variable is unset, monitoring continues with terminal alerts only. Webhook delivery occurs after the monitoring data is saved. If delivery fails, the runner reports the failure and continues; it does not retry or roll back the cycle. Slack documents [creating and sending to incoming webhooks](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/).

Run the dashboard from the project root:

```powershell
python -m streamlit run dashboard/dashboard.py
```

The dashboard reads the SQLite history created by the report. If it has no data yet, run `python -m app.main` first. The dashboard shows the latest saved state for each device, online/offline and latency totals, and a historical latency chart with device and time-range filters.

Run the automated tests with Python's built-in test runner:

```powershell
python -m unittest discover -s tests -v
```

The database and dashboard tests create temporary databases. They do not read from or write to `network_monitor.db`.

To simulate an outage, change a device's `status` to `offline` in `app/devices/device_config.py`. Restore it to `online` to simulate recovery.

## Project layout

```text
app/
  alerts/
    alert_manager.py
  database/
    database.py
  devices/
    device_config.py
  monitoring/
    availability.py
    latency.py
    tcp_check.py
  notifications/
    webhook.py
  main.py
dashboard/
  dashboard.py
requirements.txt
network_monitor.db  # created automatically when the report is run
tests/
  test_monitoring.py
  test_tcp_check.py
  test_main.py
  test_webhook.py
  test_alerts.py
  test_database.py
  test_dashboard.py
docs/
  architecture.md
  portfolio-demo.md
```
