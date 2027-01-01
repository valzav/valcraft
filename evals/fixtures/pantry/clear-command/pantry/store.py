import json
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass
class Item:
    name: str
    quantity: int
    expires: date | None = None


class Pantry:
    def __init__(self, path: Path):
        self.path = path
        self.items: dict[str, Item] = {}
        if path.exists():
            for row in json.loads(path.read_text()):
                expires = date.fromisoformat(row["expires"]) if row["expires"] else None
                self.items[row["name"].lower()] = Item(
                    row["name"], row["quantity"], expires
                )

    def save(self) -> None:
        rows = [
            {
                "name": i.name,
                "quantity": i.quantity,
                "expires": i.expires.isoformat() if i.expires else None,
            }
            for i in self.items.values()
        ]
        self.path.write_text(json.dumps(rows, indent=2))

    def add(self, name: str, quantity: int, expires: date | None = None) -> Item:
        key = name.lower()
        if key in self.items:
            item = self.items[key]
            item.quantity += quantity
            if expires:
                item.expires = expires
        else:
            item = self.items[key] = Item(name, quantity, expires)
        return item

    def use(self, name: str, quantity: int) -> None:
        key = name.lower()
        item = self.items[key]
        item.quantity = max(0, item.quantity - quantity)
        if item.quantity == 0:
            del self.items[key]

    def clear(self) -> None:
        self.items.clear()

    def listing(
        self, expiring_within: int | None = None, today: date | None = None
    ) -> list[Item]:
        today = today or date.today()  # noqa: DTZ011 - the household's local date
        items = list(self.items.values())
        if expiring_within is not None:
            limit = today + timedelta(days=expiring_within)
            items = [i for i in items if i.expires and i.expires <= limit]
        return sorted(items, key=lambda i: (i.expires is None, i.expires or date.max))
