import copy
import unittest

import logic


def sample():
    return [
        {"id": 1, "title": "Python", "category": "программирование", "amount": 4, "completed": False},
        {"id": 2, "title": "Математика", "category": "математика", "amount": 2, "completed": True},
    ]


class ValidateTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(logic.validate_records(sample()), [])

    def test_empty_list_valid(self):
        self.assertEqual(logic.validate_records([]), [])

    def test_root_not_list(self):
        self.assertTrue(logic.validate_records({"id": 1}))

    def test_missing_key(self):
        data = sample()
        del data[0]["category"]
        self.assertTrue(logic.validate_records(data))

    def test_duplicate_id(self):
        data = sample()
        data[1]["id"] = 1
        self.assertTrue(logic.validate_records(data))

    def test_strict_types(self):
        bad_values = [
            ("id", True), ("id", 0), ("id", "1"), ("id", 1.0),
            ("title", "   "), ("title", 5), ("category", ""),
            ("amount", True), ("amount", -1), ("amount", "4"), ("amount", 2.5),
            ("completed", 1), ("completed", "true"),
        ]
        for key, value in bad_values:
            with self.subTest(key=key, value=value):
                data = sample()
                data[0][key] = value
                self.assertTrue(logic.validate_records(data))

    def test_extra_keys_allowed(self):
        data = sample()
        data[0]["note"] = object()
        self.assertEqual(logic.validate_records(data), [])


class ParseAmountTests(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(logic.parse_amount(" 4 "), 4)
        self.assertEqual(logic.parse_amount("0"), 0)

    def test_bad(self):
        for text in ["", "abc", "-1", "2.5", "1_0", "True", "٣"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    logic.parse_amount(text)


class AddTests(unittest.TestCase):
    def test_add_to_empty_gets_id_1(self):
        records = []
        record = logic.add_record(records, "  Python ", " учёба ", 3)
        self.assertEqual(record["id"], 1)
        self.assertEqual(record["title"], "Python")
        self.assertEqual(record["category"], "учёба")
        self.assertIs(record["completed"], False)
        self.assertEqual(len(records), 1)

    def test_id_is_max_plus_one(self):
        records = sample()
        logic.delete_record(records, 1)
        self.assertEqual(logic.add_record(records, "Новая", "х", 1)["id"], 3)

    def test_duplicate_titles_allowed(self):
        records = []
        logic.add_record(records, "Python", "а", 1)
        logic.add_record(records, "Python", "а", 1)
        self.assertEqual([r["id"] for r in records], [1, 2])

    def test_invalid_input_does_not_add(self):
        records = []
        for title, category, amount in [("", "а", 1), ("  ", "а", 1), ("т", "", 1),
                                        ("т", "а", -1), ("т", "а", "abc"), ("т", "а", True)]:
            with self.subTest(title=title, category=category, amount=amount):
                with self.assertRaises(ValueError):
                    logic.add_record(records, title, category, amount)
        self.assertEqual(records, [])


class FindTests(unittest.TestCase):
    def test_case_insensitive(self):
        records = [{"id": 1, "title": "Python", "category": "а", "amount": 1, "completed": False}]
        self.assertEqual(len(logic.find_records(records, "PY")), 1)
        self.assertEqual(len(logic.find_records(records, "ТОН".lower())), 0)

    def test_cyrillic_case(self):
        records = sample()
        self.assertEqual(logic.find_records(records, "МАТЕМ")[0]["id"], 2)

    def test_empty_query_rejected(self):
        with self.assertRaises(ValueError):
            logic.find_records(sample(), "   ")

    def test_not_found_and_no_mutation(self):
        records = sample()
        before = copy.deepcopy(records)
        self.assertEqual(logic.find_records(records, "нет такого"), [])
        self.assertEqual(records, before)


class StatusDeleteTests(unittest.TestCase):
    def test_set_completed(self):
        records = sample()
        self.assertTrue(logic.set_completed(records, 1, True))
        self.assertTrue(records[0]["completed"])
        self.assertTrue(logic.set_completed(records, 1, False))
        self.assertFalse(records[0]["completed"])

    def test_unknown_id_status(self):
        records = sample()
        before = copy.deepcopy(records)
        self.assertFalse(logic.set_completed(records, 99, True))
        self.assertEqual(records, before)

    def test_delete_keeps_other_ids(self):
        records = sample()
        self.assertTrue(logic.delete_record(records, 1))
        self.assertEqual([r["id"] for r in records], [2])
        self.assertEqual(logic.add_record(records, "Новая", "а", 1)["id"], 3)

    def test_delete_unknown_id(self):
        records = sample()
        before = copy.deepcopy(records)
        self.assertFalse(logic.delete_record(records, 99))
        self.assertEqual(records, before)


class StatisticsTests(unittest.TestCase):
    def test_empty(self):
        stats = logic.statistics([])
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["completed"], 0)
        self.assertEqual(stats["not_completed"], 0)
        self.assertEqual(stats["total_amount"], 0)
        self.assertEqual(stats["by_category"], {})

    def test_acceptance_4_and_2(self):
        stats = logic.statistics(sample())
        self.assertEqual(stats["total"], 2)
        self.assertEqual(stats["completed"], 1)
        self.assertEqual(stats["not_completed"], 1)
        self.assertEqual(stats["total_amount"], 6)

    def test_two_categories_sorted(self):
        records = [
            {"id": 1, "title": "а", "category": "языки", "amount": 3, "completed": True},
            {"id": 2, "title": "б", "category": "математика", "amount": 2, "completed": False},
            {"id": 3, "title": "в", "category": "языки", "amount": 1, "completed": False},
        ]
        stats = logic.statistics(records)
        self.assertEqual(list(stats["by_category"].items()), [("математика", 2), ("языки", 4)])

    def test_category_edge_spaces(self):
        records = [
            {"id": 1, "title": "а", "category": " учёба", "amount": 1, "completed": False},
            {"id": 2, "title": "б", "category": "учёба ", "amount": 2, "completed": False},
        ]
        self.assertEqual(logic.statistics(records)["by_category"], {"учёба": 3})

    def test_no_mutation(self):
        records = sample()
        before = copy.deepcopy(records)
        logic.statistics(records)
        self.assertEqual(records, before)


if __name__ == "__main__":
    unittest.main()

