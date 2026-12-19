"""Store configured devices and monitoring snapshots in SQLite."""

import sqlite3
import os
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional


DEFAULT_DATABASE_PATH = Path(__file__).resolve().parents[2] / "network_monitor.db"


def resolve_database_path(database_path: Optional[Path] = None) -> Path:
    """Resolve an explicit path, test override, or project default in that order."""
    if database_path is not None:
        return Path(database_path)

    configured_path = os.environ.get("NETWORK_MONITOR_DB")
    return Path(configured_path) if configured_path else DEFAULT_DATABASE_PATH


def initialize_database(database_path: Optional[Path] = None) -> None:
    """Create the device and monitoring history tables if they do not exist."""
    database_path = resolve_database_path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(database_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                ip_address TEXT NOT NULL UNIQUE,
                device_type TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS monitoring_history (
                id INTEGER PRIMARY KEY,
                device_id INTEGER NOT NULL,
                checked_at TEXT NOT NULL,
                is_available INTEGER NOT NULL CHECK (is_available IN (0, 1)),
                latency_ms REAL,
                FOREIGN KEY (device_id) REFERENCES devices (id)
            );

            CREATE INDEX IF NOT EXISTS idx_monitoring_history_device_time
                ON monitoring_history (device_id, checked_at);
            """
        )


def save_monitoring_cycle(
    results: List[Dict], database_path: Optional[Path] = None
) -> str:
    """Upsert device details and append one timestamped result per device.

    Each result must contain name, ip, type, available, and latency_ms keys.
    The entire cycle is stored in one transaction so a partial cycle is not
    left behind if saving one of its records fails.
    """
    database_path = resolve_database_path(database_path)
    initialize_database(database_path)
    checked_at = datetime.now(timezone.utc).isoformat(timespec="milliseconds")

    with closing(sqlite3.connect(database_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            for result in results:
                connection.execute(
                    """
                    INSERT INTO devices (name, ip_address, device_type)
                    VALUES (?, ?, ?)
                    ON CONFLICT(ip_address) DO UPDATE SET
                        name = excluded.name,
                        device_type = excluded.device_type
                    """,
                    (result["name"], result["ip"], result["type"]),
                )
                device_row = connection.execute(
                    "SELECT id FROM devices WHERE ip_address = ?",
                    (result["ip"],),
                ).fetchone()
                connection.execute(
                    """
                    INSERT INTO monitoring_history
                        (device_id, checked_at, is_available, latency_ms)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        device_row[0],
                        checked_at,
                        int(result["available"]),
                        result["latency_ms"],
                    ),
                )

    return checked_at


def get_monitoring_history(
    database_path: Optional[Path] = None,
    device_ip: Optional[str] = None,
) -> List[Dict]:
    """Return stored monitoring records, optionally filtered by device IP."""
    database_path = resolve_database_path(database_path)
    if not database_path.exists():
        return []

    with closing(sqlite3.connect(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        if device_ip is None:
            rows = connection.execute(
                """
                SELECT d.name, d.ip_address, d.device_type, h.checked_at,
                       h.is_available, h.latency_ms
                FROM monitoring_history AS h
                JOIN devices AS d ON d.id = h.device_id
                ORDER BY h.checked_at, d.id
                """
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT d.name, d.ip_address, d.device_type, h.checked_at,
                       h.is_available, h.latency_ms
                FROM monitoring_history AS h
                JOIN devices AS d ON d.id = h.device_id
                WHERE d.ip_address = ?
                ORDER BY h.checked_at
                """,
                (device_ip,),
            ).fetchall()

    return [dict(row) for row in rows]
