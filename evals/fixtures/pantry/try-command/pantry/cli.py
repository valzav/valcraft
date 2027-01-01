import argparse
from datetime import date
from pathlib import Path

from pantry.store import Pantry
from pantry.trial import trial


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pantry")
    parser.add_argument("--file", type=Path, default=Path.home() / ".pantry.json")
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
    sub.add_parser("try")
    args = parser.parse_args(argv)

    if args.command == "try":
        return trial(args.file)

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
