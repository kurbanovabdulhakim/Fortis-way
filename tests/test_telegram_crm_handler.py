# -*- coding: utf-8 -*-
import unittest
from unittest.mock import MagicMock, patch

from scripts.telegram_bot import LibrarianRouter


class TestTelegramCrmHandler(unittest.TestCase):
    def setUp(self):
        self.storage = MagicMock()
        self.client = MagicMock()
        self.router = LibrarianRouter(storage=self.storage, client=self.client)

    @patch("scripts.telegram_bot.create_crm_lead")
    def test_crm_command_success(self, mock_create):
        mock_create.return_value = {
            "ok": True,
            "number": "CF-2026-0002",
            "url": "https://app.movewise.ru/requests/105",
            "parsed": {"direction": "Ташкент → Германия"},
        }
        reply = self.router.handle_message({
            "message_id": 10,
            "chat": {"id": 8930092703},
            "text": "/crm Ташкент - Германия, текстиль 22т, $8000",
        })
        self.assertIsInstance(reply, str)
        self.assertIn("CF-2026-0002", reply)
        self.assertIn("https://app.movewise.ru/requests/105", reply)

    @patch("scripts.telegram_bot.create_crm_lead")
    def test_crm_command_fails_fast_cleanly(self, mock_create):
        mock_create.return_value = {
            "ok": False,
            "error_code": "NO_TOKEN",
            "error": "Не задан токен авторизации MoveWise",
            "task_id": 42,
        }
        reply = self.router.handle_message({
            "message_id": 11,
            "chat": {"id": 8930092703},
            "text": "в срм Ташкент - Москва, почта 6т",
        })
        self.assertIsInstance(reply, str)
        self.assertIn("NO_TOKEN", reply)
        self.assertIn("#42", reply)


if __name__ == "__main__":
    unittest.main()
