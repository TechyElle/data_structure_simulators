"""Execution engine and interface for the binary search tree case
study."""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from binary_search_tree_data import (
    BABY_BLUE,
    BABY_BLUE_HOVER,
    CANVAS_BG,
    CREAM,
    CREAM_MUTED,
    EDGE_COLOR,
    FONT,
    FONT_BODY,
    FONT_BUTTON,
    FONT_MONO,
    FONT_NODE,
    FONT_SECTION,
    FONT_SUBTITLE,
    FONT_TITLE,
    NAVY,
    NAVY_LIGHT,
    NODE_FOUND,
    PANEL_BG,
    TEXT_MUTED,
    TreeNode,
    TreeState,
    WINDOW_BG,
)


class BinarySearchTree:
    """Store integer values using binary search tree ordering."""

    def __init__(self) -> None:
        self.data = TreeState()

    def insert(self, value: int) -> bool:
        """Insert a value; equal values continue down the right edge."""
        try:
            if self.data.root is None:
                self.data.root = TreeNode(value)
                self.data.node_count = 1
                return True
            current = self.data.root
            while True:
                if value < current.value:
                    if current.left is None:
                        current.left = TreeNode(value)
                        self.data.node_count += 1
                        return True
                    current = current.left
                else:
                    if current.right is None:
                        current.right = TreeNode(value)
                        self.data.node_count += 1
                        return True
                    current = current.right
        except Exception as error:
            raise RuntimeError(f"Could not insert {value}: {error}") from error

    def search(self, value: int) -> bool:
        """Return whether the value exists in the tree."""
        try:
            current = self.data.root
            while current is not None:
                if value == current.value:
                    return True
                current = (
                    current.left if value < current.value else current.right
                )
            return False
        except Exception as error:
            raise RuntimeError(
                f"Could not search for {value}: {error}"
            ) from error

    def delete(self, value: int) -> bool:
        """Delete a value and reconnect its children when necessary."""
        try:
            self.data.root, deleted = self._delete_node(
                self.data.root, value
            )
            if deleted:
                self.data.node_count -= 1
            return deleted
        except Exception as error:
            raise RuntimeError(f"Could not delete {value}: {error}") from error

    def _delete_node(
        self, node: TreeNode | None, value: int
    ) -> tuple[TreeNode | None, bool]:
        if node is None:
            return None, False
        if value < node.value:
            node.left, deleted = self._delete_node(node.left, value)
            return node, deleted
        if value > node.value:
            node.right, deleted = self._delete_node(node.right, value)
            return node, deleted
        if node.left is None:
            return node.right, True
        if node.right is None:
            return node.left, True
        successor = node.right
        while successor.left is not None:
            successor = successor.left
        node.value = successor.value
        node.right, _ = self._delete_node(node.right, successor.value)
        return node, True

    def clear(self) -> None:
        """Remove all values from the tree."""
        try:
            self.data.root = None
            self.data.node_count = 0
        except Exception as error:
            raise RuntimeError(f"Could not clear the tree: {error}") from error

    def traversal(self, order: str) -> list[int]:
        """Return values in preorder, inorder, or postorder."""
        try:
            result: list[int] = []

            def visit(node: TreeNode | None) -> None:
                if node is None:
                    return
                if order == "Preorder":
                    result.append(node.value)
                visit(node.left)
                if order == "Inorder":
                    result.append(node.value)
                visit(node.right)
                if order == "Postorder":
                    result.append(node.value)

            if order not in {"Preorder", "Inorder", "Postorder"}:
                raise ValueError(f"Unknown traversal order: {order}")
            visit(self.data.root)
            return result
        except ValueError:
            raise
        except Exception as error:
            raise RuntimeError(
                f"Could not traverse the tree: {error}"
            ) from error

    def height(self) -> int:
        """Return tree height measured in nodes, or zero when empty."""
        try:
            def measure(node: TreeNode | None) -> int:
                if node is None:
                    return 0
                return 1 + max(measure(node.left), measure(node.right))

            return measure(self.data.root)
        except Exception as error:
            raise RuntimeError(
                f"Could not measure tree height: {error}"
            ) from error


class BinarySearchTreeApp(ctk.CTk):
    """Interactive binary search tree simulator."""

    def __init__(self) -> None:
        try:
            super().__init__()
            ctk.set_appearance_mode("light")
            self.engine = BinarySearchTree()
            self._found_value: int | None = None
            self.title("Binary Search Tree | Data Structure Simulator")
            self.geometry("1120x780")
            self.minsize(820, 620)
            self.configure(fg_color=WINDOW_BG)
            self._build_layout()
            self._draw_tree()
            self._update_stats()
        except Exception as error:
            raise RuntimeError(
                f"Could not start the simulator: {error}"
            ) from error

    def _build_layout(self) -> None:
        try:
            self.grid_columnconfigure(0, weight=1)
            self.grid_rowconfigure(2, weight=0)

            header = ctk.CTkFrame(self, fg_color="transparent")
            header.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 8))
            ctk.CTkLabel(
                header,
                text="Binary Search Tree",
                font=FONT_TITLE,
                text_color=CREAM,
            ).pack(anchor="w")
            ctk.CTkLabel(
                header,
                text="Enter 7-30 numbers (seperated by comma)",
                font=FONT_SUBTITLE,
                text_color=TEXT_MUTED,
            ).pack(anchor="w", pady=(2, 0))

            controls = ctk.CTkFrame(
                self,
                fg_color=CREAM,
                corner_radius=12,
                border_width=1,
                border_color=CREAM_MUTED,
            )
            controls.grid(
                row=1, column=0, sticky="ew", padx=24, pady=(4, 12)
            )
            controls.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(
                controls,
                text="INSERT VALUES",
                font=FONT_SECTION,
                text_color=NAVY,
            ).grid(row=0, column=0, sticky="w", padx=(14, 12), pady=12)

            self.insert_var = tk.StringVar()
            self.insert_entry = ctk.CTkEntry(
                controls,
                textvariable=self.insert_var,
                placeholder_text="e.g. 50, 30, 70, 20, 40, 60, 80",
                font=FONT_BODY,
                height=40,
                fg_color="#FFFEFB",
                text_color=NAVY,
                placeholder_text_color="#A4B0BC",
                border_color="#B9C9D8",
            )
            self.insert_entry.grid(
                row=0, column=1, sticky="ew", padx=4, pady=10
            )
            self.insert_entry.bind("<Return>", self._on_generate_key)

            self.generate_button = ctk.CTkButton(
                controls,
                text="Generate",
                command=self.on_generate,
                font=FONT_BUTTON,
                height=40,
                width=132,
                corner_radius=8,
                fg_color=BABY_BLUE,
                hover_color=BABY_BLUE_HOVER,
                text_color=NAVY,
            )
            self.generate_button.grid(
                row=0, column=2, padx=(8, 14), pady=10
            )

            operations = ctk.CTkFrame(self, fg_color="transparent")
            operations.grid(
                row=2, column=0, sticky="new", padx=24, pady=(0, 10)
            )
            operations.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(
                operations,
                text="VALUE",
                font=FONT_BUTTON,
                text_color=CREAM_MUTED,
            ).grid(row=0, column=0, padx=(0, 8))
            self.value_var = tk.StringVar()
            self.value_entry = ctk.CTkEntry(
                operations,
                textvariable=self.value_var,
                placeholder_text="Integer",
                width=130,
                height=36,
                font=FONT_BODY,
                fg_color=CREAM,
                text_color=NAVY,
                border_color="#B9C9D8",
            )
            self.value_entry.grid(row=0, column=1, sticky="w", padx=(0, 8))
            self.value_entry.bind("<Return>", self._on_search_key)

            self._make_action_button(
                operations, "Search", self.on_search, 2
            )
            self._make_action_button(
                operations, "Delete", self.on_delete, 3
            )
            self._make_action_button(
                operations, "Reset", self.on_reset, 4
            )
            self.status_var = tk.StringVar(
                value="Enter values to build a tree."
            )
            ctk.CTkLabel(
                operations,
                textvariable=self.status_var,
                font=FONT_BODY,
                text_color=CREAM_MUTED,
                anchor="e",
            ).grid(row=0, column=5, sticky="e", padx=(12, 0))

            tree_panel = ctk.CTkFrame(
                self,
                fg_color=PANEL_BG,
                corner_radius=12,
                border_width=1,
                border_color="#344B67",
            )
            tree_panel.grid(
                row=3, column=0, sticky="nsew", padx=24, pady=(0, 12)
            )
            tree_panel.grid_columnconfigure(0, weight=1)
            tree_panel.grid_rowconfigure(0, weight=1)
            self.grid_rowconfigure(3, weight=1)

            self.canvas = tk.Canvas(
                tree_panel,
                bg=CANVAS_BG,
                highlightthickness=0,
                xscrollincrement=24,
                yscrollincrement=24,
            )
            self.canvas.grid(
                row=0, column=0, sticky="nsew", padx=(10, 0), pady=10
            )
            x_scroll = ttk.Scrollbar(
                tree_panel, orient="horizontal", command=self.canvas.xview
            )
            y_scroll = ttk.Scrollbar(
                tree_panel, orient="vertical", command=self.canvas.yview
            )
            self.canvas.configure(
                xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set
            )
            x_scroll.grid(
                row=1, column=0, sticky="ew", padx=(10, 0), pady=(0, 10)
            )
            y_scroll.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=10)
            self.canvas.bind("<Configure>", lambda _event: self._draw_tree())

            footer = ctk.CTkFrame(self, fg_color="transparent")
            footer.grid(row=4, column=0, sticky="ew", padx=24, pady=(0, 16))
            footer.grid_columnconfigure(1, weight=1)
            self.stats_var = tk.StringVar(value="Nodes  0    Height  0")
            ctk.CTkLabel(
                footer,
                textvariable=self.stats_var,
                font=FONT_BUTTON,
                text_color=CREAM,
            ).grid(row=0, column=0, sticky="w")
            self.traversal_var = tk.StringVar(value="INORDER   —")
            ctk.CTkLabel(
                footer,
                textvariable=self.traversal_var,
                font=FONT_MONO,
                text_color=BABY_BLUE,
                anchor="e",
            ).grid(row=0, column=1, sticky="e", padx=(8, 0))
        except tk.TclError as error:
            raise RuntimeError(
                f"Could not build the interface: {error}"
            ) from error
        except Exception as error:
            raise RuntimeError(
                f"Unexpected interface error: {error}"
            ) from error

    def _make_action_button(
        self,
        parent: ctk.CTkFrame,
        label: str,
        command: object,
        column: int,
    ) -> None:
        try:
            ctk.CTkButton(
                parent,
                text=label,
                command=command,
                font=FONT_BUTTON,
                height=36,
                width=88,
                corner_radius=8,
                fg_color=BABY_BLUE,
                hover_color=BABY_BLUE_HOVER,
                text_color=NAVY,
            ).grid(row=0, column=column, padx=4)
        except tk.TclError as error:
            self._show_status(f"Could not create {label} control: {error}")
        except Exception as error:
            self._show_status(f"Unexpected {label} control error: {error}")

    def _parse_value(self) -> int | None:
        try:
            raw_value = self.value_var.get().strip()
            if not raw_value:
                self._show_status("Enter an integer first.")
                return None
            return int(raw_value)
        except ValueError:
            self._show_status("The value must be a whole integer.")
            return None
        except Exception as error:
            self._show_status(f"Could not read the value: {error}")
            return None

    def on_generate(self) -> None:
        """Validate the full list, then replace the current tree."""
        try:
            raw_values = self.insert_var.get().strip()
            if not raw_values:
                self._show_status("Enter comma-separated integers first.")
                return
            tokens = [token.strip() for token in raw_values.split(",")]
            if any(not token for token in tokens):
                self._show_status(
                    "Check the list: values need commas between them."
                )
                return
            values = [int(token) for token in tokens]
            self.engine.clear()
            self._found_value = None
            inserted = sum(self.engine.insert(value) for value in values)
            duplicates = len(values) - inserted
            self._refresh_tree()
            detail = f"Generated {inserted} nodes."
            if duplicates:
                detail += f" Kept {duplicates} duplicate(s) on the right."
            self._show_status(detail)
        except ValueError:
            self._show_status("Every entry must be a whole integer.")
        except Exception as error:
            self._show_status(f"Could not generate the tree: {error}")

    def on_search(self) -> None:
        """Highlight the requested value when it exists."""
        try:
            value = self._parse_value()
            if value is None:
                return
            found = self.engine.search(value)
            self._found_value = value if found else None
            self._refresh_tree()
            if found:
                message = f"Highlighted {value} in the tree."
            else:
                message = f"{value} was not found."
            self._show_status(message)
        except Exception as error:
            self._show_status(f"Search failed: {error}")

    def on_delete(self) -> None:
        """Delete the requested value if it exists."""
        try:
            value = self._parse_value()
            if value is None:
                return
            deleted = self.engine.delete(value)
            self._found_value = None
            self._refresh_tree()
            message = (
                f"Deleted {value}." if deleted else f"{value} was not found."
            )
            self._show_status(message)
        except Exception as error:
            self._show_status(f"Delete failed: {error}")

    def on_reset(self) -> None:
        """Clear the tree and related output."""
        try:
            self.engine.clear()
            self._found_value = None
            self.insert_var.set("")
            self.value_var.set("")
            self._refresh_tree()
            self._show_status("Tree cleared.")
        except Exception as error:
            self._show_status(f"Reset failed: {error}")

    def _refresh_tree(self) -> None:
        try:
            self._draw_tree()
            self._update_stats()
            values = self.engine.traversal("Inorder")
            output = ", ".join(str(value) for value in values) or "—"
            self.traversal_var.set(f"INORDER   {output}")
        except tk.TclError as error:
            self._show_status(f"Display update failed: {error}")
        except Exception as error:
            self._show_status(f"Could not refresh the tree: {error}")

    def _update_stats(self) -> None:
        try:
            self.stats_var.set(
                f"Nodes  {self.engine.data.node_count}    "
                f"Height  {self.engine.height()}"
            )
        except Exception as error:
            self._show_status(f"Could not update tree statistics: {error}")

    def _draw_tree(self) -> None:
        try:
            if not hasattr(self, "canvas"):
                return
            self.canvas.delete("all")
            root = self.engine.data.root
            if root is None:
                width = max(self.canvas.winfo_width(), 420)
                height = max(self.canvas.winfo_height(), 300)
                self.canvas.configure(scrollregion=(0, 0, width, height))
                self.canvas.create_text(
                    width / 2,
                    height / 2,
                    text="Your tree will appear here",
                    fill=TEXT_MUTED,
                    font=(FONT, 17),
                )
                return

            positions: dict[int, tuple[float, float]] = {}
            index = 0

            def assign_positions(node: TreeNode | None, depth: int) -> None:
                nonlocal index
                if node is None:
                    return
                assign_positions(node.left, depth + 1)
                index += 1
                positions[id(node)] = (index * 64.0, 54.0 + depth * 76.0)
                assign_positions(node.right, depth + 1)

            assign_positions(root, 0)
            view_width = max(self.canvas.winfo_width(), 420)
            view_height = max(self.canvas.winfo_height(), 300)
            tree_height = self.engine.height()

            horizontal_span = (index + 1) * 64.0
            if horizontal_span <= view_width:
                horizontal_offset = (
                    view_width - (64.0 + index * 64.0)
                ) / 2
            else:
                horizontal_offset = -32.0

            top_y = 54.0
            bottom_y = 54.0 + (tree_height - 1) * 76.0
            vertical_span = bottom_y - top_y
            if vertical_span + 64.0 <= view_height:
                vertical_offset = (
                    view_height - (top_y + bottom_y)
                ) / 2
            else:
                vertical_offset = -22.0

            for node_id, (x_pos, y_pos) in list(positions.items()):
                positions[node_id] = (
                    x_pos + horizontal_offset,
                    y_pos + vertical_offset,
                )

            content_width = max(view_width, horizontal_span + 64.0)
            content_height = max(view_height, bottom_y + 64.0)
            self.canvas.configure(
                scrollregion=(0, 0, content_width, content_height)
            )

            def draw_edges(node: TreeNode | None) -> None:
                if node is None:
                    return
                x_pos, y_pos = positions[id(node)]
                for child in (node.left, node.right):
                    if child is None:
                        continue
                    child_x, child_y = positions[id(child)]
                    self.canvas.create_line(
                        x_pos,
                        y_pos,
                        child_x,
                        child_y,
                        fill=EDGE_COLOR,
                        width=2,
                    )
                    draw_edges(child)

            def draw_nodes(node: TreeNode | None) -> None:
                if node is None:
                    return
                x_pos, y_pos = positions[id(node)]
                radius = 23
                fill = (
                    NODE_FOUND
                    if node.value == self._found_value
                    else BABY_BLUE
                )
                self.canvas.create_oval(
                    x_pos - radius,
                    y_pos - radius,
                    x_pos + radius,
                    y_pos + radius,
                    fill=fill,
                    outline=(
                        CREAM
                        if node.value == self._found_value
                        else EDGE_COLOR
                    ),
                    width=3 if node.value == self._found_value else 2,
                )
                self.canvas.create_text(
                    x_pos,
                    y_pos,
                    text=str(node.value),
                    fill=NAVY,
                    font=FONT_NODE,
                )
                draw_nodes(node.left)
                draw_nodes(node.right)

            draw_edges(root)
            draw_nodes(root)
        except tk.TclError as error:
            self._show_status(f"Tree drawing failed: {error}")
        except Exception as error:
            self._show_status(f"Unexpected drawing error: {error}")

    def _show_status(self, message: str) -> None:
        try:
            self.status_var.set(message)
        except (AttributeError, tk.TclError):
            print(message)
        except Exception as error:
            print(f"Could not update status: {error}")

    def _on_generate_key(self, _event: tk.Event) -> str:
        self.on_generate()
        return "break"

    def _on_search_key(self, _event: tk.Event) -> str:
        self.on_search()
        return "break"


class BinarySearchTreeSelfTest:
    """Headless checks for insertion, traversal, search, and
    deletion."""

    def run(self) -> None:
        try:
            tree = BinarySearchTree()
            for value in (50, 30, 70, 20, 40, 60, 80):
                assert tree.insert(value)
            assert tree.insert(30)
            assert tree.data.node_count == 8
            assert tree.height() == 4
            assert tree.search(60)
            assert not tree.search(99)
            assert tree.traversal("Inorder") == [
                20, 30, 30, 40, 50, 60, 70, 80
            ]
            assert tree.traversal("Preorder") == [
                50, 30, 20, 40, 30, 70, 60, 80
            ]
            assert tree.traversal("Postorder") == [
                20, 30, 40, 30, 60, 80, 70, 50
            ]
            assert tree.delete(20)
            assert tree.delete(70)
            assert tree.delete(50)
            assert not tree.delete(999)
            assert tree.traversal("Inorder") == [30, 30, 40, 60, 80]
            assert tree.data.node_count == 5
            tree.clear()
            assert tree.data.root is None
            assert tree.data.node_count == 0
            print("All --selftest assertions passed.")
        except AssertionError:
            raise
        except Exception as error:
            raise RuntimeError(f"BST self-test failed: {error}") from error


if __name__ == "__main__":
    try:
        if "--selftest" in sys.argv:
            BinarySearchTreeSelfTest().run()
        else:
            app = BinarySearchTreeApp()
            app.mainloop()
    except AssertionError as error:
        print(f"Selftest failed: {error}")
        sys.exit(1)
    except tk.TclError as error:
        print(f"GUI could not start (display unavailable): {error}")
        sys.exit(1)
    except Exception as error:
        print(f"Application error: {error}")
        sys.exit(1)
