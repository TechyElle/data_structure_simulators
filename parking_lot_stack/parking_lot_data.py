"""State holders and constants for the parking lot stack."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from parking_lot_stack import Stack


LOT_CAPACITY = 10
ANIMATION_FRAMES = 15
FRAME_DELAY_MS = 16

BG_SAGE_DARK = "#2F3E34"
PANEL_BG = "#5C7362"
CARD_BG = "#F4F1EA"
TABLE_BG = "#FAF8F3"
CANVAS_BG = "#6E8574"
ROAD_BG = "#4A5D50"
SLOT_FILL = "#7E9684"
STREET_FILL = "#617868"
ACCENT_SAGE = "#9BB0A0"
ACCENT_WARM = "#D8C7A8"
GLASS_BORDER = "#8FA394"
CARD_BORDER = "#DCD6CA"
GLASS_HIGHLIGHT = "#B5C7B9"
CARD_HIGHLIGHT = "#FFFFFF"
BTN_BG = "#7A2835"
BTN_HOVER = "#651F2A"
BTN_PRESSED = "#4F1720"
BTN_DISABLED = "#B8969B"
BTN_TEXT = "#FAF8F3"
BTN_DISABLED_TEXT = "#F2ECEB"
ENTRY_GREEN = "#2E6F4E"
ENTRY_CANVAS = "#C8E6D0"
EXIT_RED = "#9E2A2B"
TEXT_PRIMARY = "#FAF8F3"
TEXT_OFFWHITE = "#EAE5DC"
TEXT_DARK = "#243028"
TEXT_MUTED = "#56685C"
TEXT_MUTED_LIGHT = "#DCE4DE"
SLOT_BORDER = "#9BB0A0"

CAR_PALETTE = (
    "#C96A52",
    "#D49A45",
    "#8C6D53",
    "#4B7F78",
    "#5E7FA3",
    "#C47B86",
    "#8E6C88",
    "#C7A951",
    "#B5633C",
    "#4F6D8A",
    "#7982A9",
    "#D4836A",
)

UI_FONT = "Segoe UI"
LOG_FONT = "Consolas"
FONT_HEADING = (UI_FONT, 20, "bold")
FONT_SUBHEAD = (UI_FONT, 16, "bold")
FONT_BODY = (UI_FONT, 14)
FONT_BODY_BOLD = (UI_FONT, 14, "bold")
FONT_LOG = (LOG_FONT, 14)
FONT_CAR_NUM = (UI_FONT, 16, "bold")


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
class ParkingLotData:
    """Holds the two stacks, counters, and log records."""

    lot: Stack
    street: Stack
    next_car_number: int = 1
    logs: list[LogRecord] = field(default_factory=list)
    car_stats: dict[int, CarStats] = field(default_factory=dict)
    total_entries: int = 0
    total_exits: int = 0
