import unittest

from delegation_report import summarize


class ReportTests(unittest.TestCase):
    def test_latest_per_assignment_and_bead(self):
        rows = summarize([
            {"id": "one", "notes": """unrelated note
DELEGATION a m high rejected 0
DELEGATION a m high accepted 2
DELEGATION b m high rejected 0
DELEGATION c m high infra 0
DELEGATION a m medium accepted 0
DELEGATION a n high infra 0"""},
            {"id": "two", "notes": "DELEGATION a m high accepted 0"},
            {"id": "three", "notes": None},
        ])
        self.assertEqual(dict(rows["m", "high"]),
                         dict(reviewed=3, first_pass=1, revisions=2, infra=1))
        self.assertEqual(rows["m", "medium"]["first_pass"], 1)
        self.assertEqual(dict(rows["n", "high"]), dict(infra=1))

    def test_invalid_record_is_visible_without_echoing_notes(self):
        with self.assertRaisesRegex(ValueError, "^Invalid delegation on one notes line 1$"):
            summarize([{"id": "one", "notes": "DELEGATION a m high accepted -1"}])


if __name__ == "__main__":
    unittest.main()
