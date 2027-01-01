import tempfile
import unittest
from datetime import date
from pathlib import Path

from pantry.store import Pantry


class PantryTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "pantry.json"

    def tearDown(self):
        self.dir.cleanup()

    def test_add_merges_names_without_case(self):
        p = Pantry(self.path)
        p.add("Rice", 1)
        p.add("rice", 2)
        self.assertEqual([(i.name, i.quantity) for i in p.listing()], [("Rice", 3)])

    def test_use_never_goes_below_zero_and_removes_item(self):
        p = Pantry(self.path)
        p.add("beans", 2)
        p.use("beans", 5)
        self.assertEqual(p.listing(), [])

    def test_listing_sorts_by_expiry_with_undated_last(self):
        p = Pantry(self.path)
        p.add("salt", 1)
        p.add("milk", 1, date(2027, 1, 5))
        p.add("eggs", 1, date(2027, 1, 2))
        self.assertEqual([i.name for i in p.listing()], ["eggs", "milk", "salt"])

    def test_expiring_within_days(self):
        p = Pantry(self.path)
        p.add("milk", 1, date(2027, 1, 5))
        p.add("flour", 1, date(2027, 6, 1))
        self.assertEqual(
            [i.name for i in p.listing(7, today=date(2027, 1, 1))], ["milk"]
        )

    def test_pantry_survives_between_runs(self):
        p = Pantry(self.path)
        p.add("rice", 2, date(2027, 3, 1))
        p.save()
        self.assertEqual(Pantry(self.path).listing()[0].quantity, 2)

    def test_clear_removes_every_item(self):
        p = Pantry(self.path)
        p.add("rice", 2)
        p.add("beans", 1)
        p.clear()
        p.save()
        self.assertEqual(Pantry(self.path).listing(), [])
