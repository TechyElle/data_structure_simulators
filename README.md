# data_structure_simulators

Visual simulators for our Data Structures and Algorithms (DSA) case
studies. Each case study lives in its own folder and is built with
Python and customtkinter.

## Case studies

| # | Folder | Data structure | Status |
| :-: | :--- | :--- | :--- |
| 1 | `parking_lot_stack/` | Stack (LIFO) | Done |
| 2 | `parking_lot_queue/` | Queue (FIFO) | Planned |
| 3 | `binary_tree_traversal/` | Binary tree | Planned |
| 4 | `binary_search_tree/` | Binary search tree | Planned |
| 5 | `towers_of_hanoi/` | Stack-based puzzle | Planned |

## Case 1: Parking lot (stack)

A parking lot with 10 slots and one opening for entrance and exit.
Cars park in ascending order (car 1 in slot 1, car 2 in slot 2, and
so on). When a car in the middle leaves, every car on top of it must
exit first, wait on the street, and re-enter after it leaves.

Every ENTRY and EXIT is logged live. A car that only steps out to let
another car leave still counts as an exit.

**Buttons:** Enter Car, Fill Lot, Depart Selected, Reset, Export Log
(CSV). Click a car on the canvas, or pick it from the dropdown, to
select it for departure.

### How it maps to stack operations

| Parking event | Stack operation |
| :--- | :--- |
| Car enters the lot | `push` onto the lot stack |
| Car leaves the lot | `pop` from the lot stack |
| Blocker waits on the street | `push` onto the street stack |
| Blocker re-enters | `pop` from street, `push` to lot |

## Requirements

* Python 3.12 (3.10 or newer should work)
* customtkinter

```
py -3.12 -m pip install customtkinter
```

## Run

```
cd parking_lot_stack
py -3.12 parking_lot_stack.py
```

Run the built-in checks without opening the window:

```
py -3.12 parking_lot_stack.py --selftest
```

It should print `All --selftest assertions passed.`

## Project structure

Each feature follows the same two-file split from
[CONTRIBUTING.md](CONTRIBUTING.md):

```
parking_lot_stack/
├── parking_lot_data.py    # constants and data classes only
└── parking_lot_stack.py   # Stack, engine, GUI, self-test
```

* **Data holder:** state and configuration, no logic.
* **Execution engine:** imports the data holder and runs the logic.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before you push. In short:

1. Work on your own branch, one case study per branch.
2. Use `snake_case` for files, folders, functions, and variables.
3. Keep code lines to 79 characters and comments to 72.
4. Wrap functional boundaries in `try-except`.
5. Open a pull request. Do not push straight to `main`.

## Team

* TechyElle
* (add your groupmates here)
