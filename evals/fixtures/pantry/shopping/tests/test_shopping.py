import tempfile
import unittest
from pathlib import Path

from pantry.shopping import ShoppingList


class ShoppingListTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "shopping.json"

    def tearDown(self):
        self.dir.cleanup()

    def test_add_merges_names_without_case(self):
        s = ShoppingList(self.path)
        s.add("Milk", 1)
        s.add("milk", 2)
        self.assertEqual([(e.name, e.quantity) for e in s.listing()], [("Milk", 3)])

    def test_list_survives_between_runs(self):
        s = ShoppingList(self.path)
        s.add("eggs", 6)
        s.save()
        self.assertEqual([e.name for e in ShoppingList(self.path).listing()], ["eggs"])
