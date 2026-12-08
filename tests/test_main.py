import unittest

from pydantic import ValidationError

import main


class ApiModelTests(unittest.TestCase):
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
        self.assertEqual(len(main.ChatIn(message="hello", session_id="a" * 12).session_id), 12)
        self.assertEqual(len(main.ChatIn(message="hello", session_id="b" * 32).session_id), 32)

    def test_chat_trims_message(self):
        self.assertEqual(main.ChatIn(message="  hello  ").message, "hello")


if __name__ == "__main__":
    unittest.main()
