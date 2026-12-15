"""State holders and palette for the binary search tree simulator."""

from __future__ import annotations

from dataclasses import dataclass


WINDOW_BG = "#0F1B2D"
PANEL_BG = "#162338"
CANVAS_BG = "#101D30"
CREAM = "#F7F3EA"
CREAM_MUTED = "#D6D1C6"
BABY_BLUE = "#A8D8F0"
BABY_BLUE_HOVER = "#8CC7E8"
NAVY = "#1F2A37"
NAVY_LIGHT = "#26395A"
TEXT_MUTED = "#AAB8C8"
NODE_FOUND = "#D8EEF8"
EDGE_COLOR = "#7FAFD0"

FONT = "Segoe UI"
FONT_TITLE = (FONT, 25, "bold")
FONT_SUBTITLE = (FONT, 13)
FONT_SECTION = (FONT, 15, "bold")
FONT_BODY = (FONT, 13)
FONT_BUTTON = (FONT, 13, "bold")
FONT_NODE = (FONT, 13, "bold")
FONT_MONO = ("Consolas", 13)


@dataclass
class TreeNode:
    """One value and its child links in a binary search tree."""

    value: int
    left: TreeNode | None = None
    right: TreeNode | None = None


@dataclass
class TreeState:
    """Holds the root node and the number of unique values."""

    root: TreeNode | None = None
    node_count: int = 0