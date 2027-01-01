# pantry: product requirements

Author: Robin Park, owner of the project.

## Goal

Our household throws away food because nobody remembers what is in the pantry or when it expires. pantry is a small command-line tool that records what we have and tells us what to use first.

## Stakeholders

- The members of the household, who add items and use them up.
- Robin Park, who maintains the tool.

## Requirements

1. A member can add an item with a name, a quantity, and an optional expiry date. Adding an item that already exists adds to its quantity.
2. A member can list every item, sorted by expiry date, with items that have no expiry date last.
3. A member can list only the items that expire within a given number of days.
4. A member can use up part of an item. The quantity never goes below zero, and an item whose quantity reaches zero disappears from the list.
5. The pantry survives between runs. It is stored in one JSON file, `~/.pantry.json` by default.
6. An item name is matched without regard to case: "Rice" and "rice" are the same item.

## Not in scope

- Several households, sharing, or sync.

The shopping list has its own requirements, in `docs/shopping.md`.
