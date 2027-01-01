import argparse
from datetime import date
from pathlib import Path

from pantry.shopping import ShoppingList
from pantry.store import Pantry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pantry")
    parser.add_argument("--file", type=Path, default=Path.home() / ".pantry.json")
    parser.add_argument(
        "--shopping-file", type=Path, default=Path.home() / ".pantry-shopping.json"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    add.add_argument("name")
    add.add_argument("quantity", type=int)
    add.add_argument("--expires", type=date.fromisoformat)
    show = sub.add_parser("list")
    show.add_argument("--expiring", type=int)
    use = sub.add_parser("use")
    use.add_argument("name")
    use.add_argument("quantity", type=int)
    shop = sub.add_parser("shop")
    shop_sub = shop.add_subparsers(dest="shop_command", required=True)
    shop_add = shop_sub.add_parser("add")
    shop_add.add_argument("name")
    shop_add.add_argument("quantity", type=int)
    shop_sub.add_parser("list")
    args = parser.parse_args(argv)

    if args.command == "shop":
        shopping = ShoppingList(args.shopping_file)
        if args.shop_command == "add":
            shopping.add(args.name, args.quantity)
        else:
            for entry in shopping.listing():
                print(f"{entry.name}\t{entry.quantity}")
        shopping.save()
        return 0

    pantry = Pantry(args.file)
    if args.command == "add":
        pantry.add(args.name, args.quantity, args.expires)
    elif args.command == "use":
        pantry.use(args.name, args.quantity)
    else:
        for item in pantry.listing(args.expiring):
            print(f"{item.name}\t{item.quantity}\t{item.expires or '-'}")
    pantry.save()
    return 0
