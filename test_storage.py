import json
import os
import tempfile
import unittest

import storage


def sample():
    return [
        {"id": 1, "title": "Python", "category": "программирование", "amount": 4, "completed": False},
        {"id": 2, "title": "Математика", "category": "математика", "amount": 2, "completed": True},
    ]


class StorageTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "data.json")

    def write_raw(self, data: bytes):
        with open(self.path, "wb") as file:
            file.write(data)

    def test_save_and_load_roundtrip(self):
        records = sample()
        self.assertTrue(storage.save_records(self.path, records))
        self.assertEqual(storage.load_records(self.path), records)

    def test_saved_file_is_utf8_without_escapes(self):
        storage.save_records(self.path, sample())
        with open(self.path, "rb") as file:
            text = file.read().decode("utf-8")
        self.assertIn("программирование", text)

    def test_empty_list(self):
        self.write_raw(b"[]")
        self.assertEqual(storage.load_records(self.path), [])

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            storage.load_records(self.path)

    def test_broken_json_raises_and_file_unchanged(self):
        raw = b'[{"id": 1,'
        self.write_raw(raw)
        with self.assertRaises(storage.StorageError):
            storage.load_records(self.path)
        with open(self.path, "rb") as file:
            self.assertEqual(file.read(), raw)

    def test_wrong_encoding(self):
        self.write_raw(json.dumps(sample(), ensure_ascii=False).encode("cp1251"))
        with self.assertRaises(storage.StorageError):
            storage.load_records(self.path)

    def test_duplicate_id(self):
        data = sample()
        data[1]["id"] = 1
        self.write_raw(json.dumps(data).encode("utf-8"))
        with self.assertRaises(storage.StorageError):
            storage.load_records(self.path)

    def test_wrong_types(self):
        for key, value in [("amount", "4"), ("completed", 1), ("id", True), ("title", " ")]:
            with self.subTest(key=key):
                data = sample()
                data[0][key] = value
                self.write_raw(json.dumps(data).encode("utf-8"))
                with self.assertRaises(storage.StorageError):
                    storage.load_records(self.path)

    def test_root_not_list(self):
        self.write_raw(b'{"id": 1}')
        with self.assertRaises(storage.StorageError):
            storage.load_records(self.path)

    def test_extra_keys_preserved(self):
        data = sample()
        data[0]["note"] = "заметка"
        storage.save_records(self.path, data)
        self.assertEqual(storage.load_records(self.path)[0]["note"], "заметка")

    def test_save_error_raises_and_old_file_intact(self):
        storage.save_records(self.path, sample())
        with open(self.path, "rb") as file:
            before = file.read()
        # запись в несуществующую папку — ошибка
        bad_path = os.path.join(self._tmp.name, "нет_папки", "data.json")
        with self.assertRaises(OSError):
            storage.save_records(bad_path, sample())
        # неподдерживаемое значение — ошибка сериализации, старый файл цел
        with self.assertRaises(TypeError):
            storage.save_records(self.path, [object()])
        with open(self.path, "rb") as file:
            self.assertEqual(file.read(), before)
        leftovers = [name for name in os.listdir(self._tmp.name) if name.endswith(".tmp")]
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()

