"""State holders and constants for the parking lot queue."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from parking_lot_queue import Queue


LOT_CAPACITY = 10
ANIMATION_FRAMES = 15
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
ROAD_BG = "#0B1522"
SLOT_FILL = "#26395A"
STREET_FILL = "#26395A"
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
ENTRY_GREEN = "#1F6335"
ROAD_TEXT = "#A8D8F0"
EXIT_RED = "#993C27"
TEXT_PRIMARY = "#F7F3EA"
TEXT_OFFWHITE = "#B8C7DB"
TEXT_DARK = "#1F2A37"
TEXT_MUTED = "#5B6675"
SLIDER_TRACK = "#D5DEE8"
SLOT_BORDER = "#5F7FA8"

CAR_PALETTE = (
    "#D9AA52",
    "#D77B45",
    "#E37354",
    "#E06B84",
    "#E27391",
    "#D86CA5",
    "#795496",
    "#A986C8",
    "#D18AD0",
    "#D496AE",
    "#B68AC8",
    "#ED925E",
)

CAR_TEXT_PALETTE = (
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#F7F3EA",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
    "#1F2A37",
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
FONT_CAR_NUM = (UI_FONT, 14, "bold")
FONT_SLOT = (UI_FONT, 14, "bold")


@dataclass
class LogRecord:
    """Single ENTRY or EXIT event row."""

    number: int
    timestamp: str
    car: int
    event: str
    detail: str


@dataclass
class CarStats:
    """Per-car parking status and movement counters."""

    car: int
    status: str
    slot: int | None
    entries: int = 0
    exits: int = 0


@dataclass
class ParkingQueueData:
    """Holds the two queues, counters, and log records."""

    lot: Queue
    street: Queue
    next_car_number: int = 1
    logs: list[LogRecord] = field(default_factory=list)
    car_stats: dict[int, CarStats] = field(default_factory=dict)
    total_entries: int = 0
    total_exits: int = 0
