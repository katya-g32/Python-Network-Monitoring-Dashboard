"""Streamlit dashboard for the simulated network's SQLite history."""

import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Dict, List

import streamlit as st

from app.database.database import (
    get_alerts,
    get_monitoring_history,
    initialize_database,
    resolve_database_path,
)


st.set_page_config(page_title="Network Monitor", layout="wide")


def format_latency(latency_ms):
    """Format an optional latency value for display."""
    return f"{latency_ms:.1f} ms" if latency_ms is not None else "N/A"


def get_latest_records(history: List[Dict]) -> List[Dict]:
    """Return one newest record per device from chronological history."""
    latest_by_ip = {}
    for record in history:
        latest_by_ip[record["ip_address"]] = record
    return list(latest_by_ip.values())


st.title("Network Monitoring Dashboard")
st.caption("Simulated availability and latency backed by local SQLite history.")

if st.button("Refresh dashboard"):
    st.rerun()

database_path = resolve_database_path()
if not database_path.exists():
    st.info(
        "No monitoring history yet. From the project root, run "
        "`python -m app.main` to record the first simulated monitoring cycle."
    )
    st.stop()

try:
    initialize_database(database_path)
    history = get_monitoring_history(database_path)
    alerts = get_alerts(database_path)
except (OSError, sqlite3.Error) as error:
    st.error(
        "The dashboard could not read its SQLite database. Check that the database "
        "file is accessible and valid. If it is damaged, restore it from a backup "
        "before trying again."
    )
    st.caption(f"Database: {database_path}. Details: {error}")
    st.stop()

if not history:
    st.info(
        "The database has no monitoring history yet. Run `py -m app.main` "
        "from the project root to record a monitoring cycle."
    )
    st.stop()

# The database query returns history oldest-first, so the final row per IP is
# that device's most recent observation.
latest_records = get_latest_records(history)
latest_checked_at = max(record["checked_at"] for record in latest_records)
active_alerts = [alert for alert in alerts if alert["resolved_at"] is None]
recent_recoveries = [alert for alert in alerts if alert["resolved_at"] is not None][:5]
online_count = sum(record["is_available"] for record in latest_records)
offline_count = len(latest_records) - online_count
online_latencies = [
    record["latency_ms"]
    for record in latest_records
    if record["is_available"] and record["latency_ms"] is not None
]
average_latency = (
    sum(online_latencies) / len(online_latencies) if online_latencies else None
)

st.caption(f"Latest recorded cycle: {latest_checked_at} UTC")
metric_columns = st.columns(5)
metric_columns[0].metric("Devices", len(latest_records))
metric_columns[1].metric("Online", online_count)
metric_columns[2].metric("Offline", offline_count)
metric_columns[3].metric("Average latency", format_latency(average_latency))
metric_columns[4].metric("Active alerts", len(active_alerts))

st.subheader("Current device status")
status_rows = []
for record in latest_records:
    status_rows.append(
        {
            "Device": record["name"],
            "IP address": record["ip_address"],
            "Type": record["device_type"],
            "Status": "Online" if record["is_available"] else "Offline",
            "Simulated latency": format_latency(record["latency_ms"]),
        }
    )
st.dataframe(status_rows, width="stretch", hide_index=True)

st.subheader("Offline alerts")
if active_alerts:
    for alert in active_alerts:
        st.error(
            f"{alert['name']} ({alert['ip_address']}) has been offline since "
            f"{alert['opened_at']} UTC."
        )
else:
    st.success("No active offline alerts.")

if recent_recoveries:
    st.markdown("**Recent recoveries**")
    for alert in recent_recoveries:
        st.caption(
            f"{alert['name']} ({alert['ip_address']}) recovered at "
            f"{alert['resolved_at']} UTC; outage started at {alert['opened_at']} UTC."
        )

st.subheader("Latency history")
device_options = {record["ip_address"]: record["name"] for record in latest_records}
selected_ip = st.sidebar.selectbox(
    "Device",
    options=["All devices"] + list(device_options),
    format_func=lambda value: (
        value if value == "All devices" else f"{device_options[value]} ({value})"
    ),
)
range_label = st.sidebar.selectbox(
    "Time range", ["Last hour", "24 hours", "7 days", "All history"]
)

time_ranges = {
    "Last hour": timedelta(hours=1),
    "24 hours": timedelta(hours=24),
    "7 days": timedelta(days=7),
}
chart_history = history
if range_label != "All history":
    cutoff = datetime.now(timezone.utc) - time_ranges[range_label]
    chart_history = [
        row
        for row in history
        if datetime.fromisoformat(row["checked_at"]) >= cutoff
    ]
if selected_ip != "All devices":
    chart_history = [row for row in chart_history if row["ip_address"] == selected_ip]

timestamps = sorted({row["checked_at"] for row in chart_history})
if not timestamps:
    st.info("No measurements fall within this time range.")
else:
    selected_devices = (
        {selected_ip: device_options[selected_ip]}
        if selected_ip != "All devices"
        else device_options
    )
    rows_by_device_and_time = {
        (row["ip_address"], row["checked_at"]): row["latency_ms"]
        for row in chart_history
    }
    chart_data = {
        "Check time (UTC)": [datetime.fromisoformat(value) for value in timestamps]
    }
    chart_columns = []
    for ip_address, name in selected_devices.items():
        chart_columns.append(name)
        chart_data[name] = [
            rows_by_device_and_time.get((ip_address, timestamp))
            for timestamp in timestamps
        ]

    if any(value is not None for name in chart_columns for value in chart_data[name]):
        st.line_chart(
            chart_data,
            x="Check time (UTC)",
            y=chart_columns,
            x_label="Check time",
            y_label="Latency (ms)",
        )
        st.caption(
            "Times are stored in UTC and shown in the browser's local timezone. "
            "Offline checks have no latency and appear as gaps in the chart."
        )
    else:
        st.info("No online latency measurements are available in this range.")

