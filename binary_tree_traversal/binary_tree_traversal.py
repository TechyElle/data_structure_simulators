"""Execution engine, GUI, and animation for binary tree traversal."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable
import csv
import ctypes
from datetime import datetime
import sys
import tkinter as tk
from tkinter import filedialog, ttk

try:
    import customtkinter as ctk
except ImportError:
    ctk = None

from binary_tree_data import (
    ACCENT_BLUE,
    ACCENT_LIGHT_BLUE,
    ANIMATION_FRAMES,
    BANNER_BG,
    BTN_BG,
    BTN_DISABLED,
    BTN_DISABLED_TEXT,
    BTN_HOVER,
    BTN_PRESSED,
    BTN_TEXT,
    CANVAS_BG,
    CARD_BG,
    CARD_BORDER,
    CARD_HIGHLIGHT,
    EDGE_ACTIVE,
    EDGE_IDLE,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_LOG,
    FONT_NODE_META,
    FONT_NODE_VAL,
    FONT_STATS,
    FONT_SUBHEAD,
    FONT_TABLE_HEADING,
    FRAME_DELAY_MS,
    GLASS_BORDER,
    GLASS_HIGHLIGHT,
    HEADER_BG,
    HEADER_SUBTEXT,
    HEADER_TEXT,
    MAX_DEPTH,
    MAX_NODES,
    NODE_ACTIVE,
    NODE_BORDER,
    NODE_IDLE,
    NODE_SELECTED,
    NODE_VISITED,
    NodeSummary,
    PANEL_BG,
    PRESET_NAMES,
    RESET_RED,
    SLIDER_TRACK,
    TABLE_ALT,
    TABLE_BG,
    TABLE_HEADER,
    TEXT_DARK,
    TEXT_MUTED,
    TEXT_OFFWHITE,
    TEXT_PRIMARY,
    TRAVERSAL_MODES,
    TraversalStep,
    TreeSimulationData,
    VISIT_GREEN,
    WINDOW_BG,
)


class BinaryTreeNode:
    """Single node inside a binary tree with left and right links."""

    def __init__(self, node_id: int, label: str, depth: int = 0) -> None:
        if not label.strip():
            raise ValueError("Node label cannot be empty.")
        self.node_id = node_id
        self.label = label.strip()
        self.depth = depth
        self.left: BinaryTreeNode | None = None
        self.right: BinaryTreeNode | None = None
        self.parent_id: int | None = None


class BinaryTree:
    """Linked binary tree supporting node edits and traversal."""

    def __init__(
        self, max_depth: int = MAX_DEPTH, max_nodes: int = MAX_NODES
    ) -> None:
        if max_depth <= 0 or max_nodes <= 0:
            raise ValueError("Tree bounds must be positive.")
        self._max_depth = max_depth
        self._max_nodes = max_nodes
        self._nodes: dict[int, BinaryTreeNode] = {}
        self._root: BinaryTreeNode | None = None
        self._next_id = 1

    def root(self) -> BinaryTreeNode | None:
        """Return the root node or None when the tree is empty."""
        return self._root

    def size(self) -> int:
        """Return total number of nodes currently in the tree."""
        return len(self._nodes)

    def height(self) -> int:
        """Return node count on the longest root-to-leaf path."""
        try:
            if self._root is None:
                return 0
            max_level = 0
            queue: deque[tuple[BinaryTreeNode, int]] = deque(
                [(self._root, 1)]
            )
            while queue:
                current_node, level_num = queue.popleft()
                if level_num > max_level:
                    max_level = level_num
                if current_node.left is not None:
                    queue.append((current_node.left, level_num + 1))
                if current_node.right is not None:
                    queue.append((current_node.right, level_num + 1))
            return max_level
        except Exception as error:
            raise RuntimeError(f"Height lookup failed: {error}") from error

    def get_node(self, node_id: int) -> BinaryTreeNode:
        """Fetch node by identifier or raise IndexError if missing."""
        if node_id not in self._nodes:
            raise IndexError(f"Node {node_id} does not exist.")
        return self._nodes[node_id]

    def all_nodes(self) -> list[BinaryTreeNode]:
        """Return all nodes ordered by level-order discovery."""
        if self._root is None:
            return []
        ordered: list[BinaryTreeNode] = []
        queue: deque[BinaryTreeNode] = deque([self._root])
        while queue:
            current_node = queue.popleft()
            ordered.append(current_node)
            if current_node.left is not None:
                queue.append(current_node.left)
            if current_node.right is not None:
                queue.append(current_node.right)
        return ordered

    def clear(self) -> None:
        """Remove all nodes and reset node identifier counter."""
        self._nodes.clear()
        self._root = None
        self._next_id = 1

    def set_root(self, label: str) -> BinaryTreeNode:
        """Create the root node when the tree is empty."""
        if self._root is not None:
            raise ValueError("Root already exists.")
        node = BinaryTreeNode(self._next_id, label, depth=0)
        self._next_id += 1
        self._root = node
        self._nodes[node.node_id] = node
        return node

    def insert_child(
        self, parent_id: int, side: str, label: str
    ) -> BinaryTreeNode:
        """Attach a left or right child under an existing parent."""
        if self.size() >= self._max_nodes:
            raise OverflowError("Tree reached maximum node limit.")
        if side not in ("left", "right"):
            raise ValueError("Side must be 'left' or 'right'.")
        parent = self.get_node(parent_id)
        if parent.depth + 1 >= self._max_depth:
            raise OverflowError("Maximum tree depth reached.")
        if side == "left" and parent.left is not None:
            raise ValueError("Left child is already occupied.")
        if side == "right" and parent.right is not None:
            raise ValueError("Right child is already occupied.")

        child = BinaryTreeNode(
            self._next_id, label, depth=parent.depth + 1
        )
        child.parent_id = parent.node_id
        self._next_id += 1
        if side == "left":
            parent.left = child
        else:
            parent.right = child
        self._nodes[child.node_id] = child
        return child

    def insert_level_order(self, label: str) -> BinaryTreeNode:
        """Insert a new node at the first open slot in level order."""
        if self._root is None:
            return self.set_root(label)
        if self.size() >= self._max_nodes:
            raise OverflowError("Tree reached maximum node limit.")

        queue: deque[BinaryTreeNode] = deque([self._root])
        while queue:
            current_node = queue.popleft()
            if current_node.depth + 1 >= self._max_depth:
                continue
            if current_node.left is None:
                return self.insert_child(
                    current_node.node_id, "left", label
                )
            if current_node.right is None:
                return self.insert_child(
                    current_node.node_id, "right", label
                )
            queue.append(current_node.left)
            queue.append(current_node.right)
        raise OverflowError("No open slots within allowed tree depth.")

    def remove_leaf(self, node_id: int) -> str:
        """Delete a leaf node and return its label."""
        node = self.get_node(node_id)
        if node.left is not None or node.right is not None:
            raise ValueError("Only leaf nodes can be removed directly.")
        label = node.label
        if node.parent_id is None:
            self._root = None
        else:
            parent = self.get_node(node.parent_id)
            if parent.left is node:
                parent.left = None
            elif parent.right is node:
                parent.right = None
        del self._nodes[node_id]
        return label

    def build_traversal(
        self, mode: str
    ) -> list[tuple[int, str]]:
        """Generate ordered (node_id, reason) steps for a traversal."""
        if self._root is None:
            return []
        steps: list[tuple[int, str]] = []
        if mode == TRAVERSAL_MODES[0]:
            self._walk_preorder(self._root, steps, "root")
        elif mode == TRAVERSAL_MODES[1]:
            self._walk_inorder(self._root, steps, "root")
        elif mode == TRAVERSAL_MODES[2]:
            self._walk_postorder(self._root, steps, "root")
        elif mode == TRAVERSAL_MODES[3]:
            self._walk_level_order(steps)
        else:
            raise ValueError(f"Unknown traversal mode: {mode}")
        return steps

    def _walk_preorder(
        self,
        node: BinaryTreeNode | None,
        steps: list[tuple[int, str]],
        role: str,
    ) -> None:
        if node is None:
            return
        steps.append((node.node_id, f"Visit {role} {node.label} first"))
        self._walk_preorder(node.left, steps, f"left of {node.label}")
        self._walk_preorder(node.right, steps, f"right of {node.label}")

    def _walk_inorder(
        self,
        node: BinaryTreeNode | None,
        steps: list[tuple[int, str]],
        role: str,
    ) -> None:
        if node is None:
            return
        self._walk_inorder(node.left, steps, f"left of {node.label}")
        steps.append(
            (node.node_id, f"Visit {role} {node.label} after left")
        )
        self._walk_inorder(node.right, steps, f"right of {node.label}")

    def _walk_postorder(
        self,
        node: BinaryTreeNode | None,
        steps: list[tuple[int, str]],
        role: str,
    ) -> None:
        if node is None:
            return
        self._walk_postorder(node.left, steps, f"left of {node.label}")
        self._walk_postorder(node.right, steps, f"right of {node.label}")
        steps.append(
            (node.node_id, f"Visit {role} {node.label} after children")
        )

    def _walk_level_order(self, steps: list[tuple[int, str]]) -> None:
        if self._root is None:
            return
        queue: deque[BinaryTreeNode] = deque([self._root])
        while queue:
            current_node = queue.popleft()
            steps.append(
                (
                    current_node.node_id,
                    f"Dequeue {current_node.label} at depth "
                    f"{current_node.depth}",
                )
            )
            if current_node.left is not None:
                queue.append(current_node.left)
            if current_node.right is not None:
                queue.append(current_node.right)


class TreeEngine:
    """Orchestrates tree presets, edits, and traversal playback."""

    def __init__(self, preset_name: str = PRESET_NAMES[0]) -> None:
        tree = BinaryTree(MAX_DEPTH, MAX_NODES)
        self.data = TreeSimulationData(tree=tree, preset=preset_name)
        self.load_preset(preset_name)

    def load_preset(self, preset_name: str) -> tuple[bool, str]:
        """Populate the tree with one of the built-in structures."""
        try:
            tree = self.data.tree
            tree.clear()
            if preset_name == PRESET_NAMES[0]:
                for label in ("A", "B", "C", "D", "E", "F", "G"):
                    tree.insert_level_order(label)
            elif preset_name == PRESET_NAMES[1]:
                for num in range(1, 16):
                    tree.insert_level_order(str(num))
            elif preset_name == PRESET_NAMES[2]:
                root = tree.set_root("10")
                left_one = tree.insert_child(root.node_id, "left", "5")
                tree.insert_child(root.node_id, "right", "15")
                left_two = tree.insert_child(
                    left_one.node_id, "left", "2"
                )
                tree.insert_child(left_one.node_id, "right", "7")
                tree.insert_child(left_two.node_id, "left", "1")
            elif preset_name == PRESET_NAMES[3]:
                root = tree.set_root("10")
                tree.insert_child(root.node_id, "left", "4")
                right_one = tree.insert_child(
                    root.node_id, "right", "20"
                )
                tree.insert_child(right_one.node_id, "left", "15")
                right_two = tree.insert_child(
                    right_one.node_id, "right", "30"
                )
                tree.insert_child(right_two.node_id, "right", "40")
            else:
                return False, f"Unknown preset '{preset_name}'."

            self.data.preset = preset_name
            root_node = tree.root()
            self.data.selected_node_id = (
                root_node.node_id if root_node is not None else None
            )
            self.reset_traversal()
            return True, f"Loaded '{preset_name}' preset."
        except (ValueError, IndexError, OverflowError) as error:
            return False, str(error)
        except Exception as error:
            return False, f"Unexpected preset error: {error}"

    def set_mode(self, mode: str) -> tuple[bool, str]:
        """Change traversal strategy and reset playback progress."""
        try:
            if mode not in TRAVERSAL_MODES:
                return False, f"Unsupported mode '{mode}'."
            self.data.mode = mode
            self.reset_traversal()
            return True, f"Mode set to {mode}."
        except Exception as error:
            return False, f"Could not switch mode: {error}"

    def reset_traversal(self) -> tuple[bool, str]:
        """Clear visited state and rebuild planned traversal steps."""
        try:
            self.data.planned_steps = self.data.tree.build_traversal(
                self.data.mode
            )
            self.data.step_cursor = 0
            self.data.visited_ids.clear()
            self.data.active_node_id = None
            self.data.logs.clear()
            self._rebuild_summaries()
            return True, "Traversal progress reset."
        except ValueError as error:
            return False, str(error)
        except Exception as error:
            return False, f"Unexpected reset error: {error}"

    def step_next(self) -> tuple[bool, int | None, str]:
        """Advance traversal by one node and log the visit."""
        try:
            if self.data.tree.size() == 0:
                return False, None, "Tree is empty. Add a node first."
            if not self.data.planned_steps:
                self.data.planned_steps = self.data.tree.build_traversal(
                    self.data.mode
                )
            if self.data.step_cursor >= len(self.data.planned_steps):
                return False, None, "Traversal already completed."

            node_id, detail = self.data.planned_steps[
                self.data.step_cursor
            ]
            node = self.data.tree.get_node(node_id)
            self.data.step_cursor += 1
            self.data.active_node_id = node_id
            self.data.visited_ids.append(node_id)

            order_num = self.data.step_cursor
            summary = self.data.summaries.get(node_id)
            if summary is not None:
                summary.visit_order = order_num

            stamp = datetime.now().strftime("%H:%M:%S")
            log_row = TraversalStep(
                number=len(self.data.logs) + 1,
                timestamp=stamp,
                node_id=node_id,
                label=node.label,
                mode=self.short_mode_name(),
                order_index=order_num,
                detail=f"{detail} (#{order_num})",
            )
            self.data.logs.append(log_row)
            return True, node_id, f"Visited {node.label} (#{order_num})."
        except (IndexError, ValueError) as error:
            return False, None, str(error)
        except Exception as error:
            return False, None, f"Traversal step failed: {error}"

    def run_all_immediate(self) -> tuple[bool, list[str], str]:
        """Complete remaining traversal steps without UI animation."""
        try:
            if self.data.tree.size() == 0:
                return False, [], "Tree is empty."
            while not self.is_complete():
                ok, _node_id, msg = self.step_next()
                if not ok:
                    return False, self.visited_labels(), msg
            return True, self.visited_labels(), "Traversal completed."
        except Exception as error:
            return False, [], f"Immediate run failed: {error}"

    def add_level_node(self, label: str) -> tuple[bool, str]:
        """Insert a node in level order and refresh traversal plan."""
        try:
            clean_label = label.strip()
            if not clean_label:
                return False, "Enter a node value before inserting."
            if len(clean_label) > 6:
                return False, "Keep node labels to 6 characters max."
            node = self.data.tree.insert_level_order(clean_label)
            self.data.selected_node_id = node.node_id
            self.reset_traversal()
            return True, f"Inserted node '{node.label}'."
        except (ValueError, OverflowError, IndexError) as error:
            return False, str(error)
        except Exception as error:
            return False, f"Insert failed: {error}"

    def add_child_node(
        self, parent_id: int | None, side: str, label: str
    ) -> tuple[bool, str]:
        """Attach a child under the chosen parent or set root."""
        try:
            clean_label = label.strip()
            if not clean_label:
                return False, "Enter a node value first."
            if len(clean_label) > 6:
                return False, "Keep node labels to 6 characters max."
            if self.data.tree.root() is None:
                node = self.data.tree.set_root(clean_label)
                self.data.selected_node_id = node.node_id
                self.reset_traversal()
                return True, f"Created root '{node.label}'."
            if parent_id is None:
                return False, "Select a parent node on the tree first."
            node = self.data.tree.insert_child(
                parent_id, side, clean_label
            )
            self.data.selected_node_id = node.node_id
            self.reset_traversal()
            return True, f"Added {side} child '{node.label}'."
        except (ValueError, OverflowError, IndexError) as error:
            return False, str(error)
        except Exception as error:
            return False, f"Child insert failed: {error}"

    def remove_selected_leaf(self) -> tuple[bool, str]:
        """Remove the currently selected node if it is a leaf."""
        try:
            if self.data.selected_node_id is None:
                return False, "Select a leaf node to remove."
            node = self.data.tree.get_node(self.data.selected_node_id)
            fallback_id = node.parent_id
            removed_label = self.data.tree.remove_leaf(node.node_id)
            self.data.selected_node_id = fallback_id
            self.reset_traversal()
            return True, f"Removed leaf '{removed_label}'."
        except (ValueError, IndexError) as error:
            return False, str(error)
        except Exception as error:
            return False, f"Remove failed: {error}"

    def clear_tree(self) -> tuple[bool, str]:
        """Remove all nodes from the tree."""
        try:
            self.data.tree.clear()
            self.data.selected_node_id = None
            self.reset_traversal()
            return True, "Cleared tree."
        except Exception as error:
            return False, f"Clear failed: {error}"

    def is_complete(self) -> bool:
        """Return True when all planned traversal steps ran."""
        total = len(self.data.planned_steps)
        return total > 0 and self.data.step_cursor >= total

    def short_mode_name(self) -> str:
        """Return compact traversal label for table cells."""
        return self.data.mode.split(" ")[0].upper()

    def visited_labels(self) -> list[str]:
        """Return labels of visited nodes in traversal order."""
        labels: list[str] = []
        for node_id in self.data.visited_ids:
            try:
                labels.append(self.data.tree.get_node(node_id).label)
            except IndexError:
                continue
        return labels

    def _rebuild_summaries(self) -> None:
        """Refresh per-node parent, children, and depth metadata."""
        self.data.summaries.clear()
        for node in self.data.tree.all_nodes():
            if node.parent_id is None:
                parent_text = "ROOT"
            else:
                parent_text = self.data.tree.get_node(
                    node.parent_id
                ).label
            left_text = node.left.label if node.left else "-"
            right_text = node.right.label if node.right else "-"
            self.data.summaries[node.node_id] = NodeSummary(
                node_id=node.node_id,
                label=node.label,
                parent_label=parent_text,
                children_text=f"L:{left_text} R:{right_text}",
                depth=node.depth,
                visit_order=None,
            )


class BinaryTreeApp(ctk.CTk if ctk is not None else object):
    """GUI window for interactive binary tree traversal simulation."""

    def __init__(self) -> None:
        if ctk is None:
            raise ImportError(
                "customtkinter is required to launch the GUI."
            )
        self._set_dpi_awareness()
        super().__init__()
        self.engine = TreeEngine(PRESET_NAMES[0])
        self.is_running = False
        self.is_animating = False
        self.speed_multiplier = 1.5
        self.pulse_ratio = 0.0
        self.node_positions: dict[int, tuple[float, float]] = {}
        self.node_radius = 22.0
        self.canvas_width = 620.0
        self.canvas_height = 680.0
        self.next_auto_value = 16

        ctk.set_appearance_mode("light")
        self.title("Case Study #3 - Binary Tree Traversal")
        scaling = ctk.ScalingTracker.get_window_scaling(self)
        self.ui_scale = max(1.0, scaling)
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        phys_w = max(1220, min(1600, int(screen_w * 0.94)))
        phys_h = max(700, min(920, int(screen_h * 0.90)))
        win_w = round(phys_w / scaling)
        win_h = round(phys_h / scaling)
        pos_x = max(0, (screen_w - phys_w) // 2)
        pos_y = max(0, (screen_h - phys_h) // 2)
        self.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.minsize(round(1200 / scaling), round(700 / scaling))
        self.configure(fg_color=WINDOW_BG)

        self._build_layout()
        self.bind("<space>", lambda _evt: self.on_step())
        self.bind("<Return>", lambda _evt: self.on_add_level())
        self.refresh_all(
            "Ready. Pick a traversal mode and click [Run] or [Step]."
        )

    def _set_dpi_awareness(self) -> None:
        """Enable crisp DPI scaling on Windows hosts."""
        try:
            awareness = ctypes.c_int()
            result = ctypes.windll.shcore.GetProcessDpiAwareness(
                0, ctypes.byref(awareness)
            )
            if result == 0 and awareness.value != 2:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError, OSError):
            return
        except Exception:
            return

    def _report_error(
        self, category: str, action: str, error: Exception
    ) -> None:
        """Surface non-fatal errors safely inside the status banner."""
        message = f"{category} during {action}: {error}"
        if hasattr(self, "status_var"):
            self.status_var.set(message)
        else:
            print(message)

    def _add_top_highlight(self, parent: ctk.CTkFrame, color: str) -> None:
        """Add a subtle highlight line along the top edge of a card."""
        try:
            line = ctk.CTkFrame(
                parent, height=1, fg_color=color, corner_radius=0
            )
            line.place(relx=0.04, y=1, relwidth=0.92)
        except tk.TclError as error:
            self._report_error("display error", "top highlight", error)
        except Exception as error:
            self._report_error("unexpected error", "top highlight", error)

    def _build_layout(self) -> None:
        """Create left tree canvas and right control/log dashboard."""
        try:
            self.grid_columnconfigure(0, weight=5, uniform="panels")
            self.grid_columnconfigure(1, weight=6, uniform="panels")
            self.grid_rowconfigure(0, weight=1)

            left_panel = ctk.CTkFrame(
                self,
                fg_color=PANEL_BG,
                corner_radius=20,
                border_width=1,
                border_color=GLASS_BORDER,
            )
            left_panel.grid(
                row=0, column=0, sticky="nsew", padx=(14, 7), pady=14
            )
            left_panel.grid_rowconfigure(0, weight=1)
            left_panel.grid_columnconfigure(0, weight=1)

            self.canvas = tk.Canvas(
                left_panel, bg=CANVAS_BG, highlightthickness=0
            )
            self.canvas.grid(
                row=0, column=0, sticky="nsew", padx=10, pady=10
            )
            self.canvas.bind("<Configure>", self._on_canvas_resize)
            self.canvas.bind("<Button-1>", self._on_canvas_click)

            right_panel = ctk.CTkFrame(
                self,
                fg_color=PANEL_BG,
                corner_radius=20,
                border_width=1,
                border_color=GLASS_BORDER,
            )
            right_panel.grid(
                row=0, column=1, sticky="nsew", padx=(7, 14), pady=14
            )
            right_panel.grid_columnconfigure(0, weight=1)
            right_panel.grid_rowconfigure(3, weight=1)
            right_panel.grid_rowconfigure(4, weight=1)

            self._build_header(right_panel)
            self._build_controls(right_panel)
            self._build_counters(right_panel)
            self._build_tables(right_panel)
        except tk.TclError as error:
            self._report_error("display error", "build layout", error)
        except Exception as error:
            self._report_error("unexpected error", "build layout", error)

    def _build_header(self, parent: ctk.CTkFrame) -> None:
        try:
            header = ctk.CTkFrame(
                parent,
                fg_color=HEADER_BG,
                corner_radius=18,
                border_width=1,
                border_color=ACCENT_BLUE,
            )
            header.grid(
                row=0, column=0, sticky="ew", padx=12, pady=(8, 4)
            )
            self._add_top_highlight(header, GLASS_HIGHLIGHT)
            ctk.CTkLabel(
                header,
                text="BINARY TREE TRAVERSAL SIMULATOR",
                font=FONT_SUBHEAD,
                text_color=HEADER_TEXT,
            ).pack(anchor="w", padx=12, pady=(6, 0))
            self.status_var = tk.StringVar(value="")
            ctk.CTkLabel(
                header,
                textvariable=self.status_var,
                font=FONT_BODY,
                text_color=HEADER_SUBTEXT,
                anchor="w",
                wraplength=580,
            ).pack(fill="x", padx=12, pady=(0, 6))
        except tk.TclError as error:
            self._report_error("display error", "build header", error)
        except Exception as error:
            self._report_error("unexpected error", "build header", error)

    def _build_controls(self, parent: ctk.CTkFrame) -> None:
        try:
            controls = ctk.CTkFrame(
                parent,
                fg_color=CARD_BG,
                corner_radius=18,
                border_width=1,
                border_color=CARD_BORDER,
            )
            controls.grid(row=1, column=0, sticky="ew", padx=8, pady=4)
            self._add_top_highlight(controls, CARD_HIGHLIGHT)
            for col_idx in range(5):
                controls.grid_columnconfigure(col_idx, weight=1)

            btn_style = {
                "font": FONT_BODY_BOLD,
                "fg_color": BTN_BG,
                "hover_color": BTN_HOVER,
                "text_color": BTN_TEXT,
                "text_color_disabled": BTN_DISABLED_TEXT,
                "corner_radius": 16,
                "border_width": 1,
                "border_color": BTN_PRESSED,
                "width": 100,
                "height": 32,
            }

            self.run_btn = ctk.CTkButton(
                controls, text="Run", command=self.on_run, **btn_style
            )
            self.run_btn.grid(
                row=0, column=0, padx=(6, 2), pady=(6, 3), sticky="ew"
            )

            self.step_btn = ctk.CTkButton(
                controls, text="Step", command=self.on_step, **btn_style
            )
            self.step_btn.grid(
                row=0, column=1, padx=2, pady=(6, 3), sticky="ew"
            )

            self.reset_btn = ctk.CTkButton(
                controls, text="Reset", command=self.on_reset, **btn_style
            )
            self.reset_btn.grid(
                row=0, column=2, padx=2, pady=(6, 3), sticky="ew"
            )

            self.clear_btn = ctk.CTkButton(
                controls, text="Clear", command=self.on_clear, **btn_style
            )
            self.clear_btn.grid(
                row=0, column=3, padx=2, pady=(6, 3), sticky="ew"
            )

            self.export_btn = ctk.CTkButton(
                controls,
                text="Export Log",
                command=self.on_export_log,
                **btn_style,
            )
            self.export_btn.grid(
                row=0, column=4, padx=(2, 6), pady=(6, 3), sticky="ew"
            )

            row_two = ctk.CTkFrame(controls, fg_color="transparent")
            row_two.grid(
                row=1,
                column=0,
                columnspan=5,
                sticky="ew",
                padx=8,
                pady=(2, 2),
            )
            row_two.grid_columnconfigure(3, weight=1)

            self.mode_var = tk.StringVar(value=TRAVERSAL_MODES[0])
            self.mode_menu = ctk.CTkOptionMenu(
                row_two,
                variable=self.mode_var,
                values=list(TRAVERSAL_MODES),
                font=FONT_BODY,
                width=185,
                height=30,
                fg_color=TABLE_BG,
                button_color=BTN_BG,
                button_hover_color=BTN_HOVER,
                text_color=TEXT_DARK,
                dropdown_fg_color=TABLE_BG,
                dropdown_hover_color=BTN_HOVER,
                dropdown_text_color=TEXT_DARK,
                corner_radius=12,
                command=self._on_mode_change,
            )
            self.mode_menu.grid(row=0, column=0, sticky="w", padx=(0, 6))

            self.preset_var = tk.StringVar(value=PRESET_NAMES[0])
            self.preset_menu = ctk.CTkOptionMenu(
                row_two,
                variable=self.preset_var,
                values=list(PRESET_NAMES),
                font=FONT_BODY,
                width=136,
                height=30,
                fg_color=TABLE_BG,
                button_color=BTN_BG,
                button_hover_color=BTN_HOVER,
                text_color=TEXT_DARK,
                dropdown_fg_color=TABLE_BG,
                dropdown_hover_color=BTN_HOVER,
                dropdown_text_color=TEXT_DARK,
                corner_radius=12,
                command=self._on_preset_change,
            )
            self.preset_menu.grid(
                row=0, column=1, sticky="w", padx=(0, 8)
            )

            self.speed_var = tk.StringVar(value="Speed: 1.5x")
            ctk.CTkLabel(
                row_two,
                textvariable=self.speed_var,
                font=FONT_BODY_BOLD,
                text_color=TEXT_DARK,
            ).grid(row=0, column=2, padx=(4, 4))

            self.speed_slider = ctk.CTkSlider(
                row_two,
                from_=0.5,
                to=5.0,
                number_of_steps=18,
                fg_color=SLIDER_TRACK,
                progress_color=BTN_PRESSED,
                button_color=BTN_BG,
                button_hover_color=BTN_HOVER,
                border_color=ACCENT_BLUE,
                border_width=1,
                command=self._on_speed_change,
            )
            self.speed_slider.set(1.5)
            self.speed_slider.grid(row=0, column=3, sticky="ew", padx=4)

            row_three = ctk.CTkFrame(controls, fg_color="transparent")
            row_three.grid(
                row=2,
                column=0,
                columnspan=5,
                sticky="ew",
                padx=8,
                pady=(2, 6),
            )
            row_three.grid_columnconfigure(0, weight=1)

            self.value_entry = ctk.CTkEntry(
                row_three,
                placeholder_text="Node label (e.g. H or 42)",
                font=FONT_BODY,
                height=30,
                fg_color=TABLE_BG,
                text_color=TEXT_DARK,
                border_color=ACCENT_BLUE,
                border_width=1,
                corner_radius=12,
            )
            self.value_entry.grid(
                row=0, column=0, sticky="ew", padx=(0, 6)
            )

            small_btn = {**btn_style, "width": 94, "height": 30}
            self.add_level_btn = ctk.CTkButton(
                row_three,
                text="Auto Add",
                command=self.on_add_level,
                **small_btn,
            )
            self.add_level_btn.grid(row=0, column=1, padx=2)

            self.add_left_btn = ctk.CTkButton(
                row_three,
                text="+ Left",
                command=lambda: self.on_add_child("left"),
                **small_btn,
            )
            self.add_left_btn.grid(row=0, column=2, padx=2)

            self.add_right_btn = ctk.CTkButton(
                row_three,
                text="+ Right",
                command=lambda: self.on_add_child("right"),
                **small_btn,
            )
            self.add_right_btn.grid(row=0, column=3, padx=2)

            self.del_leaf_btn = ctk.CTkButton(
                row_three,
                text="Del Leaf",
                command=self.on_remove_leaf,
                **small_btn,
            )
            self.del_leaf_btn.grid(row=0, column=4, padx=(2, 0))
        except tk.TclError as error:
            self._report_error("display error", "build controls", error)
        except Exception as error:
            self._report_error("unexpected error", "build controls", error)

    def _build_counters(self, parent: ctk.CTkFrame) -> None:
        try:
            counter_bar = ctk.CTkFrame(
                parent,
                fg_color=CARD_BG,
                corner_radius=18,
                border_width=1,
                border_color=CARD_BORDER,
            )
            counter_bar.grid(row=2, column=0, sticky="ew", padx=8, pady=4)
            self._add_top_highlight(counter_bar, CARD_HIGHLIGHT)
            self.counter_var = tk.StringVar(value="")
            self.output_var = tk.StringVar(value="")
            ctk.CTkLabel(
                counter_bar,
                textvariable=self.counter_var,
                font=FONT_STATS,
                text_color=TEXT_DARK,
            ).pack(anchor="w", padx=10, pady=(4, 0))
            ctk.CTkLabel(
                counter_bar,
                textvariable=self.output_var,
                font=FONT_STATS,
                text_color=TEXT_MUTED,
                wraplength=600,
                justify="left",
            ).pack(anchor="w", padx=10, pady=(0, 4))
        except tk.TclError as error:
            self._report_error("display error", "build counters", error)
        except Exception as error:
            self._report_error("unexpected error", "build counters", error)

    def _make_tree_table(
        self,
        parent: ctk.CTkFrame,
        row_index: int,
        title: str,
        columns: tuple[str, ...],
        headers: tuple[str, ...],
        widths: tuple[int, ...],
        empty_text: str,
    ) -> tuple[ttk.Treeview, ctk.CTkLabel]:
        frame = ctk.CTkFrame(
            parent,
            fg_color=CARD_BG,
            corner_radius=18,
            border_width=1,
            border_color=CARD_BORDER,
        )
        frame.grid(row=row_index, column=0, sticky="nsew", padx=8, pady=4)
        self._add_top_highlight(frame, CARD_HIGHLIGHT)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            frame, text=title, font=FONT_SUBHEAD, text_color=TEXT_DARK
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(4, 2))
        tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            style="Glass.Treeview",
        )
        for col_id, head_text, col_width in zip(columns, headers, widths):
            scaled_w = round(col_width * self.ui_scale)
            min_w = 120 if col_id == columns[-1] else scaled_w
            tree.heading(col_id, text=head_text)
            tree.column(
                col_id,
                width=scaled_w,
                minwidth=min_w,
                anchor="w",
                stretch=(col_id == columns[-1]),
            )
        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=tree.yview,
            style="Glass.Vertical.TScrollbar",
        )
        tree.configure(yscrollcommand=scrollbar.set)
        tree.grid(
            row=1, column=0, sticky="nsew", padx=(8, 0), pady=(0, 6)
        )
        scrollbar.grid(
            row=1, column=1, sticky="ns", padx=(0, 8), pady=(0, 6)
        )
        empty_label = ctk.CTkLabel(
            frame,
            text=empty_text,
            font=FONT_BODY,
            text_color=TEXT_MUTED,
            fg_color=TABLE_BG,
            corner_radius=8,
        )
        empty_label.place(relx=0.5, rely=0.72, anchor="center")
        return tree, empty_label

    def _build_tables(self, parent: ctk.CTkFrame) -> None:
        try:
            style = ttk.Style()
            style.theme_use("clam")
            style.configure(
                "Glass.Treeview",
                background=TABLE_BG,
                foreground=TEXT_DARK,
                fieldbackground=TABLE_BG,
                rowheight=round(30 * self.ui_scale),
                font=FONT_LOG,
                borderwidth=0,
                relief="flat",
            )
            style.map(
                "Glass.Treeview",
                background=[("selected", BTN_BG)],
                foreground=[("selected", BTN_TEXT)],
            )
            style.configure(
                "Glass.Treeview.Heading",
                background=TABLE_HEADER,
                foreground=TEXT_PRIMARY,
                font=FONT_TABLE_HEADING,
                borderwidth=0,
                relief="flat",
                padding=(8, 4),
            )
            style.map(
                "Glass.Treeview.Heading",
                background=[("active", PANEL_BG)],
                foreground=[("active", TEXT_PRIMARY)],
            )
            style.configure(
                "Glass.Vertical.TScrollbar",
                troughcolor=TABLE_BG,
                background=GLASS_HIGHLIGHT,
                bordercolor=CARD_BG,
                lightcolor=GLASS_HIGHLIGHT,
                darkcolor=GLASS_HIGHLIGHT,
                arrowsize=14,
                width=14,
            )

            self.log_tree, self.log_empty = self._make_tree_table(
                parent,
                3,
                "Live Traversal Log",
                ("no", "time", "node", "mode", "detail"),
                ("No.", "Time", "Node", "Mode", "Detail"),
                (58, 112, 82, 128, 300),
                "No traversal steps yet",
            )
            self.log_tree.tag_configure("VISIT", foreground=VISIT_GREEN)
            self.log_tree.tag_configure("row_even", background=TABLE_BG)
            self.log_tree.tag_configure("row_odd", background=TABLE_ALT)

            self.sum_tree, self.sum_empty = self._make_tree_table(
                parent,
                4,
                "Node Summary",
                ("node", "parent", "children", "depth", "order"),
                ("Node", "Parent", "Children", "Depth", "Order"),
                (88, 100, 155, 88, 95),
                "Tree has no nodes",
            )
            self.sum_tree.tag_configure("row_even", background=TABLE_BG)
            self.sum_tree.tag_configure("row_odd", background=TABLE_ALT)
            self.sum_tree.tag_configure("done", foreground=VISIT_GREEN)
        except tk.TclError as error:
            self._report_error("display error", "build tables", error)
        except Exception as error:
            self._report_error("unexpected error", "build tables", error)

    def _on_canvas_resize(self, event: tk.Event) -> None:
        try:
            self.canvas_width = max(360.0, float(event.width))
            self.canvas_height = max(380.0, float(event.height))
            self._draw_scene()
        except tk.TclError as error:
            self._report_error("display error", "resize canvas", error)
        except Exception as error:
            self._report_error("unexpected error", "resize canvas", error)

    def _on_canvas_click(self, event: tk.Event) -> None:
        try:
            if self.is_running or self.is_animating:
                return
            for node_id, coords in self.node_positions.items():
                pos_x, pos_y = coords
                dist_sq = (event.x - pos_x) ** 2 + (event.y - pos_y) ** 2
                if dist_sq <= (self.node_radius + 6.0) ** 2:
                    self.engine.data.selected_node_id = node_id
                    node = self.engine.data.tree.get_node(node_id)
                    self.refresh_all(
                        f"Selected node '{node.label}' (depth {node.depth})."
                    )
                    return
        except (IndexError, tk.TclError) as error:
            self._report_error("selection error", "click node", error)
        except Exception as error:
            self._report_error("unexpected error", "click node", error)

    def _on_mode_change(self, selected_mode: str) -> None:
        try:
            if self.is_running or self.is_animating:
                return
            ok, msg = self.engine.set_mode(selected_mode)
            self._clear_log_tree()
            self.refresh_all(msg if ok else f"Mode error: {msg}")
        except Exception as error:
            self._report_error("unexpected error", "change mode", error)

    def _on_preset_change(self, selected_preset: str) -> None:
        try:
            if self.is_running or self.is_animating:
                return
            ok, msg = self.engine.load_preset(selected_preset)
            self._clear_log_tree()
            self.refresh_all(msg if ok else f"Preset error: {msg}")
        except Exception as error:
            self._report_error("unexpected error", "change preset", error)

    def _on_speed_change(self, value: float) -> None:
        try:
            self.speed_multiplier = float(value)
            self.speed_var.set(f"Speed: {self.speed_multiplier:.1f}x")
        except (TypeError, ValueError) as error:
            self._report_error("input error", "speed change", error)

    def _compute_positions(self) -> None:
        """Compute clean non-overlapping screen coordinates per node."""
        self.node_positions.clear()
        root = self.engine.data.tree.root()
        if root is None:
            return
        usable_w = max(240.0, self.canvas_width - 72.0)
        usable_h = max(200.0, self.canvas_height - 245.0)
        top_y = 104.0
        level_gap = usable_h / max(1, MAX_DEPTH - 1)
        self.node_radius = max(16.0, min(25.0, usable_w / 26.0))
        self._assign_subtree_pos(
            root,
            36.0,
            self.canvas_width - 36.0,
            top_y,
            level_gap,
        )

    def _assign_subtree_pos(
        self,
        node: BinaryTreeNode,
        left_bound: float,
        right_bound: float,
        pos_y: float,
        level_gap: float,
    ) -> None:
        center_x = (left_bound + right_bound) / 2.0
        self.node_positions[node.node_id] = (center_x, pos_y)
        if node.left is not None:
            self._assign_subtree_pos(
                node.left,
                left_bound,
                center_x,
                pos_y + level_gap,
                level_gap,
            )
        if node.right is not None:
            self._assign_subtree_pos(
                node.right,
                center_x,
                right_bound,
                pos_y + level_gap,
                level_gap,
            )

    def _draw_scene(self) -> None:
        """Render binary tree edges, nodes, and bottom output banner."""
        try:
            self.canvas.delete("all")
            self._compute_positions()
            width = self.canvas_width
            height = self.canvas_height

            self.canvas.create_text(
                width / 2.0,
                26.0,
                text=self.engine.data.mode.upper(),
                fill=TEXT_PRIMARY,
                font=FONT_BODY_BOLD,
            )
            self.canvas.create_text(
                width / 2.0,
                58.0,
                text="Click any node to select it as parent or leaf",
                fill=HEADER_SUBTEXT,
                font=FONT_STATS,
            )

            banner_top = height - 96.0
            self.canvas.create_rectangle(
                0, banner_top, width, height, fill=BANNER_BG, outline=""
            )
            self.canvas.create_line(
                14.0,
                banner_top,
                width - 14.0,
                banner_top,
                fill=ACCENT_LIGHT_BLUE,
                width=2,
            )
            seq_items = self.engine.visited_labels()
            seq_text = (
                " -> ".join(seq_items)
                if seq_items
                else "Waiting to start traversal..."
            )
            seq_font = (
                FONT_STATS if len(seq_items) > 8 else FONT_BODY_BOLD
            )
            self.canvas.create_text(
                width / 2.0,
                banner_top + 18.0,
                text="TRAVERSAL SEQUENCE",
                fill=ACCENT_LIGHT_BLUE,
                font=FONT_NODE_META,
            )
            self.canvas.create_text(
                width / 2.0,
                banner_top + 54.0,
                text=seq_text,
                fill=TEXT_PRIMARY,
                font=seq_font,
                width=max(200.0, width - 36.0),
            )

            visited_set = set(self.engine.data.visited_ids)
            active_id = self.engine.data.active_node_id
            selected_id = self.engine.data.selected_node_id

            for node in self.engine.data.tree.all_nodes():
                if node.node_id not in self.node_positions:
                    continue
                parent_x, parent_y = self.node_positions[node.node_id]
                for child_node in (node.left, node.right):
                    if child_node is None:
                        continue
                    child_x, child_y = self.node_positions[
                        child_node.node_id
                    ]
                    edge_visited = (
                        node.node_id in visited_set
                        and child_node.node_id in visited_set
                    )
                    self.canvas.create_line(
                        parent_x,
                        parent_y,
                        child_x,
                        child_y,
                        fill=EDGE_ACTIVE if edge_visited else EDGE_IDLE,
                        width=3 if edge_visited else 2,
                    )

            for node in self.engine.data.tree.all_nodes():
                if node.node_id not in self.node_positions:
                    continue
                pos_x, pos_y = self.node_positions[node.node_id]
                is_active = node.node_id == active_id
                is_visited = node.node_id in visited_set
                is_selected = node.node_id == selected_id

                radius = self.node_radius
                if is_active and self.is_animating:
                    radius += 4.0 * self.pulse_ratio

                if is_active:
                    fill_color = NODE_ACTIVE
                    text_color = TEXT_DARK
                elif is_visited:
                    fill_color = NODE_VISITED
                    text_color = TEXT_PRIMARY
                else:
                    fill_color = NODE_IDLE
                    text_color = TEXT_PRIMARY

                outline_color = (
                    NODE_SELECTED if is_selected else NODE_BORDER
                )
                outline_width = 3 if (is_selected or is_active) else 2

                self.canvas.create_oval(
                    pos_x - radius,
                    pos_y - radius,
                    pos_x + radius,
                    pos_y + radius,
                    fill=fill_color,
                    outline=outline_color,
                    width=outline_width,
                )
                self.canvas.create_text(
                    pos_x,
                    pos_y,
                    text=node.label,
                    fill=text_color,
                    font=FONT_NODE_VAL,
                )

                summary = self.engine.data.summaries.get(node.node_id)
                if summary and summary.visit_order is not None:
                    badge_x = pos_x + radius * 0.72
                    badge_y = pos_y - radius * 0.72
                    self.canvas.create_oval(
                        badge_x - 10,
                        badge_y - 10,
                        badge_x + 10,
                        badge_y + 10,
                        fill=ACCENT_LIGHT_BLUE,
                        outline=WINDOW_BG,
                        width=1,
                    )
                    self.canvas.create_text(
                        badge_x,
                        badge_y,
                        text=str(summary.visit_order),
                        fill=TEXT_DARK,
                        font=FONT_NODE_META,
                    )
        except tk.TclError as error:
            self._report_error("display error", "draw scene", error)
        except Exception as error:
            self._report_error("unexpected error", "draw scene", error)

    def _clear_log_tree(self) -> None:
        for row_id in self.log_tree.get_children():
            self.log_tree.delete(row_id)

    def _sync_log_tree(self) -> None:
        existing = len(self.log_tree.get_children())
        logs = self.engine.data.logs
        if existing > len(logs):
            self._clear_log_tree()
            existing = 0
        for row in logs[existing:]:
            stripe = (
                "row_even" if (row.number - 1) % 2 == 0 else "row_odd"
            )
            self.log_tree.insert(
                "",
                "end",
                values=(
                    row.number,
                    row.timestamp,
                    row.label,
                    row.mode,
                    row.detail,
                ),
                tags=(stripe, "VISIT"),
            )
        children = self.log_tree.get_children()
        if children:
            self.log_tree.see(children[-1])
            self.log_empty.place_forget()
        else:
            self.log_empty.place(relx=0.5, rely=0.72, anchor="center")

    def _sync_summary_tree(self) -> None:
        for row_id in self.sum_tree.get_children():
            self.sum_tree.delete(row_id)
        summaries = list(self.engine.data.summaries.values())
        for row_idx, summary in enumerate(summaries):
            stripe = "row_even" if row_idx % 2 == 0 else "row_odd"
            order_text = (
                f"#{summary.visit_order}"
                if summary.visit_order is not None
                else "-"
            )
            row_tags = (
                (stripe, "done")
                if summary.visit_order is not None
                else (stripe,)
            )
            self.sum_tree.insert(
                "",
                "end",
                values=(
                    summary.label,
                    summary.parent_label,
                    summary.children_text,
                    summary.depth,
                    order_text,
                ),
                tags=row_tags,
            )
        if summaries:
            self.sum_empty.place_forget()
        else:
            self.sum_empty.place(relx=0.5, rely=0.72, anchor="center")

    def refresh_all(self, status_message: str) -> None:
        """Sync canvas, counters, and tables with engine state."""
        try:
            self.status_var.set(status_message)
            total_nodes = self.engine.data.tree.size()
            tree_height = self.engine.data.tree.height()
            visited_count = len(self.engine.data.visited_ids)
            self.counter_var.set(
                f"Nodes: {total_nodes}/{MAX_NODES} | "
                f"Height: {tree_height}/{MAX_DEPTH} | "
                f"Visited: {visited_count}/{total_nodes}"
            )
            seq = self.engine.visited_labels()
            output_text = " -> ".join(seq) if seq else "(none yet)"
            self.output_var.set(f"Output: {output_text}")
            self._sync_log_tree()
            self._sync_summary_tree()
            self._draw_scene()
            self._sync_button_states()
        except tk.TclError as error:
            self._report_error("display error", "refresh UI", error)
        except Exception as error:
            self._report_error("unexpected error", "refresh UI", error)

    def _sync_button_states(self) -> None:
        busy = self.is_running or self.is_animating
        done = self.engine.is_complete()
        empty = self.engine.data.tree.size() == 0
        run_state = "disabled" if (busy or done or empty) else "normal"
        run_fg = BTN_DISABLED if run_state == "disabled" else BTN_BG
        edit_state = "disabled" if busy else "normal"
        edit_fg = BTN_DISABLED if edit_state == "disabled" else BTN_BG
        self.run_btn.configure(state=run_state, fg_color=run_fg)
        self.step_btn.configure(state=run_state, fg_color=run_fg)
        self.reset_btn.configure(state=edit_state, fg_color=edit_fg)
        self.clear_btn.configure(state=edit_state, fg_color=edit_fg)
        self.add_level_btn.configure(state=edit_state, fg_color=edit_fg)
        self.add_left_btn.configure(state=edit_state, fg_color=edit_fg)
        self.add_right_btn.configure(state=edit_state, fg_color=edit_fg)
        self.del_leaf_btn.configure(state=edit_state, fg_color=edit_fg)

    def _animate_pulse(
        self, frame_idx: int, on_finish: Callable[[], None]
    ) -> None:
        try:
            if frame_idx >= ANIMATION_FRAMES:
                self.is_animating = False
                self.pulse_ratio = 0.0
                self._draw_scene()
                on_finish()
                return
            half = ANIMATION_FRAMES / 2.0
            self.pulse_ratio = (
                frame_idx / half
                if frame_idx <= half
                else (ANIMATION_FRAMES - frame_idx) / half
            )
            self._draw_scene()
            delay = max(
                10, round(FRAME_DELAY_MS / max(0.5, self.speed_multiplier))
            )
            self.after(
                delay,
                lambda: self._animate_pulse(frame_idx + 1, on_finish),
            )
        except Exception as error:
            self.is_animating = False
            self._report_error("animation error", "pulse node", error)

    def on_step(self) -> None:
        """Advance traversal by one node with highlight animation."""
        try:
            if self.is_running or self.is_animating:
                return
            ok, _node_id, msg = self.engine.step_next()
            if not ok:
                self.refresh_all(msg)
                return
            self.is_animating = True
            self.refresh_all(msg)
            self._animate_pulse(0, self._sync_button_states)
        except Exception as error:
            self._report_error("unexpected error", "step", error)

    def on_run(self) -> None:
        """Play all remaining traversal steps sequentially."""
        try:
            if self.is_running or self.is_animating:
                return
            if self.engine.is_complete():
                self.refresh_all("Traversal already completed.")
                return
            self.is_running = True
            self._sync_button_states()
            self._run_next_step()
        except Exception as error:
            self.is_running = False
            self._report_error("unexpected error", "run traversal", error)

    def _run_next_step(self) -> None:
        try:
            if not self.is_running:
                return
            ok, _node_id, msg = self.engine.step_next()
            if not ok:
                self.is_running = False
                self.refresh_all(msg)
                return
            self.is_animating = True
            self.refresh_all(msg)
            self._animate_pulse(0, self._schedule_next_run)
        except Exception as error:
            self.is_running = False
            self.is_animating = False
            self._report_error("unexpected error", "run next step", error)

    def _schedule_next_run(self) -> None:
        if not self.is_running or self.engine.is_complete():
            self.is_running = False
            done_msg = (
                "Traversal completed."
                if self.engine.is_complete()
                else "Traversal stopped."
            )
            self.refresh_all(done_msg)
            return
        pause_ms = max(
            40, round(220 / max(0.5, self.speed_multiplier))
        )
        self.after(pause_ms, self._run_next_step)

    def on_reset(self) -> None:
        """Reset traversal playback while keeping the current tree."""
        try:
            self.is_running = False
            self.is_animating = False
            ok, msg = self.engine.reset_traversal()
            self._clear_log_tree()
            self.refresh_all(msg if ok else f"Reset failed: {msg}")
        except Exception as error:
            self._report_error("unexpected error", "reset", error)

    def on_clear(self) -> None:
        """Empty the tree so the user can build one from scratch."""
        try:
            self.is_running = False
            self.is_animating = False
            ok, msg = self.engine.clear_tree()
            self._clear_log_tree()
            self.refresh_all(msg if ok else f"Clear failed: {msg}")
        except Exception as error:
            self._report_error("unexpected error", "clear", error)

    def _read_input_label(self) -> str:
        raw_text = self.value_entry.get().strip()
        if raw_text:
            self.value_entry.delete(0, "end")
            return raw_text
        auto_label = str(self.next_auto_value)
        self.next_auto_value += 1
        return auto_label

    def on_add_level(self) -> None:
        """Insert a node in level order from input box or auto value."""
        try:
            if self.is_running or self.is_animating:
                return
            label = self._read_input_label()
            ok, msg = self.engine.add_level_node(label)
            self._clear_log_tree()
            self.refresh_all(msg)
            if not ok:
                self.status_var.set(msg)
        except Exception as error:
            self._report_error("unexpected error", "add level node", error)

    def on_add_child(self, side: str) -> None:
        """Insert a left or right child under the selected node."""
        try:
            if self.is_running or self.is_animating:
                return
            label = self._read_input_label()
            ok, msg = self.engine.add_child_node(
                self.engine.data.selected_node_id, side, label
            )
            self._clear_log_tree()
            self.refresh_all(msg)
            if not ok:
                self.status_var.set(msg)
        except Exception as error:
            self._report_error("unexpected error", "add child", error)

    def on_remove_leaf(self) -> None:
        """Delete the currently selected leaf node."""
        try:
            if self.is_running or self.is_animating:
                return
            ok, msg = self.engine.remove_selected_leaf()
            self._clear_log_tree()
            self.refresh_all(msg)
        except Exception as error:
            self._report_error("unexpected error", "remove leaf", error)

    def on_export_log(self) -> None:
        """Export traversal steps to a CSV file."""
        try:
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                title="Export Binary Tree Traversal Log",
            )
            if not path:
                return
            with open(path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(
                    ["No.", "Time", "Node", "Mode", "Order", "Detail"]
                )
                for row in self.engine.data.logs:
                    writer.writerow([
                        row.number,
                        row.timestamp,
                        row.label,
                        row.mode,
                        row.order_index,
                        row.detail,
                    ])
            self.status_var.set(f"Exported log to {path}")
        except OSError as error:
            self.status_var.set(f"Export failed: {error}")
        except Exception as error:
            self.status_var.set(f"Unexpected export error: {error}")


class BinaryTreeSelfTest:
    """Headless verification suite for binary tree traversal rules."""

    def run(self) -> None:
        """Verify tree edits, all 4 traversals, and error boundaries."""
        engine = TreeEngine(PRESET_NAMES[0])
        assert engine.data.tree.size() == 7
        assert engine.data.tree.height() == 3

        expected_orders = {
            TRAVERSAL_MODES[0]: ["A", "B", "D", "E", "C", "F", "G"],
            TRAVERSAL_MODES[1]: ["D", "B", "E", "A", "F", "C", "G"],
            TRAVERSAL_MODES[2]: ["D", "E", "B", "F", "G", "C", "A"],
            TRAVERSAL_MODES[3]: ["A", "B", "C", "D", "E", "F", "G"],
        }
        for mode_name, expected in expected_orders.items():
            ok, _msg = engine.set_mode(mode_name)
            assert ok
            ok, labels, _msg = engine.run_all_immediate()
            assert ok
            assert labels == expected
            assert engine.is_complete()
            assert len(engine.data.logs) == 7

        # verify step-by-step playback and summary visit ordering
        ok, _msg = engine.load_preset(PRESET_NAMES[2])
        assert ok
        ok, _msg = engine.set_mode(TRAVERSAL_MODES[1])
        assert ok
        stepped: list[str] = []
        while not engine.is_complete():
            ok, node_id, _msg = engine.step_next()
            assert ok and node_id is not None
            stepped.append(engine.data.tree.get_node(node_id).label)
        assert stepped == ["1", "2", "5", "7", "10", "15"]

        # verify full tree capacity and invalid edits are caught cleanly
        ok, _msg = engine.load_preset(PRESET_NAMES[1])
        assert ok
        assert engine.data.tree.size() == MAX_NODES
        ok, _msg = engine.add_level_node("99")
        assert not ok

        # verify clear, custom child attachment, and leaf removal
        ok, _msg = engine.clear_tree()
        assert ok and engine.data.tree.size() == 0
        ok, _msg = engine.add_child_node(None, "left", "ROOT")
        assert ok
        root_id = engine.data.tree.root().node_id
        ok, _msg = engine.add_child_node(root_id, "left", "L1")
        assert ok
        ok, _msg = engine.add_child_node(root_id, "right", "R1")
        assert ok
        ok, _msg = engine.remove_selected_leaf()
        assert ok and engine.data.tree.size() == 2

        # verify low-level tree raises on misuse
        raw_tree = BinaryTree(max_depth=2, max_nodes=3)
        raw_root = raw_tree.set_root("X")
        try:
            raw_tree.set_root("Y")
            raise AssertionError("Duplicate root should raise ValueError.")
        except ValueError:
            pass
        try:
            raw_tree.get_node(999)
            raise AssertionError("Missing node should raise IndexError.")
        except IndexError:
            pass
        leaf_child = raw_tree.insert_child(raw_root.node_id, "left", "L")
        try:
            raw_tree.remove_leaf(raw_root.node_id)
            raise AssertionError("Non-leaf removal should raise ValueError.")
        except ValueError:
            pass
        assert raw_tree.remove_leaf(leaf_child.node_id) == "L"
        assert raw_tree.remove_leaf(raw_root.node_id) == "X"

        print("All --selftest assertions passed.")


if __name__ == "__main__":
    try:
        if "--selftest" in sys.argv:
            BinaryTreeSelfTest().run()
        else:
            app = BinaryTreeApp()
            app.mainloop()
    except AssertionError as error:
        print(f"Selftest failed: {error}")
        sys.exit(1)
    except ImportError as error:
        print(f"Missing dependency: {error}")
        sys.exit(1)
    except tk.TclError as error:
        print(f"GUI could not start (display unavailable): {error}")
        sys.exit(1)
    except Exception as error:
        print(f"Application error: {error}")
        sys.exit(1)
