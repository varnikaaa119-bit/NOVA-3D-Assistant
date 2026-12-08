import unittest

import assistant


class OfflineAssistantTests(unittest.TestCase):
    def test_greeting(self):
        self.assertIn("Hey there", assistant._offline_reply("hello NOVA"))

    def test_identity(self):
        self.assertIn("NOVA", assistant._offline_reply("who are you?"))

    def test_joke(self):
        self.assertIn("programmers", assistant._offline_reply("tell me a joke"))

    def test_unknown_prompt_uses_offline_fallback(self):
        self.assertIn("offline mode", assistant._offline_reply("explain deep learning"))


if __name__ == "__main__":
    unittest.main()
