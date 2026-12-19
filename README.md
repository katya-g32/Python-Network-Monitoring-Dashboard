# Python Network Monitoring Dashboard

A staged project for monitoring a simulated network. The project now has a five-device inventory, simulated monitoring report, SQLite history, and a Streamlit dashboard.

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

### Next milestones

1. Add alerts for outages, duplicate suppression, and recovery.
2. Improve handling of database and dashboard failures.
3. Prepare portfolio documentation, an architecture diagram, and demo materials.
4. Consider real ICMP/TCP checks, SNMP, Cisco device integration, and Docker as later extensions.

## Setup

The dashboard uses Streamlit and Python 3.11 or newer. The project environment is Python 3.13.17. On Windows, create and activate the environment, then install the pinned dependency:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If `py -3.13` does not find the interpreter, use the full path to its `python.exe` to create `.venv`. You can run commands without activating the environment by using `.venv\Scripts\python.exe` in place of `python`.

Run the simulated report from the project root:

```powershell
python -m app.main
```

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
  database/
    database.py
  devices/
    device_config.py
  monitoring/
    availability.py
    latency.py
  main.py
dashboard/
  dashboard.py
requirements.txt
network_monitor.db  # created automatically when the report is run
tests/
  test_monitoring.py
  test_database.py
  test_dashboard.py
docs/
```
