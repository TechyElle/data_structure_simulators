"""State holders and constants for the Towers of Hanoi simulator."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from towers_of_hanoi import PegStack


MIN_DISKS = 3
MAX_DISKS = 8
DEFAULT_DISKS = 4
PEG_NAMES = ("A", "B", "C")
PEG_ROLES = {
    "A": "SOURCE",
    "B": "AUXILIARY",
    "C": "DESTINATION",
}
ANIMATION_FRAMES = 10
FRAME_DELAY_MS = 16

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
BASE_BG = "#0B1522"
PEG_FILL = "#26395A"
PEG_BORDER = "#5F7FA8"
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
MOVE_GREEN = "#1F6335"
UNDO_RED = "#993C27"
TEXT_PRIMARY = "#F7F3EA"
TEXT_OFFWHITE = "#B8C7DB"
TEXT_DARK = "#1F2A37"
TEXT_MUTED = "#5B6675"
SLIDER_TRACK = "#D5DEE8"

DISK_PALETTE = (
    "#D9AA52",
    "#D77B45",
    "#E37354",
    "#E06B84",
    "#D86CA5",
    "#A986C8",
    "#795496",
    "#6B9AC4",
)

DISK_TEXT_PALETTE = (
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#F7F3EA",
    "#1F2A37",
)

UI_FONT = "Segoe UI"
LOG_FONT = "Consolas"
FONT_HEADING = (UI_FONT, 22, "bold")
FONT_SUBHEAD = (UI_FONT, 18, "bold")
FONT_BODY = (UI_FONT, 15)
FONT_BODY_BOLD = (UI_FONT, 15, "bold")
FONT_STATS = (UI_FONT, 14, "bold")
FONT_TABLE_HEADING = (UI_FONT, 14, "bold")
FONT_LOG = (LOG_FONT, 14)
FONT_DISK_NUM = (UI_FONT, 13, "bold")
FONT_PEG_LABEL = (UI_FONT, 14, "bold")


@dataclass
class MoveRecord:
    """Single disk transfer or undo event row."""

    number: int
    timestamp: str
    disk: int
    source: str
    target: str
    mode: str
    detail: str


@dataclass
class DiskStats:
    """Per-disk peg location and movement counters."""

    disk: int
    peg: str
    moves: int = 0
    optimal_moves: int = 0


@dataclass
class HanoiData:
    """Holds the three peg stacks, counters, and move logs."""

    pegs: dict[str, PegStack]
    disk_count: int = DEFAULT_DISKS
    move_count: int = 0
    optimal_total: int = (1 << DEFAULT_DISKS) - 1
    logs: list[MoveRecord] = field(default_factory=list)
    disk_stats: dict[int, DiskStats] = field(default_factory=dict)
    move_history: list[tuple[int, str, str]] = field(default_factory=list)
