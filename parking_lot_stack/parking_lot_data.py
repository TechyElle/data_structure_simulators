"""State holders and constants for the parking lot stack."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from parking_lot_stack import Stack


LOT_CAPACITY = 10
ANIMATION_FRAMES = 15
FRAME_DELAY_MS = 16

BG_DARK = "#18181B"
PANEL_BG = "#222226"
CARD_BG = "#2A2A30"
CANVAS_BG = "#1E1E22"
ROAD_BG = "#121215"
PUP_MAROON = "#800000"
PUP_GOLD = "#D4AF37"
ENTRY_GREEN = "#2ECC71"
EXIT_RED = "#E74C3C"
TEXT_PRIMARY = "#F4F4F5"
TEXT_MUTED = "#A1A1AA"
SLOT_BORDER = "#52525B"

CAR_PALETTE = (
    "#3B82F6",
    "#10B981",
    "#F59E0B",
    "#EC4899",
    "#8B5CF6",
    "#06B6D4",
    "#EF4444",
    "#84CC16",
    "#F97316",
    "#14B8A6",
    "#6366F1",
    "#EAB308",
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
