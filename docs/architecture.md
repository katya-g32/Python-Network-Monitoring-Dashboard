# Architecture

The project separates simulated checks, persistence and alert state, and presentation. A monitoring cycle writes the observation and any alert transition together, while the dashboard reads the resulting history.

```mermaid
flowchart LR
    Config["Device configuration<br/>device_config.py"] --> Main["Monitoring runner<br/>app/main.py"]
    Main --> Mode{"Selected mode"}
    Mode --> Sim["Simulation<br/>availability.py + latency.py"]
    Mode --> TCP["TCP service check<br/>tcp_check.py"]
    Sim --> Cycle["Monitoring results"]
    TCP --> Cycle
    Cycle --> Save["save_monitoring_cycle"]
    Save --> DeviceTable[("devices")]
    Save --> HistoryTable[("monitoring_history")]
    Save --> AlertLogic["Alert transition logic<br/>alert_manager.py"]
    AlertLogic --> AlertTable[("alerts")]
    Save --> Terminal["Terminal report and<br/>new event messages"]
    Terminal --> Notifier["Optional webhook notifier<br/>notifications/webhook.py"]
    Notifier --> Channel["Slack-compatible channel"]
    DeviceTable --> Dashboard["Streamlit dashboard<br/>dashboard.py"]
    HistoryTable --> Dashboard
    AlertTable --> Dashboard
    Dashboard --> View["Current status, alert state,<br/>recoveries, latency history"]
```

## Responsibilities

- **Device configuration** provides the simulated device inventory, status, and latency values.
- **Monitoring functions** translate configuration into availability and latency observations.
- **Mode selection** keeps simulation as the default and uses TCP service checks only when `--mode tcp` is supplied.
- **Interval loop** optionally repeats completed cycles after a configured pause; Ctrl+C exits the loop cleanly.
- **Database layer** upserts device metadata and appends timestamped monitoring history.
- **Alert logic** creates an incident on the first offline observation, ignores continued offline observations while that incident is active, and resolves it on recovery.
- **Terminal runner** prints each cycle and reports alert transitions from that cycle.
- **Webhook notifier** sends only new outage/recovery events when `NETWORK_MONITOR_WEBHOOK_URL` is configured; delivery failures do not undo saved history.
- **Dashboard** reads SQLite and presents the latest state, alert status, recent recoveries, and filtered latency history.

SQLite stores alert transitions with the monitoring cycle. This keeps the observation and its corresponding alert state consistent when a cycle succeeds, and avoids duplicate active incidents for the same device.

## Data flow for one device

1. The runner reads the configured device.
2. Availability and latency functions produce one observation.
3. The database layer writes the observation and checks whether alert state must change.
4. The terminal reports new outage or recovery transitions.
5. The dashboard reads the saved data and shows the current state and history.
