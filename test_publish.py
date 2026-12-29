import unittest

from publish import validate


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.data = {"version": 1, "checkedAt": 1000, "validUntil": 8200, "tiers": [[], [], []]}

    def test_empty_and_unicode_lists(self):
        self.assertIn('"tiers":[[],[],[]]', validate(self.data, 1000))
        self.data["tiers"][2].append("Игрок 1")
        self.assertIn("Игрок 1", validate(self.data, 8199))

    def test_reject_invalid_or_private_fields(self):
        for edits in [dict(user_id=1), dict(version=True), dict(checkedAt=999), dict(validUntil=8300),
                      dict(tiers=[[], []]), dict(tiers=[["Guest"], [], ["guest"]]),
                      dict(tiers=[[{}], [], []]), dict(tiers=[["x\n"], [], []])]:
            with self.assertRaises(ValueError):
                validate({**self.data, **edits}, 1100)

    def test_no_expired_or_future_data(self):
        for now in [950, 8200]:
            with self.assertRaises(ValueError):
                validate(self.data, now)
