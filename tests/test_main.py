import unittest
from unittest.mock import patch

from pydantic import ValidationError

import main


class ApiTests(unittest.TestCase):
    def test_health_endpoint_payload(self):
        self.assertEqual(main.health(), {"status": "ok", "service": "nova"})

    def test_chat_rejects_blank_message(self):
        with self.assertRaises(ValidationError):
            main.ChatIn(message="   ")

    def test_chat_rejects_oversized_message(self):
        with self.assertRaises(ValidationError):
            main.ChatIn(message="x" * 4001)

    def test_chat_rejects_malformed_session_id(self):
        with self.assertRaises(ValidationError):
            main.ChatIn(message="hello", session_id="../etc/passwd")

    def test_chat_accepts_legacy_and_new_session_ids(self):
        self.assertEqual(
            len(main.ChatIn(message="hello", session_id="a" * 12).session_id), 12
        )
        self.assertEqual(
            len(main.ChatIn(message="hello", session_id="b" * 32).session_id), 32
        )

    def test_chat_trims_message(self):
        self.assertEqual(main.ChatIn(message="  hello  ").message, "hello")

    @patch("main.assistant.reply", return_value="Hello from NOVA")
    @patch("main.memory_store.new_session", return_value="c" * 32)
    def test_chat_creates_session_and_returns_reply(self, _new_session, _reply):
        response = main.chat(main.ChatIn(message="hello NOVA"))
        self.assertEqual(response, {
            "reply": "Hello from NOVA",
            "session_id": "c" * 32,
        })


if __name__ == "__main__":
    unittest.main()
