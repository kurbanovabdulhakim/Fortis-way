# -*- coding: utf-8 -*-
import unittest
from unittest.mock import patch, MagicMock
import json
import urllib.error
import socket

from scripts.movewise_client import MoveWiseClient


class TestMoveWiseClient(unittest.TestCase):
    def test_client_init_and_headers(self):
        client = MoveWiseClient(token="mock_token_123", timeout=10.0)
        self.assertEqual(client.base_url, "https://app.movewise.ru/api/v1")
        self.assertEqual(client.timeout, 10.0)
        headers = client._build_headers()
        self.assertEqual(headers["Authorization"], "Bearer mock_token_123")
        self.assertEqual(headers["Accept"], "application/json")
        self.assertEqual(headers["Content-Type"], "application/json")

    def test_missing_token_fails_fast(self):
        client = MoveWiseClient(token="", login_username="", login_password="")
        res = client.get_me()
        self.assertFalse(res["ok"])
        self.assertEqual(res["error_code"], "NO_TOKEN")
        self.assertIn("токен", res["error"].lower())

    @patch("scripts.movewise_client.urllib.request.urlopen")
    def test_timeout_fails_fast_without_hanging(self, mock_urlopen):
        mock_urlopen.side_effect = socket.timeout("timed out")
        client = MoveWiseClient(token="valid_tok", timeout=5.0)
        res = client.create_request(title="Ташкент — Германия")
        self.assertFalse(res["ok"])
        self.assertEqual(res["error_code"], "TIMEOUT")
        mock_urlopen.assert_called_once()

    @patch("scripts.movewise_client.urllib.request.urlopen")
    def test_http_401_handled_cleanly(self, mock_urlopen):
        err_stream = MagicMock()
        err_stream.read.return_value = json.dumps({"error": "Unauthorized"}).encode("utf-8")
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://app.movewise.ru/api/v1/requests",
            code=401,
            msg="Unauthorized",
            hdrs={},
            fp=err_stream,
        )
        client = MoveWiseClient(token="expired_tok", login_username="", login_password="")
        res = client.list_requests()
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], 401)
        self.assertEqual(res["error_code"], "UNAUTHORIZED")

    @patch("scripts.movewise_client.urllib.request.urlopen")
    def test_create_and_set_route_payloads(self, mock_urlopen):
        resp_mock = MagicMock()
        resp_mock.status = 200
        resp_mock.read.return_value = json.dumps({"id": 77, "number": "CF-2026-0002"}).encode("utf-8")
        resp_mock.__enter__.return_value = resp_mock
        mock_urlopen.return_value = resp_mock

        client = MoveWiseClient(token="valid_tok")
        res = client.create_request(title="Ташкент — Москва")
        self.assertTrue(res["ok"])
        self.assertEqual(res["data"]["id"], 77)

        route_res = client.set_route(77, [
            {"kind": "loading", "address": "Ташкент, Сергели"},
            {"kind": "unloading", "address": "Москва, Химки"},
        ])
        self.assertTrue(route_res["ok"])


if __name__ == "__main__":
    unittest.main()
