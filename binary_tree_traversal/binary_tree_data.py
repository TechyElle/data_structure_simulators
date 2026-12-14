"""State holders and constants for binary tree traversal."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from binary_tree_traversal import BinaryTree


MAX_DEPTH = 4
MAX_NODES = 15
ANIMATION_FRAMES = 10
FRAME_DELAY_MS = 16

TRAVERSAL_MODES = (
    "Preorder (Root-L-R)",
    "Inorder (L-Root-R)",
    "Postorder (L-R-Root)",
    "Level-Order (BFS)",
)

PRESET_NAMES = (
    "Balanced (7)",
    "Full (15)",
    "Left-Heavy",
    "Right-Heavy",
)

WINDOW_BG = "#0F1B2D"
HEADER_BG = "#162338"
HEADER_TEXT = "#F7F3EA"
HEADER_SUBTEXT = "#B8C7DB"
PANEL_BG = "#1B2B45"
CARD_BG = "#F7F3EA"
TABLE_BG = "#FBF8F1"
TABLE_ALT = "#EFE9DC"
TABLE_HEADER = "#26395A"
CANVAS_BG = "#1B2B45"
BANNER_BG = "#0B1522"
NODE_IDLE = "#26395A"
NODE_BORDER = "#5F7FA8"
NODE_ACTIVE = "#D9AA52"
NODE_VISITED = "#1F6335"
NODE_SELECTED = "#A8D8F0"
EDGE_IDLE = "#5F7FA8"
EDGE_ACTIVE = "#A8D8F0"
ACCENT_BLUE = "#5F7FA8"
ACCENT_LIGHT_BLUE = "#A8D8F0"
GLASS_BORDER = "#5F7FA8"
CARD_BORDER = "#D5DEE8"
GLASS_HIGHLIGHT = "#8FA6C2"
CARD_HIGHLIGHT = "#FFFFFF"
BTN_BG = "#A8D8F0"
BTN_HOVER = "#8CC7E8"
BTN_PRESSED = "#74B6DA"
BTN_DISABLED = "#C9DCE6"
BTN_TEXT = "#1F2A37"
BTN_DISABLED_TEXT = "#4F5D6B"
VISIT_GREEN = "#1F6335"
RESET_RED = "#993C27"
TEXT_PRIMARY = "#F7F3EA"
TEXT_OFFWHITE = "#B8C7DB"
TEXT_DARK = "#1F2A37"
TEXT_MUTED = "#5B6675"
SLIDER_TRACK = "#D5DEE8"

UI_FONT = "Segoe UI"
LOG_FONT = "Consolas"
FONT_HEADING = (UI_FONT, 22, "bold")
FONT_SUBHEAD = (UI_FONT, 18, "bold")
FONT_BODY = (UI_FONT, 15)
FONT_BODY_BOLD = (UI_FONT, 15, "bold")
FONT_STATS = (UI_FONT, 14, "bold")
FONT_TABLE_HEADING = (UI_FONT, 14, "bold")
FONT_LOG = (LOG_FONT, 14)
FONT_NODE_VAL = (UI_FONT, 14, "bold")
FONT_NODE_META = (UI_FONT, 11, "bold")


@dataclass
class TraversalStep:
    """Single step in a binary tree traversal log."""

    number: int
    timestamp: str
    node_id: int
    label: str
    mode: str
    order_index: int
    detail: str


@dataclass
class NodeSummary:
    """Display summary for one node in the tree."""

    node_id: int
    label: str
    parent_label: str
    children_text: str
    depth: int
    visit_order: int | None = None


@dataclass
class TreeSimulationData:
    """Holds tree reference, traversal state, and log records."""

    tree: BinaryTree
    mode: str = TRAVERSAL_MODES[0]
    preset: str = PRESET_NAMES[0]
    planned_steps: list[tuple[int, str]] = field(default_factory=list)
    step_cursor: int = 0
    visited_ids: list[int] = field(default_factory=list)
    active_node_id: int | None = None
    selected_node_id: int | None = None
    logs: list[TraversalStep] = field(default_factory=list)
    summaries: dict[int, NodeSummary] = field(default_factory=dict)
