<p align="center">
  <img src="https://img.shields.io/badge/✦_Data_Structure_Simulators-DSA_Case_Studies-6366F1?style=for-the-badge&logoColor=white" alt="Data Structure Simulators Badge" />
  <a href="CONTRIBUTING.md" target="_blank"><img src="https://img.shields.io/badge/📋_Coding_Standards-CONTRIBUTING.md-238636?style=for-the-badge&logoColor=white" alt="Coding Standards" /></a>
</p>

<div align="center"></div>

<h1 align="center">✦ data_structure_simulators</h1>

<p align="center">
  <strong>Data Structures and Algorithms (DSA)</strong> &bull; <strong>Visual Case Studies</strong> &bull; <strong>Python &amp; customtkinter</strong><br>
  📍 Polytechnic University of the Philippines, Manila
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/GUI-customtkinter-6F4E37?style=flat-square&logoColor=white" alt="customtkinter" />
  <img src="https://img.shields.io/badge/Stack-LIFO-orange?style=flat-square&logoColor=white" alt="Stack LIFO" />
  <img src="https://img.shields.io/badge/Queue-FIFO-049fd9?style=flat-square&logoColor=white" alt="Queue FIFO" />
  <img src="https://img.shields.io/badge/Trees-Binary_%26_BST-238636?style=flat-square&logoColor=white" alt="Trees" />
  <img src="https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white" alt="Git" />
  <img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white" alt="GitHub" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Course-Data_Structures_%26_Algorithms-orange?style=flat-square" alt="Course" />
  <img src="https://img.shields.io/badge/Case_Studies-5-green?style=flat-square" alt="Case Studies" />
  <img src="https://img.shields.io/badge/Done-1_of_5-blue?style=flat-square" alt="Progress" />
</p>

<p align="center">
  <a href="#-case-studies">Case Studies</a> •
  <a href="#-case-1-parking-lot-stack">Case 1</a> •
  <a href="#-requirements">Requirements</a> •
  <a href="#-run">Run</a> •
  <a href="#-project-structure">Structure</a> •
  <a href="#-contributing">Contributing</a> •
  <a href="#-team">Team</a>
</p>

---

## 🟢 About

```bash
$ whoami
```

Visual simulators for our Data Structures and Algorithms (DSA) case studies. Each case study lives in its own folder and is built with Python and customtkinter.

---

## 📚 Case Studies

| # | Folder | Data Structure | Status |
|:-:|:-------|:---------------|:------:|
| 1 | `parking_lot_stack/` | Stack (LIFO) | ✅ Done |
| 2 | `parking_lot_queue/` | Queue (FIFO) | ⏳ Planned |
| 3 | `binary_tree_traversal/` | Binary tree | ⏳ Planned |
| 4 | `binary_search_tree/` | Binary search tree | ⏳ Planned |
| 5 | `towers_of_hanoi/` | Stack-based puzzle | ⏳ Planned |

---

## 🅿️ Case 1: Parking Lot (Stack)

A parking lot with 10 slots and one opening for entrance and exit. Cars park in ascending order (car 1 in slot 1, car 2 in slot 2, and so on). When a car in the middle leaves, every car on top of it must exit first, wait on the street, and re-enter after it leaves.

Every ENTRY and EXIT is logged live. A car that only steps out to let another car leave still counts as an exit.

**Buttons:** Enter Car, Fill Lot, Depart Selected, Reset, Export Log (CSV). Click a car on the canvas, or pick it from the dropdown, to select it for departure.

### How It Maps to Stack Operations

| Parking Event | Stack Operation |
|:--------------|:----------------|
| Car enters the lot | `push` onto the lot stack |
| Car leaves the lot | `pop` from the lot stack |
| Blocker waits on the street | `push` onto the street stack |
| Blocker re-enters | `pop` from street, `push` to lot |

---

## 🛠 Requirements

* Python 3.12 (3.10 or newer should work)
* customtkinter

```bash
py -3.12 -m pip install customtkinter
```

---

## 💻 Run

```bash
cd parking_lot_stack
py -3.12 parking_lot_stack.py
```

Run the built-in checks without opening the window:

```bash
py -3.12 parking_lot_stack.py --selftest
```

It should print `All --selftest assertions passed.`

---

## 🗂 Project Structure

Each feature follows the same two-file split from [CONTRIBUTING.md](CONTRIBUTING.md):

```text
parking_lot_stack/
├── parking_lot_data.py    # constants and data classes only
└── parking_lot_stack.py   # Stack, engine, GUI, self-test
```

* **Data holder:** state and configuration, no logic.
* **Execution engine:** imports the data holder and runs the logic.

---

## 🤝 Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before you push. In short:

1. Work on your own branch, one case study per branch.
2. Use `snake_case` for files, folders, functions, and variables.
3. Keep code lines to 79 characters and comments to 72.
4. Wrap functional boundaries in `try-except`.
5. Open a pull request. Do not push straight to `main`.

---

## 👥 Team

* TechyElle
* (add your groupmates here)

---

<p align="center">
  <i>"Learning data structures by watching them work."</i>
</p>