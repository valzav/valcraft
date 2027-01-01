import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Entry:
    name: str
    quantity: int


class ShoppingList:
    def __init__(self, path: Path):
        self.path = path
        self.entries: dict[str, Entry] = {}
        if path.exists():
            for row in json.loads(path.read_text()):
                self.entries[row["name"].lower()] = Entry(row["name"], row["quantity"])

    def save(self) -> None:
        rows = [{"name": e.name, "quantity": e.quantity} for e in self.entries.values()]
        self.path.write_text(json.dumps(rows, indent=2))

    def add(self, name: str, quantity: int) -> Entry:
        key = name.lower()
        if key in self.entries:
            entry = self.entries[key]
            entry.quantity += quantity
        else:
            entry = self.entries[key] = Entry(name, quantity)
        return entry

    def listing(self) -> list[Entry]:
        # The order in which the entries were first added.
        return list(self.entries.values())
