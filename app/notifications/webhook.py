"""Send alert transition messages to a Slack-compatible incoming webhook."""

import json
import os
from typing import Optional
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


WEBHOOK_URL_ENV = "NETWORK_MONITOR_WEBHOOK_URL"
WEBHOOK_TIMEOUT_SECONDS = 5


def send_webhook_notification(
    message: str,
    webhook_url: Optional[str] = None,
) -> Optional[bool]:
    """Post a message, returning None if disabled and False if delivery fails.

    The URL can be passed directly or supplied through the environment. It is
    never included in output because webhook URLs act like credentials.
    """
    destination = webhook_url or os.environ.get(WEBHOOK_URL_ENV)
    if not destination:
        return None
    try:
        parsed_destination = urlsplit(destination)
        if parsed_destination.scheme != "https" or not parsed_destination.netloc:
            return False

        request = Request(
            destination,
            data=json.dumps({"text": message}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=WEBHOOK_TIMEOUT_SECONDS) as response:
            return 200 <= response.status < 300
    except (OSError, URLError, ValueError):
        return False
