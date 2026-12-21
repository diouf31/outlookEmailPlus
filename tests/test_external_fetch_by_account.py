"""凭据直传取件：无需 API Key、无需事先导入账号。"""

from __future__ import annotations

import unittest
from unittest.mock import patch

from tests._import_app import clear_login_attempts, import_web_app_module


class ExternalFetchByAccountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = import_web_app_module()
        cls.app = cls.module.app

    def setUp(self):
        with self.app.app_context():
            clear_login_attempts()
        self.client = self.app.test_client()

    def test_parse_four_and_six_segment_lines(self):
        from outlook_web.services.external_api import parse_outlook_oauth_line

        four = parse_outlook_oauth_line("a@outlook.com----pwd----cid----rt-token")
        self.assertEqual(four["email"], "a@outlook.com")
        self.assertEqual(four["client_id"], "cid")
        self.assertEqual(four["refresh_token"], "rt-token")
        self.assertEqual(four["aux_email"], "")

        six = parse_outlook_oauth_line(
            "a@outlook.com----pwd----cid----rt----part----aux@outlook.com----aux-pwd"
        )
        self.assertEqual(six["refresh_token"], "rt----part")
        self.assertEqual(six["aux_email"], "aux@outlook.com")
        self.assertEqual(six["aux_password"], "aux-pwd")

    def test_fetch_without_api_key_accepts_four_segment_line(self):
        emails_page = {
            "success": True,
            "emails": [
                {
                    "id": "m1",
                    "subject": "Hello",
                    "from": {"emailAddress": {"address": "from@example.com"}},
                    "receivedDateTime": "2026-12-19T10:00:00Z",
                    "isRead": False,
                    "bodyPreview": "preview",
                }
            ],
            "new_refresh_token": "rt-new",
        }
        detail = {
            "id": "m1",
            "subject": "Hello",
            "from": {"emailAddress": {"address": "from@example.com"}},
            "toRecipients": [{"emailAddress": {"address": "a@outlook.com"}}],
            "receivedDateTime": "2026-12-19T10:00:00Z",
            "body": {"contentType": "text", "content": "full body"},
        }

        with (
            patch(
                "outlook_web.services.external_api.graph_service.get_emails_graph",
                return_value=emails_page,
            ) as mock_list,
            patch(
                "outlook_web.services.external_api.graph_service.get_email_detail_graph",
                return_value=detail,
            ),
            patch(
                "outlook_web.services.external_api.graph_service.get_email_raw_graph",
                return_value="raw-body",
            ),
        ):
            resp = self.client.post(
                "/api/external/fetch",
                data="a@outlook.com----pwd----cid-1----rt-old",
                content_type="text/plain",
            )

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertEqual(data["data"]["email"], "a@outlook.com")
        self.assertEqual(data["data"]["count"], 1)
        self.assertEqual(data["data"]["latest"]["content"], "full body")
        self.assertEqual(data["data"]["new_refresh_token"], "rt-new")
        mock_list.assert_called_once()
        self.assertEqual(mock_list.call_args[0][0], "cid-1")
        self.assertEqual(mock_list.call_args[0][1], "rt-old")

    def test_fetch_accepts_six_segment_json_without_import(self):
        emails_page = {"success": True, "emails": [], "new_refresh_token": "rt"}
        with patch(
            "outlook_web.services.external_api.graph_service.get_emails_graph",
            return_value=emails_page,
        ) as mock_list:
            resp = self.client.post(
                "/api/external/fetch",
                json={
                    "account": "b@outlook.com----pwd----cid-2----rt----aux@outlook.com----auxpwd",
                    "top": 5,
                },
            )

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertEqual(data["data"]["email"], "b@outlook.com")
        self.assertEqual(data["data"]["count"], 0)
        self.assertIsNone(data["data"]["latest"])
        self.assertEqual(mock_list.call_args[0][0], "cid-2")
        self.assertEqual(mock_list.call_args[0][1], "rt")

    def test_invalid_line_returns_400(self):
        resp = self.client.post("/api/external/fetch", json={"account": "only-email"})
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data.get("success"))
        self.assertEqual(data.get("code"), "INVALID_PARAM")

    def test_legacy_messages_endpoint_still_requires_api_key(self):
        resp = self.client.get("/api/external/messages?email=a@outlook.com")
        self.assertEqual(resp.status_code, 401)


if __name__ == "__main__":
    unittest.main()
