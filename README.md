# Python Network Monitoring Dashboard

A staged project for monitoring a simulated network. Milestone 1 builds a five-device inventory and simulated monitoring report before adding real network checks, a database, a dashboard, and alerts.

## Project plan

### Milestone 1: simulated monitoring engine

- [ ] Use Python 3.11 or newer and create a project virtual environment. The available `py` launcher currently reports Python 3.9.13.
- [x] Create the initial application and device package structure.
- [x] Configure five illustrative simulated devices.
- [x] Print the device inventory in the terminal.
- [x] Report simulated availability from each device's configured status.
- [x] Add fixed simulated latency values for online devices; show no latency when a device is offline.
- [x] Combine availability and latency into one terminal report.
- [ ] Manually change one device to offline, inspect the report, then restore it and inspect the report again.

All device IPs, statuses, and latency values are illustrative. The current milestone does not contact devices or measure live network response time.

### Next milestones

1. Complete and demonstrate the simulated outage/recovery scenario.
2. Add persistent device and monitoring history storage with SQLite.
3. Build the dashboard with device status, latency, history charts, and device details.
4. Add alerts for outages, duplicate suppression, and recovery.
5. Add automated tests and improve handling of monitoring and database failures.
6. Prepare portfolio documentation, an architecture diagram, and demo materials.
7. Consider real ICMP/TCP checks, SNMP, Cisco device integration, and Docker as later extensions.

## Setup

Python 3.11 or newer is recommended. On Windows, check the Python launcher and create a virtual environment from PowerShell:

```powershell
py --version
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run the program directly with `.venv\Scripts\python.exe -m app.main`.

Run the simulated report from the project root:

```powershell
py -m app.main
```

To simulate an outage, change a device's `status` to `offline` in `app/devices/device_config.py`. Restore it to `online` to simulate recovery.

## Project layout

```text
app/
  devices/
    device_config.py
  monitoring/
    availability.py
    latency.py
  main.py
tests/
docs/
```
