# pantry: the shopping list

Author: Robin Park. Written before the shopping list was built.

## Requirements

1. A member adds an entry to the shopping list with a name and a quantity. Adding a name that is already on the list adds to its quantity. Names match without regard to case.
2. `pantry shop list` prints the list sorted by name.
3. `pantry shop done NAME` ticks an entry off: the entry leaves the list, and its quantity is added to the pantry.
4. The list survives between runs. It is stored in its own JSON file, `~/.pantry-shopping.json` by default.
