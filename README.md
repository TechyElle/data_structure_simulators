<p align="center">
  <img src="https://img.shields.io/badge/🧮_DSA-Data_Structure_Simulators-3B82F6?style=for-the-badge&logoColor=white" alt="DSA Simulators Badge" />
</p>

<h1 align="center">🧮 Data Structure Simulators</h1>

<p align="center">
  <strong>Visualize. Step Through. Master Algorithms.</strong>
</p>

<p align="center">
  Interactive Python desktop applications for exploring data structures and algorithms. Each simulator is kept in its own folder, with data/configuration modules separated from its execution engine.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/CustomTkinter-GUI-1F6AA5?style=flat-square&logo=python&logoColor=white" alt="CustomTkinter" />
  <img src="https://img.shields.io/badge/Tkinter-Canvas-4B8BBE?style=flat-square&logo=python&logoColor=white" alt="Tkinter" />
  <img src="https://img.shields.io/badge/OOP-Data_Separated-10B981?style=flat-square&logoColor=white" alt="OOP Architecture" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Case_Studies-5_Complete-22C55E?style=flat-square&logoColor=white" alt="5 Case Studies" />
  <img src="https://img.shields.io/badge/Tests---selftest_CLI-F59E0B?style=flat-square&logoColor=white" alt="Selftest CLI" />
  <img src="https://img.shields.io/badge/Platform-Desktop_GUI-0EA5E9?style=flat-square&logoColor=white" alt="Desktop GUI" />
</p>

<p align="center">
  <a href="#-introduction">Introduction</a> •
  <a href="#-simulators">Simulators</a> •
  <a href="#-requirements">Requirements</a> •
  <a href="#-getting-started">Getting Started</a> •
  <a href="#-run-built-in-checks">Built-in Checks</a> •
  <a href="#-architecture--design">Architecture</a> •
  <a href="#-project-structure">Project Structure</a> •
  <a href="#-contributing">Contributing</a> •
  <a href="#-team">Team</a>
</p>

---

## 📖 Introduction

**Data Structure Simulators** is a collection of five interactive Python desktop applications built to demonstrate core data structures and algorithms through live animations, movement logs, and visual state inspection.

Each case study lives in its own self-contained folder and follows a strict two-file separation between its declarative **Data Holder** module and its **Execution Engine** and GUI module.

> 💡 **Built for live demos &amp; verification**, every simulator includes a headless `--selftest` CLI mode for quick automated assertions alongside its interactive `customtkinter` desktop interface.

---

## 🧩 Simulators

| Case Study | Folder | What It Demonstrates |
|:-----------|:-------|:---------------------|
| 🚗 **Parking Lot (Stack)** | `parking_lot_stack/` | LIFO stack operations and how cars blocking a selected car are moved to the street and restored |
| 🚙 **Parking Lot (Queue)** | `parking_lot_queue/` | FIFO queue operations where front cars shift up on front exit, or front blockers exit and re-enter at the rear |
| 🌳 **Binary Tree Traversal** | `binary_tree_traversal/` | Binary tree traversal (in-order, pre-order, post-order) with animated operations |
| 🔍 **Binary Search Tree** | `binary_search_tree/` | Insert, search, traverse, and delete values in a binary search tree |
| 🗼 **Towers of Hanoi** | `towers_of_hanoi/` | Solve and visualize the puzzle with configurable disks |

---

## 🎬 Demos

- [Binary Search Tree](demo/binary_search_tree_demo.mp4)
- [Binary Tree Traversal](demo/binary_tree_traversal_demo.mp4)
- [Parking Lot (Queue)](demo/parking_lot_queue_demo.mp4)
- [Parking Lot (Stack)](demo/parking_lot_stack_demo.mp4)
- [Towers of Hanoi](demo/towers_of_hanoi_demo.mp4)

---

## 📋 Requirements

| Dependency | Version / Notes |
|:-----------|:----------------|
| 🐍 **Python** | `3.10` or newer |
| 🎨 **`customtkinter`** | Third-party modern Tkinter UI library |
| 🖼️ **Tk Support** | Included with most standard Python installers |

Install the third-party dependency with:

```bash
py -m pip install customtkinter
```

---

## 🚀 Getting Started

Run each application from its own folder so its local data module can be found.

### Example: Parking Lot (Stack)

```bash
cd parking_lot_stack
py parking_lot_stack.py
```

### Example: Parking Lot (Queue)

```bash
cd parking_lot_queue
py parking_lot_queue.py
```

### All Simulator Entry Points

| Case Study | Entry Point |
|:-----------|:------------|
| **Case 1 — Parking Lot (Stack)** | `parking_lot_stack/parking_lot_stack.py` |
| **Case 2 — Parking Lot (Queue)** | `parking_lot_queue/parking_lot_queue.py` |
| **Case 3 — Binary Tree Traversal** | `binary_tree_traversal/binary_tree_traversal.py` |
| **Case 4 — Binary Search Tree** | `binary_search_tree/binary_search_tree.py` |
| **Case 5 — Towers of Hanoi** | `towers_of_hanoi/towers_of_hanoi.py` |

For example, to start the binary search tree application:

```bash
cd binary_search_tree
py binary_search_tree.py
```

---

## ✅ Run Built-in Checks

Each simulator has a `--selftest` mode that runs without opening its GUI. Run these commands from the corresponding folder:

```bash
py parking_lot_stack.py --selftest
py parking_lot_queue.py --selftest
py binary_tree_traversal.py --selftest
py binary_search_tree.py --selftest
py towers_of_hanoi.py --selftest
```

Each successful check prints:

```text
All --selftest assertions passed.
```

---

## 📐 Architecture &amp; Design

| Principle | Implementation |
|:----------|:---------------|
| 🧱 **Data Separation** | Each simulator splits state/constants into a `*_data.py` Data Holder and logic/GUI into the Execution Engine `.py` file |
| 🧩 **Object-Oriented Design** | Core data structures (`Stack`, `Queue`, tree/puzzle engines) and UI controllers are encapsulated in classes |
| 🛡️ **Defensive Error Handling** | Functional boundaries are wrapped in `try-except` blocks so GUIs report errors cleanly instead of crashing |
| 🧪 **Headless Verification** | Every simulator exposes a `--selftest` runner for fast, non-GUI state assertions |

---

## 📁 Project Structure

```text
.
├── 📄 .gitignore
├── 📂 binary_search_tree/
│   ├── 📄 binary_search_tree.py       # Tree operations, interface, and self-test
│   └── 📄 binary_search_tree_data.py  # Tree state and presentation configuration
├── 📂 binary_tree_traversal/
│   ├── 📄 binary_tree_traversal.py    # Traversal logic, interface, and self-test
│   └── 📄 binary_tree_data.py         # Tree data and presentation configuration
├── 📂 parking_lot_queue/
│   ├── 📄 parking_lot_queue.py        # Queue simulation, interface, and self-test
│   └── 📄 parking_lot_queue_data.py   # Queue state and presentation configuration
├── 📂 parking_lot_stack/
│   ├── 📄 parking_lot_stack.py        # Parking simulation, interface, and self-test
│   └── 📄 parking_lot_data.py         # Parking state and presentation configuration
├── 📂 towers_of_hanoi/
│   ├── 📄 towers_of_hanoi.py          # Puzzle logic, interface, and self-test
│   └── 📄 hanoi_data.py               # Puzzle state and presentation configuration
├── 📂 demo/
│   ├── 📄 binary_search_tree_demo.mp4
│   ├── 📄 binary_tree_traversal_demo.mp4
│   ├── 📄 parking_lot_queue_demo.mp4
│   ├── 📄 parking_lot_stack_demo.mp4
│   └── 📄 towers_of_hanoi_demo.mp4
├── 📄 CONTRIBUTING.md                 # Repository workflow, naming, and style rules
└── 📄 README.md                       # You are here!
```

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for repository workflow, naming, architecture, and style guidelines. Work on a feature branch and open a pull request for review.

---

## 👥 Team

- Emmanuel Aguilar
- Marisol B. Dubpaleg
- Jayson Cris Mamaril
- Cielle Mae Peñamora
- Cristian Talidong

<p align="center">
  <strong>Built with 🐍 for interactive Data Structures &amp; Algorithms</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Made_with-Python_3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Made with Python" />
  <img src="https://img.shields.io/badge/UI_by-CustomTkinter-1F6AA5?style=for-the-badge&logo=python&logoColor=white" alt="UI by CustomTkinter" />
</p>
