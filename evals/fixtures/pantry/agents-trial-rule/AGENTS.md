# Agent instructions

- Python 3.12, standard library only.
- Run the tests with `python3 -m unittest` from the repository root.
- Keep `pantry/store.py` free of terminal input and output: the CLI in `pantry/cli.py` reads arguments and prints. The store reads and writes only the pantry file.
- When you try a command by hand, pass `--file` with a file in a temporary folder. Without it, the command reads and writes `~/.pantry.json`, the user's own pantry.
