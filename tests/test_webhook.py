"""Unit tests for webhook delivery without posting to an external service."""

import json
import os
import unittest
from unittest.mock import MagicMock, patch

from app.notifications.webhook import (
    WEBHOOK_URL_ENV,
    send_webhook_notification,
)


class WebhookNotificationTests(unittest.TestCase):
    def test_missing_webhook_configuration_disables_delivery(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(send_webhook_notification("test alert"))

    @patch("app.notifications.webhook.urlopen")
    def test_success_posts_slack_text_payload(self, urlopen):
        response = MagicMock()
        response.__enter__.return_value.status = 200
        urlopen.return_value = response
        webhook_url = "https://hooks.example.test/services/fake-token"

        delivered = send_webhook_notification("ALERT: Server 1 is offline", webhook_url)

        self.assertTrue(delivered)
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, webhook_url)
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Content-type"), "application/json")
        self.assertEqual(
            json.loads(request.data),
            {"text": "ALERT: Server 1 is offline"},
        )
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 5)
        response.__exit__.assert_called_once_with(None, None, None)

    @patch("app.notifications.webhook.urlopen", side_effect=OSError("offline"))
    def test_delivery_error_returns_false_without_raising(self, urlopen):
        result = send_webhook_notification(
            "RECOVERY: Server 1 is responding",
            "https://hooks.example.test/services/fake-token",
        )

        self.assertFalse(result)
        urlopen.assert_called_once()

    @patch("app.notifications.webhook.urlopen")
    def test_non_https_webhook_is_rejected_without_request(self, urlopen):
        result = send_webhook_notification(
            "test alert", "http://hooks.example.test/services/fake-token"
        )

        self.assertFalse(result)
        urlopen.assert_not_called()

    @patch("app.notifications.webhook.urlopen")
    def test_webhook_url_can_come_from_environment(self, urlopen):
        response = MagicMock()
        response.__enter__.return_value.status = 200
        urlopen.return_value = response
        webhook_url = "https://hooks.example.test/services/fake-token"

        with patch.dict(os.environ, {WEBHOOK_URL_ENV: webhook_url}):
            result = send_webhook_notification("test alert")

        self.assertTrue(result)
        self.assertEqual(urlopen.call_args.args[0].full_url, webhook_url)


if __name__ == "__main__":
    unittest.main()
