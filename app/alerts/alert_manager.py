"""Apply alert state transitions while a monitoring cycle is saved."""

import sqlite3
from typing import Optional


def update_availability_alert(
    connection: sqlite3.Connection,
    device_id: int,
    available: bool,
    checked_at: str,
) -> Optional[str]:
    """Open one alert on failure and resolve it when the device recovers.

    Returns ``offline`` or ``recovered`` only when an alert state changes.
    Repeated offline or online checks do not create duplicate alert events.
    """
    active_alert = connection.execute(
        """
        SELECT id FROM alerts
        WHERE device_id = ? AND resolved_at IS NULL
        """,
        (device_id,),
    ).fetchone()

    if not available and active_alert is None:
        connection.execute(
            "INSERT INTO alerts (device_id, opened_at) VALUES (?, ?)",
            (device_id, checked_at),
        )
        return "offline"

    if available and active_alert is not None:
        connection.execute(
            "UPDATE alerts SET resolved_at = ? WHERE id = ?",
            (checked_at, active_alert[0]),
        )
        return "recovered"

    return None
