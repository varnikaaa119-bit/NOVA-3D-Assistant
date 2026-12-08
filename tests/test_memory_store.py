import json
import os
import tempfile
import unittest
from unittest.mock import patch

import memory_store


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = self.temp_dir.name
        self.memory_file = os.path.join(self.data_dir, "memory.json")
        self.patches = [
            patch.object(memory_store, "DATA_DIR", self.data_dir),
            patch.object(memory_store, "MEM_FILE", self.memory_file),
        ]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temp_dir.cleanup()

    def test_new_session_creates_unique_session(self):
        first = memory_store.new_session()
        second = memory_store.new_session()
        self.assertNotEqual(first, second)
        self.assertEqual(len(first), 32)
        self.assertTrue(os.path.exists(self.memory_file))

    def test_messages_are_saved_and_returned_in_order(self):
        session_id = memory_store.new_session()
        memory_store.add_message(session_id, "user", "Hello")
        memory_store.add_message(session_id, "assistant", "Hi there")
        messages = memory_store.history(session_id)
        self.assertEqual([item["content"] for item in messages], ["Hello", "Hi there"])
        self.assertEqual([item["role"] for item in messages], ["user", "assistant"])

    def test_history_respects_limit(self):
        session_id = memory_store.new_session()
        for number in range(4):
            memory_store.add_message(session_id, "user", str(number))
        self.assertEqual(
            [item["content"] for item in memory_store.history(session_id, 2)],
            ["2", "3"],
        )

    def test_invalid_roles_are_rejected(self):
        with self.assertRaises(ValueError):
            memory_store.add_message("a" * 32, "system", "not allowed")

    def test_corrupt_storage_is_recovered_as_empty(self):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.memory_file, "w", encoding="utf-8") as file:
            file.write("{not-json")
        self.assertEqual(memory_store.history("a" * 32), [])

    def test_writes_are_valid_json(self):
        session_id = memory_store.new_session()
        memory_store.add_message(session_id, "user", "persisted")
        with open(self.memory_file, encoding="utf-8") as file:
            payload = json.load(file)
        self.assertEqual(payload[session_id]["messages"][0]["content"], "persisted")


if __name__ == "__main__":
    unittest.main()
