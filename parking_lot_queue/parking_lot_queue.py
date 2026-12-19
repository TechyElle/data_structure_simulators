"""Execution engine, GUI, and animation for the parking lot queue."""

from __future__ import annotations

import csv
import ctypes
from datetime import datetime
import sys
import tkinter as tk
from tkinter import filedialog, ttk
import customtkinter as ctk

from parking_lot_queue_data import (
    ACCENT_BLUE,
    ACCENT_LIGHT_BLUE,
    ANIMATION_FRAMES,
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
    CAR_PALETTE,
    CAR_TEXT_PALETTE,
    CarStats,
    ENTRY_GREEN,
    EXIT_RED,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_CAR_NUM,
    FONT_LOG,
    FONT_SLOT,
    FONT_STATS,
    FONT_SUBHEAD,
    FONT_TABLE_HEADING,
    FRAME_DELAY_MS,
    GLASS_BORDER,
    GLASS_HIGHLIGHT,
    HEADER_BG,
    HEADER_SUBTEXT,
    HEADER_TEXT,
    LOT_CAPACITY,
    LogRecord,
    PANEL_BG,
    ParkingQueueData,
    ROAD_BG,
    ROAD_TEXT,
    SLIDER_TRACK,
    SLOT_BORDER,
    SLOT_FILL,
    STREET_FILL,
    TABLE_ALT,
    TABLE_BG,
    TABLE_HEADER,
    TEXT_DARK,
    TEXT_MUTED,
    TEXT_OFFWHITE,
    TEXT_PRIMARY,
    WINDOW_BG,
)


class Queue:
    """List-backed FIFO queue with a fixed capacity.

    enqueue and dequeue raise on misuse; the engine catches them.
    """

    def __init__(self, capacity: int = LOT_CAPACITY) -> None:
        if capacity <= 0:
            raise ValueError("Capacity must be positive.")
        self._items: list[int] = []
        self._capacity = capacity

    def enqueue(self, item: int) -> None:
        """Add an item to the rear of the queue."""
        if self.is_full():
            raise OverflowError("Queue is full.")
        self._items.append(item)

    def dequeue(self) -> int:
        """Remove and return the front item."""
        if self.is_empty():
            raise IndexError("Queue is empty.")
        return self._items.pop(0)

    def peek_front(self) -> int | None:
        """Return the front item without removing it, or None."""
        if self.is_empty():
            return None
        return self._items[0]

    def peek_rear(self) -> int | None:
        """Return the rear item without removing it, or None."""
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True when the queue has no items."""
        return len(self._items) == 0

    def is_full(self) -> bool:
        """Return True when the queue reached its capacity."""
        return len(self._items) >= self._capacity

    def size(self) -> int:
        """Return how many items are in the queue."""
        return len(self._items)

    def capacity(self) -> int:
        """Return the maximum number of items."""
        return self._capacity

    def items(self) -> tuple[int, ...]:
        """Return a front-to-rear snapshot of the queue."""
        return tuple(self._items)

    def clear(self) -> None:
        """Remove every item from the queue."""
        self._items.clear()


class ParkingQueueEngine:
    """Handles FIFO queue parking operations, logging, and moves."""

    def __init__(self) -> None:
        self.data = ParkingQueueData(
            lot=Queue(LOT_CAPACITY), street=Queue(LOT_CAPACITY)
        )

    def reset(self) -> None:
        """Clear both queues, logs, and car counters."""
        self.data.lot.clear()
        self.data.street.clear()
        self.data.next_car_number = 1
        self.data.logs.clear()
        self.data.car_stats.clear()
        self.data.total_entries = 0
        self.data.total_exits = 0

    def parked_cars(self) -> list[int]:
        """Return parked car numbers from front to rear."""
        return list(self.data.lot.items())

    def is_parked(self, car_num: int) -> bool:
        """Return True if the car is currently in the lot."""
        return car_num in self.data.lot.items()

    def _sync_parked_slots(self) -> None:
        """Update slot numbers after front cars leave and shift."""
        for idx, car_num in enumerate(self.data.lot.items()):
            stats = self.data.car_stats.get(car_num)
            if stats is not None:
                stats.status = "PARKED"
                stats.slot = idx + 1

    def _record_event(
        self, car_num: int, event: str, detail: str
    ) -> LogRecord:
        """Append a log row and update per-car and global counters."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        row = LogRecord(
            number=len(self.data.logs) + 1,
            timestamp=timestamp,
            car=car_num,
            event=event,
            detail=detail,
        )
        self.data.logs.append(row)
        stats = self.data.car_stats.get(car_num)
        if stats is None:
            stats = CarStats(car=car_num, status="PARKED", slot=None)
            self.data.car_stats[car_num] = stats
        if event == "ENTRY":
            self.data.total_entries += 1
            stats.entries += 1
            stats.status = "PARKED"
            stats.slot = self.data.lot.size()
        else:
            self.data.total_exits += 1
            stats.exits += 1
            stats.status = "DEPARTED"
            stats.slot = None
        return row

    def enter_car(self) -> tuple[bool, int | None, str]:
        """Enqueue the next numbered car at the rear if space exists."""
        try:
            if self.data.lot.is_full():
                msg = "Lot is full (10/10). Cannot accept another car."
                return False, None, msg
            car_num = self.data.next_car_number
            self.data.next_car_number += 1
            # enqueue new arrival at the rear of the lot queue
            self.data.lot.enqueue(car_num)
            self._record_event(
                car_num, "ENTRY", "lot.enqueue() (new arrival)"
            )
            slot_num = self.data.lot.size()
            return True, car_num, f"Car {car_num} parked in Slot {slot_num}."
        except OverflowError as err:
            return False, None, f"Parking error: {err}"
        except Exception as err:
            return False, None, f"Unexpected enter error: {err}"

    def plan_departure(
        self, target_car: int
    ) -> tuple[bool, list[tuple[str, int]], str]:
        """Build the ordered FIFO move list to depart target_car."""
        try:
            if not self.is_parked(target_car):
                return False, [], f"Car {target_car} is not in the lot."
            snapshot = list(self.data.lot.items())
            target_idx = snapshot.index(target_car)
            blockers = snapshot[:target_idx]
            steps: list[tuple[str, int]] = []
            for blocker in blockers:
                steps.append(("EXIT_STREET", blocker))
            steps.append(("EXIT_DEPART", target_car))
            for blocker in blockers:
                steps.append(("REENTER_LOT", blocker))
            if blockers:
                msg = (
                    f"Departing Car {target_car}: "
                    f"front cars {blockers} must exit first"
                )
            else:
                msg = (
                    f"Departing Car {target_car} from front: "
                    "remaining cars shift up"
                )
            return True, steps, msg
        except Exception as err:
            return False, [], f"Planning error: {err}"

    def execute_step(self, action: str, car_num: int) -> tuple[bool, str]:
        """Do one queue move and log its ENTRY or EXIT event."""
        try:
            if action == "EXIT_STREET":
                # front blocker exits lot and waits in street queue
                moved_car = self.data.lot.dequeue()
                self.data.street.enqueue(moved_car)
                self._record_event(
                    moved_car, "EXIT", "lot.dequeue() -> street.enqueue()"
                )
                self._sync_parked_slots()
            elif action == "EXIT_DEPART":
                # target car at front leaves permanently
                departed_car = self.data.lot.dequeue()
                self._record_event(departed_car, "EXIT", "Departed")
                self._sync_parked_slots()
            elif action == "REENTER_LOT":
                # waiting blocker re-enters at the rear of the lot
                returning_car = self.data.street.dequeue()
                self.data.lot.enqueue(returning_car)
                self._record_event(returning_car, "ENTRY", "Re-entry")
                self._sync_parked_slots()
            else:
                return False, f"Unknown departure step: {action}"
            return True, f"Car {car_num} moved."
        except (IndexError, OverflowError) as err:
            return False, f"Queue error during step: {err}"
        except Exception as err:
            return False, f"Unexpected step error: {err}"

    def depart_car_immediate(self, target_car: int) -> tuple[bool, str]:
        """Run full FIFO departure synchronously for headless tests."""
        try:
            if not self.is_parked(target_car):
                return False, f"Car {target_car} is not in the lot."
            while self.data.lot.peek_front() != target_car:
                blocker = self.data.lot.dequeue()
                self.data.street.enqueue(blocker)
                self._record_event(
                    blocker, "EXIT", "lot.dequeue() -> street.enqueue()"
                )
            departed = self.data.lot.dequeue()
            self._record_event(departed, "EXIT", "Departed")
            while not self.data.street.is_empty():
                returning = self.data.street.dequeue()
                self.data.lot.enqueue(returning)
                self._record_event(returning, "ENTRY", "Re-entry")
            self._sync_parked_slots()
            return True, f"Car {target_car} departed."
        except (IndexError, OverflowError) as err:
            return False, f"Queue error during departure: {err}"
        except Exception as err:
            return False, f"Unexpected departure error: {err}"


class ParkingQueueApp(ctk.CTk):
    """Projector-friendly GUI for the Case 2 queue parking lot."""

    def __init__(self) -> None:
        self._set_dpi_awareness()
        super().__init__()
        self.engine = ParkingQueueEngine()
        self.selected_car: int | None = None
        self.is_animating = False
        self.step_queue: list[tuple[str, int]] = []
        self.active_sprite: dict[str, object] | None = None
        self.car_hitboxes: list[tuple[int, float, float, float, float]] = []
        self.slot_rects: list[tuple[float, float, float, float]] = []
        self.street_rects: list[tuple[float, float, float, float]] = []
        self.gate_center: tuple[float, float] = (0.0, 0.0)
        self.road_y: float = 0.0
        self.canvas_width: float = 600.0
        self.canvas_height: float = 680.0

        ctk.set_appearance_mode("light")
        self.title("Case Study #2 - Parking Lot (FIFO Queue)")
        window_scaling = ctk.ScalingTracker.get_window_scaling(self)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        physical_width = max(
            1200, min(1600, int(screen_width * 0.94))
        )
        physical_height = max(
            680, min(900, int(screen_height * 0.90))
        )
        window_width = round(physical_width / window_scaling)
        window_height = round(physical_height / window_scaling)
        window_x = max(0, (screen_width - physical_width) // 2)
        window_y = max(0, (screen_height - physical_height) // 2)
        self.geometry(
            f"{window_width}x{window_height}+{window_x}+{window_y}"
        )
        self.minsize(
            round(1200 / window_scaling),
            round(680 / window_scaling),
        )
        self.configure(fg_color=WINDOW_BG)

        self._build_layout()
        self.bind("<Return>", lambda _evt: self.on_enter_car())
        self.bind("<Delete>", lambda _evt: self.on_depart_selected())
        self.bind("<Escape>", lambda _evt: self._deselect_car())
        self.refresh_all(
            "Ready. Press Enter or click [Enter Car] to begin."
        )

    def _set_dpi_awareness(self) -> None:
        """Enable per-monitor DPI handling before Tk creates window."""
        try:
            awareness = ctypes.c_int()
            result = ctypes.windll.shcore.GetProcessDpiAwareness(
                0, ctypes.byref(awareness)
            )
            if result != 0:
                raise OSError(
                    f"GetProcessDpiAwareness returned {result}."
                )
            if awareness.value != 2:
                result = ctypes.windll.shcore.SetProcessDpiAwareness(2)
                if result != 0:
                    raise OSError(
                        f"SetProcessDpiAwareness returned {result}."
                    )
        except (AttributeError, OSError):
            pass

    def _add_top_highlight(self, parent: ctk.CTkFrame, color: str) -> None:
        """Draw a subtle 1px highlight along a card's top edge."""
        try:
            line = ctk.CTkFrame(
                parent, height=1, fg_color=color, corner_radius=0
            )
            line.place(relx=0.04, y=1, relwidth=0.92)
        except tk.TclError as error:
            self._report_error("display error", "add top highlight", error)
        except Exception as error:
            self._report_error("unexpected error", "add top highlight", error)

    def _build_layout(self) -> None:
        try:
            self.grid_columnconfigure(0, weight=2, uniform="panels")
            self.grid_columnconfigure(1, weight=3, uniform="panels")
            self.grid_rowconfigure(0, weight=1)

            left = ctk.CTkFrame(
                self, fg_color=PANEL_BG, corner_radius=20,
                border_width=1, border_color=GLASS_BORDER,
            )
            left.grid(row=0, column=0, sticky="nsew", padx=(14, 7), pady=14)
            left.grid_propagate(False)
            left.grid_rowconfigure(0, weight=1)
            left.grid_columnconfigure(0, weight=1)

            self.canvas = tk.Canvas(left, bg=CANVAS_BG, highlightthickness=0)
            self.canvas.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
            self.canvas.bind("<Configure>", self._on_canvas_resize)
            self.canvas.bind("<Button-1>", self._on_canvas_click)

            right = ctk.CTkFrame(
                self, fg_color=PANEL_BG, corner_radius=20,
                border_width=1, border_color=GLASS_BORDER,
            )
            right.grid(row=0, column=1, sticky="nsew", padx=(7, 14), pady=14)
            right.grid_propagate(False)
            right.grid_columnconfigure(0, weight=1)
            right.grid_rowconfigure(3, weight=1)
            right.grid_rowconfigure(4, weight=1)

            self._build_header(right)
            self._build_controls(right)
            self._build_counters(right)
            self._build_tables(right)
        except tk.TclError as error:
            self._report_error("display error", "build layout", error)
        except Exception as error:
            self._report_error("unexpected error", "build layout", error)

    def _build_header(self, parent: ctk.CTkFrame) -> None:
        try:
            hdr = ctk.CTkFrame(
                parent, width=640, height=98, fg_color=HEADER_BG,
                corner_radius=18,
                border_width=1, border_color=ACCENT_BLUE,
            )
            hdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(8, 4))
            hdr.grid_propagate(False)
            self._add_top_highlight(hdr, GLASS_HIGHLIGHT)
            ctk.CTkLabel(
                hdr, text="QUEUE PARKING LOT (FIFO)",
                font=FONT_SUBHEAD, text_color=HEADER_TEXT,
            ).pack(anchor="w", padx=12, pady=(6, 0))
            self.status_var = tk.StringVar(value="")
            self.status_label = ctk.CTkLabel(
                hdr, textvariable=self.status_var, font=FONT_BODY,
                text_color=HEADER_SUBTEXT, anchor="w", wraplength=520,
                width=560, height=44,
            )
            self.status_label.pack(anchor="w", padx=12, pady=(0, 6))
        except tk.TclError as error:
            self._report_error("display error", "build header", error)
        except Exception as error:
            self._report_error("unexpected error", "build header", error)

    def _build_controls(self, parent: ctk.CTkFrame) -> None:
        try:
            ctrl = ctk.CTkFrame(
                parent, width=640, height=92, fg_color=CARD_BG,
                corner_radius=18,
                border_width=1, border_color=CARD_BORDER,
            )
            ctrl.grid(row=1, column=0, sticky="ew", padx=8, pady=4)
            ctrl.grid_propagate(False)
            self._add_top_highlight(ctrl, CARD_HIGHLIGHT)
            for col_idx in range(5):
                ctrl.grid_columnconfigure(col_idx, weight=1)

            btn_style = {
                "font": FONT_BODY_BOLD,
                "fg_color": BTN_BG,
                "hover_color": BTN_HOVER,
                "text_color": BTN_TEXT,
                "text_color_disabled": BTN_DISABLED_TEXT,
                "corner_radius": 16,
                "border_width": 1,
                "border_color": BTN_PRESSED,
                "width": 110,
                "height": 32,
            }

            self.enter_btn = ctk.CTkButton(
                ctrl, text="Enter Car", command=self.on_enter_car,
                **btn_style,
            )
            self.enter_btn.grid(
                row=0, column=0, padx=(6, 2), pady=(4, 3), sticky="ew"
            )

            self.fill_btn = ctk.CTkButton(
                ctrl, text="Fill Lot", command=self.on_fill_lot, **btn_style
            )
            self.fill_btn.grid(
                row=0, column=1, padx=2, pady=(4, 3), sticky="ew"
            )

            self.depart_btn = ctk.CTkButton(
                ctrl, text="Depart Selected",
                command=self.on_depart_selected, **btn_style,
            )
            self.depart_btn.grid(
                row=0, column=2, padx=2, pady=(4, 3), sticky="ew"
            )

            self.reset_btn = ctk.CTkButton(
                ctrl, text="Reset", command=self.on_reset, **btn_style
            )
            self.reset_btn.grid(
                row=0, column=3, padx=2, pady=(4, 3), sticky="ew"
            )

            self.export_btn = ctk.CTkButton(
                ctrl, text="Export Log",
                command=self.on_export_log, **btn_style,
            )
            self.export_btn.grid(
                row=0, column=4, padx=(2, 6), pady=(4, 3), sticky="ew"
            )

            for button in (
                self.enter_btn, self.fill_btn, self.depart_btn,
                self.reset_btn, self.export_btn,
            ):
                button.bind(
                    "<ButtonPress-1>",
                    lambda _event, target=button: self._set_button_color(
                        target, BTN_PRESSED
                    ),
                    add="+",
                )
                button.bind(
                    "<ButtonRelease-1>",
                    lambda _event, target=button: self._set_button_color(
                        target, BTN_BG
                    ),
                    add="+",
                )
                button.bind(
                    "<Leave>",
                    lambda _event, target=button: self._set_button_color(
                        target, BTN_BG
                    ),
                    add="+",
                )

            row2 = ctk.CTkFrame(ctrl, fg_color="transparent")
            row2.grid(
                row=1, column=0, columnspan=5, sticky="ew",
                padx=8, pady=(0, 6),
            )
            row2.grid_columnconfigure(3, weight=1)

            ctk.CTkLabel(
                row2, text="Car #:", font=FONT_BODY_BOLD,
                text_color=TEXT_DARK,
            ).grid(row=0, column=0, padx=(4, 6))

            self.car_var = tk.StringVar(value="None")
            self.car_menu = ctk.CTkOptionMenu(
                row2, variable=self.car_var, values=["None"], font=FONT_BODY,
                width=110, height=30,
                fg_color=TABLE_BG, button_color=BTN_BG,
                button_hover_color=BTN_HOVER, text_color=TEXT_DARK,
                dropdown_fg_color=TABLE_BG,
                dropdown_hover_color=BTN_HOVER,
                dropdown_text_color=TEXT_DARK, corner_radius=12,
                command=self._on_dropdown_select,
            )
            self.car_menu.grid(row=0, column=1, sticky="w", padx=(0, 8))

            self.speed_label_var = tk.StringVar(value="Speed: 1.0x")
            ctk.CTkLabel(
                row2, textvariable=self.speed_label_var,
                font=FONT_BODY_BOLD, text_color=TEXT_DARK,
                width=110, height=30, anchor="w",
            ).grid(row=0, column=2, padx=(4, 4))

            self.speed_slider = ctk.CTkSlider(
                row2, from_=0.5, to=3.0, number_of_steps=10,
                fg_color=SLIDER_TRACK, progress_color=BTN_PRESSED,
                button_color=BTN_BG, button_hover_color=BTN_HOVER,
                border_color=ACCENT_BLUE, border_width=1,
                command=self._on_speed_change,
            )
            self.speed_slider.set(1.0)
            self.speed_slider.grid(row=0, column=3, sticky="ew", padx=4)
        except tk.TclError as error:
            self._report_error("display error", "build controls", error)
        except Exception as error:
            self._report_error("unexpected error", "build controls", error)

    def _set_button_color(
        self, button: ctk.CTkButton, color: str
    ) -> None:
        try:
            if color == BTN_BG and button.cget("state") == "disabled":
                return
            button.configure(fg_color=color)
        except tk.TclError as error:
            self._report_error("display error", "set button color", error)
        except Exception as error:
            self._report_error("unexpected error", "set button color", error)

    def _build_counters(self, parent: ctk.CTkFrame) -> None:
        try:
            bar = ctk.CTkFrame(
                parent, width=640, height=82, fg_color=CARD_BG,
                corner_radius=18,
                border_width=1, border_color=CARD_BORDER,
            )
            bar.grid(row=2, column=0, sticky="ew", padx=8, pady=4)
            bar.grid_propagate(False)
            self._add_top_highlight(bar, CARD_HIGHLIGHT)
            self.counter_var = tk.StringVar(value="")
            self.queue_var = tk.StringVar(value="")
            ctk.CTkLabel(
                bar, textvariable=self.counter_var,
                font=FONT_STATS, text_color=TEXT_DARK,
                width=620, height=36, anchor="w", wraplength=600,
            ).pack(anchor="w", padx=10, pady=(4, 0))
            ctk.CTkLabel(
                bar, textvariable=self.queue_var,
                font=FONT_STATS, text_color=TEXT_MUTED,
                width=620, height=36, anchor="w", wraplength=600,
            ).pack(anchor="w", padx=10, pady=(0, 4))
        except tk.TclError as error:
            self._report_error("display error", "build counters", error)
        except Exception as error:
            self._report_error("unexpected error", "build counters", error)

    def _make_tree(
        self,
        parent: ctk.CTkFrame,
        row: int,
        title: str,
        cols: tuple[str, ...],
        headers: tuple[str, ...],
        widths: tuple[int, ...],
        empty_text: str,
    ) -> tuple[ttk.Treeview, ctk.CTkLabel]:
        frame = ctk.CTkFrame(
            parent, fg_color=CARD_BG, corner_radius=18,
            border_width=1, border_color=CARD_BORDER,
        )
        frame.grid(row=row, column=0, sticky="nsew", padx=8, pady=4)
        frame.grid_propagate(False)
        self._add_top_highlight(frame, CARD_HIGHLIGHT)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=0, minsize=22)
        ctk.CTkLabel(
            frame, text=title, font=FONT_SUBHEAD, text_color=TEXT_DARK
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(4, 2))
        tree = ttk.Treeview(
            frame, columns=cols, show="headings", style="Glass.Treeview"
        )
        for col_id, head, width in zip(cols, headers, widths):
            tree.heading(col_id, text=head)
            tree.column(
                col_id, width=width, anchor="w",
                stretch=(col_id == cols[-1]),
            )
        scroll = ttk.Scrollbar(
            frame, orient="vertical", command=tree.yview,
            style="Glass.Vertical.TScrollbar",
        )
        tree.configure(yscrollcommand=scroll.set)
        tree.grid(row=1, column=0, sticky="nsew", padx=(8, 0), pady=(0, 6))
        scroll.grid(row=1, column=1, sticky="ns", padx=(0, 8), pady=(0, 6))
        empty_label = ctk.CTkLabel(
            frame, text=empty_text, font=FONT_BODY, text_color=TEXT_MUTED,
            fg_color=TABLE_BG, corner_radius=8, width=180, height=32,
            anchor="center",
        )
        empty_label.place(relx=0.5, rely=0.72, anchor="center")
        return tree, empty_label

    def _build_tables(self, parent: ctk.CTkFrame) -> None:
        try:
            style = ttk.Style()
            style.theme_use("clam")
            style.configure(
                "Glass.Treeview", background=TABLE_BG, foreground=TEXT_DARK,
                fieldbackground=TABLE_BG, rowheight=24, font=FONT_LOG,
                borderwidth=0, relief="flat",
            )
            style.map(
                "Glass.Treeview",
                background=[("selected", BTN_BG)],
                foreground=[("selected", BTN_TEXT)],
            )
            style.configure(
                "Glass.Treeview.Heading", background=TABLE_HEADER,
                foreground=TEXT_PRIMARY, font=FONT_TABLE_HEADING,
                borderwidth=0, relief="flat", padding=(8, 4),
            )
            style.map(
                "Glass.Treeview.Heading",
                background=[("active", PANEL_BG)],
                foreground=[("active", TEXT_PRIMARY)],
            )
            style.configure(
                "Glass.Vertical.TScrollbar", troughcolor=TABLE_BG,
                background=GLASS_HIGHLIGHT, bordercolor=CARD_BG,
                lightcolor=GLASS_HIGHLIGHT, darkcolor=GLASS_HIGHLIGHT,
                arrowsize=14, width=14,
            )
            style.map(
                "Glass.Vertical.TScrollbar",
                background=[("active", TABLE_HEADER)],
            )
            self.log_tree, self.log_empty_label = self._make_tree(
                parent, 3, "Live Movement Log",
                ("no", "time", "car", "event", "detail"),
                ("No.", "Time", "Car", "Event", "Detail"),
                (55, 110, 80, 78, 350),
                "No events yet",
            )
            self.log_tree.tag_configure("ENTRY", foreground=ENTRY_GREEN)
            self.log_tree.tag_configure("EXIT", foreground=EXIT_RED)
            self.log_tree.tag_configure("row_even", background=TABLE_BG)
            self.log_tree.tag_configure("row_odd", background=TABLE_ALT)
            self.sum_tree, self.sum_empty_label = self._make_tree(
                parent, 4, "Per-Car Summary",
                ("car", "status", "entries", "exits"),
                ("Car", "Status", "Entries", "Exits"),
                (95, 210, 90, 90),
                "No cars yet",
            )
            self.sum_tree.tag_configure("row_even", background=TABLE_BG)
            self.sum_tree.tag_configure("row_odd", background=TABLE_ALT)
        except tk.TclError as error:
            self._report_error("display error", "build tables", error)
        except Exception as error:
            self._report_error("unexpected error", "build tables", error)

    def _on_speed_change(self, value: float) -> None:
        try:
            self.speed_label_var.set(f"Speed: {value:.1f}x")
        except tk.TclError as error:
            self._report_error("display error", "on speed change", error)
        except Exception as error:
            self._report_error("unexpected error", "on speed change", error)

    def _on_dropdown_select(self, choice: str) -> None:
        try:
            if self.is_animating or choice == "None":
                return
            try:
                car_num = int(choice.replace("Car ", ""))
                self.selected_car = car_num
                self.status_var.set(
                    f"Selected Car {car_num} for departure."
                )
                self._draw_scene()
            except ValueError:
                self.selected_car = None
        except tk.TclError as error:
            self._report_error("display error", "on dropdown select", error)
        except Exception as error:
            self._report_error("unexpected error", "on dropdown select", error)

    def _deselect_car(self) -> None:
        try:
            if self.is_animating:
                return
            self.selected_car = None
            self.car_var.set("None")
            self.status_var.set("Selection cleared.")
            self._draw_scene()
        except tk.TclError as error:
            self._report_error("display error", "deselect car", error)
        except Exception as error:
            self._report_error("unexpected error", "deselect car", error)

    def _report_error(self, kind: str, where: str, error: Exception) -> None:
        """Show an error in the status bar instead of crashing."""
        try:
            print(f"{kind} in {where}: {error}")
            self.status_var.set(f"{kind.capitalize()} ({where}): {error}")
        except Exception:
            print(f"{kind} in {where}: {error}")

    def _set_controls_enabled(self, enabled: bool) -> None:
        try:
            state = "normal" if enabled else "disabled"
            btn_fg = BTN_BG if enabled else BTN_DISABLED
            for widget in (
                self.enter_btn, self.fill_btn, self.depart_btn,
                self.reset_btn,
            ):
                widget.configure(state=state, fg_color=btn_fg)
            self.car_menu.configure(state=state)
        except tk.TclError as error:
            self._report_error("display error", "set controls enabled", error)
        except Exception as error:
            self._report_error("unexpected error", "set controls", error)

    def _on_canvas_resize(self, event: tk.Event) -> None:
        try:
            self.canvas_width = max(float(event.width), 320.0)
            self.canvas_height = max(float(event.height), 320.0)
            self._draw_scene()
        except tk.TclError as error:
            self._report_error("display error", "on canvas resize", error)
        except Exception as error:
            self._report_error("unexpected error", "on canvas resize", error)

    def _on_canvas_click(self, event: tk.Event) -> None:
        try:
            if self.is_animating:
                return
            for car_num, left, top, right, bottom in self.car_hitboxes:
                if left <= event.x <= right and top <= event.y <= bottom:
                    self.selected_car = car_num
                    self.car_var.set(f"Car {car_num}")
                    self.status_var.set(
                        f"Selected Car {car_num} for departure."
                    )
                    self._draw_scene()
                    return
        except tk.TclError as error:
            self._report_error("display error", "on canvas click", error)
        except Exception as error:
            self._report_error("unexpected error", "on canvas click", error)

    def _compute_layout(self) -> None:
        try:
            width = self.canvas_width
            height = self.canvas_height
            self.road_y = height - max(94.0, height * 0.15)
            top_pad = max(80.0, height * 0.12)
            lane_bottom = self.road_y - max(36.0, height * 0.065)
            slot_h = (lane_bottom - top_pad) / LOT_CAPACITY

            gutter = max(88.0, width * 0.20)
            gap = max(18.0, width * 0.04)
            lane_width = (width - gutter * 2.0 - gap) / 2.0
            lot_l = gutter
            lot_r = lot_l + lane_width
            st_l = lot_r + gap
            st_r = st_l + lane_width
            self.road_y = max(self.road_y, lane_bottom + 28.0)
            self.slot_rects = []
            self.street_rects = []
            # place S1 by the road and S10 at the top
            for idx in range(LOT_CAPACITY):
                bot = lane_bottom - idx * slot_h
                top = bot - slot_h
                self.slot_rects.append((lot_l, top, lot_r, bot))
                self.street_rects.append((st_l, top, st_r, bot))
            self.gate_center = ((lot_l + lot_r) / 2.0, lane_bottom)
        except tk.TclError as error:
            self._report_error("display error", "compute layout", error)
        except Exception as error:
            self._report_error("unexpected error", "compute layout", error)

    def _slot_center(
        self, rects: list[tuple[float, float, float, float]], queue_idx: int
    ) -> tuple[float, float]:
        try:
            left, top, right, bottom = rects[queue_idx]
            return ((left + right) / 2.0, (top + bottom) / 2.0)
        except Exception as error:
            self._report_error("unexpected error", "slot center", error)
            return (0.0, 0.0)

    def _draw_rounded_rect(
        self,
        left: float,
        top: float,
        right: float,
        bottom: float,
        radius: float,
        **kwargs: object,
    ) -> int:
        """Draw a rounded rectangle on the canvas using a polygon."""
        try:
            rad = min(radius, (right - left) / 2.0, (bottom - top) / 2.0)
            points = (
                left + rad, top,
                right - rad, top,
                right, top,
                right, top + rad,
                right, bottom - rad,
                right, bottom,
                right - rad, bottom,
                left + rad, bottom,
                left, bottom,
                left, bottom - rad,
                left, top + rad,
                left, top,
            )
            return self.canvas.create_polygon(
                points, smooth=True, splinesteps=12, **kwargs
            )
        except Exception as error:
            self._report_error("unexpected error", "draw rounded rect", error)
            return 0

    def _draw_car_sprite(
        self, car_num: int, cx: float, cy: float,
        car_w: float, car_h: float, selected: bool = False,
        sprite_tag: str = "car_sprite",
    ) -> tuple[float, float, float, float]:
        try:
            left, top = cx - car_w / 2.0, cy - car_h / 2.0
            right, bottom = cx + car_w / 2.0, cy + car_h / 2.0
            wheel_h = max(4.0, car_h * 0.22)
            color = CAR_PALETTE[(car_num - 1) % len(CAR_PALETTE)]
            text_color = CAR_TEXT_PALETTE[
                (car_num - 1) % len(CAR_TEXT_PALETTE)
            ]
            sprite_tags = (sprite_tag, "car_sprite", f"car_{car_num}")

            wheel_w = max(4.0, car_w * 0.08)
            for wx, wy in (
                (left + car_w * 0.14, top - wheel_h * 0.35),
                (right - car_w * 0.14 - wheel_w, top - wheel_h * 0.35),
                (left + car_w * 0.14, bottom - wheel_h * 0.65),
                (right - car_w * 0.14 - wheel_w, bottom - wheel_h * 0.65),
            ):
                self.canvas.create_rectangle(
                    wx, wy, wx + wheel_w, wy + wheel_h,
                    fill=TEXT_DARK, outline="", tags=sprite_tags,
                )

            self._draw_rounded_rect(
                left, top, right, bottom, 8.0, fill=color,
                outline=ACCENT_LIGHT_BLUE if selected else TEXT_OFFWHITE,
                width=3 if selected else 1, tags=sprite_tags,
            )
            self.canvas.create_line(
                left + 6.0, top + 1.5, right - 6.0, top + 1.5,
                fill=TEXT_PRIMARY, width=1, tags=sprite_tags,
            )
            self.canvas.create_text(
                cx, cy, text=str(car_num), fill=text_color,
                font=FONT_CAR_NUM, tags=sprite_tags,
            )
            wheel_pad = wheel_h * 0.35
            return (left, top - wheel_pad, right, bottom + wheel_pad)
        except Exception as error:
            self._report_error("unexpected error", "draw car sprite", error)
            return (0.0, 0.0, 0.0, 0.0)

    def _draw_queue_arrows(
        self,
        rects: list[tuple[float, float, float, float]],
        queue_size: int,
        side: str,
    ) -> None:
        try:
            if queue_size <= 0:
                return
            front_l, front_t, front_r, front_b = rects[0]
            rear_l, rear_t, rear_r, rear_b = rects[queue_size - 1]
            if side == "left":
                front_x, rear_x = front_l - 4, rear_l - 4
                anchor = "e"
                both_lbl = "F / R ->"
                front_lbl = "FRONT ->"
                rear_lbl = "REAR ->"
            else:
                front_x, rear_x = front_r + 4, rear_r + 4
                anchor = "w"
                both_lbl = "<- F / R"
                front_lbl = "<- FRONT"
                rear_lbl = "<- REAR"

            if queue_size == 1:
                self.canvas.create_text(
                    front_x, (front_t + front_b) / 2.0, text=both_lbl,
                    fill=ACCENT_LIGHT_BLUE, font=FONT_STATS,
                    anchor=anchor, tags=("layout_label",),
                )
            else:
                self.canvas.create_text(
                    front_x, (front_t + front_b) / 2.0, text=front_lbl,
                    fill=ACCENT_LIGHT_BLUE, font=FONT_STATS,
                    anchor=anchor, tags=("layout_label",),
                )
                self.canvas.create_text(
                    rear_x, (rear_t + rear_b) / 2.0, text=rear_lbl,
                    fill=ACCENT_LIGHT_BLUE, font=FONT_STATS,
                    anchor=anchor, tags=("layout_label",),
                )
        except tk.TclError as error:
            self._report_error("display error", "draw queue arrows", error)
        except Exception as error:
            self._report_error("unexpected error", "draw queue arrows", error)

    def _draw_scene(self) -> None:
        try:
            self.canvas.delete("all")
            self._compute_layout()
            width, height = self.canvas_width, self.canvas_height
            road_mid = (self.road_y + height) / 2.0

            self.canvas.create_rectangle(
                0, self.road_y, width, height, fill=ROAD_BG, outline=""
            )
            self.canvas.create_line(
                0, road_mid, width, road_mid,
                fill=ROAD_TEXT, dash=(16, 12), width=2,
            )

            lot_l, _, lot_r, lot_b = self.slot_rects[0]
            lot_t = self.slot_rects[-1][1]

            self.canvas.create_text(
                width / 2.0, lot_t * 0.5,
                text="PARKING LOT (FIFO QUEUE)\nSTREET (holding)",
                fill=TEXT_PRIMARY,
                font=FONT_BODY_BOLD, tags=("layout_label",),
            )

            for idx, (left, top, right, bot) in enumerate(self.slot_rects):
                self._draw_rounded_rect(
                    left + 1, top + 2, right - 1, bot - 2, 8.0,
                    fill=SLOT_FILL, outline=SLOT_BORDER, width=1,
                )
                self.canvas.create_line(
                    left + 8, top + 3, right - 8, top + 3,
                    fill=GLASS_HIGHLIGHT, width=1,
                )
                self.canvas.create_text(
                    left + 8, (top + bot) / 2.0, text=f"S{idx + 1}",
                    fill=TEXT_PRIMARY, font=FONT_SLOT, anchor="w",
                    tags=("layout_label",),
                )
            for idx, (left, top, right, bot) in enumerate(
                self.street_rects
            ):
                self._draw_rounded_rect(
                    left + 1, top + 2, right - 1, bot - 2, 8.0,
                    fill=STREET_FILL, outline=GLASS_BORDER, dash=(4, 4),
                )
                self.canvas.create_line(
                    left + 8, top + 3, right - 8, top + 3,
                    fill=GLASS_HIGHLIGHT, width=1,
                )
                self.canvas.create_text(
                    left + 8, (top + bot) / 2.0,
                    text=f"ST{idx + 1}", fill=TEXT_PRIMARY,
                    font=FONT_SLOT, anchor="w",
                    tags=("layout_label",),
                )

            self.canvas.create_line(
                lot_l, lot_t, lot_r, lot_t, fill=ACCENT_LIGHT_BLUE, width=4
            )
            self.canvas.create_line(
                lot_l, lot_t, lot_l, lot_b, fill=ACCENT_BLUE, width=3
            )
            self.canvas.create_line(
                lot_r, lot_t, lot_r, lot_b, fill=ACCENT_BLUE, width=3
            )
            self.canvas.create_text(
                self.gate_center[0], height - 24,
                text="ENTRANCE / EXIT", fill=ROAD_TEXT,
                font=FONT_BODY_BOLD, tags=("layout_label",),
            )

            slot_w = lot_r - lot_l
            car_w = slot_w * 0.34
            car_h = (self.slot_rects[0][3] - self.slot_rects[0][1]) * 0.72
            moving_car = (
                self.active_sprite["car"] if self.active_sprite else None
            )

            self.car_hitboxes = []
            lot_items = self.engine.data.lot.items()
            for idx, car_num in enumerate(lot_items):
                if car_num == moving_car:
                    continue
                cx, cy = self._slot_center(self.slot_rects, idx)
                box = self._draw_car_sprite(
                    car_num, cx + slot_w * 0.16, cy, car_w, car_h,
                    selected=(car_num == self.selected_car),
                )
                self.car_hitboxes.append((car_num, *box))

            street_items = self.engine.data.street.items()
            for idx, car_num in enumerate(street_items):
                if car_num == moving_car:
                    continue
                cx, cy = self._slot_center(self.street_rects, idx)
                self._draw_car_sprite(car_num, cx, cy, car_w, car_h)

            self._draw_queue_arrows(
                self.slot_rects, len(lot_items), "left"
            )
            self._draw_queue_arrows(
                self.street_rects, len(street_items), "right"
            )

            if self.active_sprite is not None:
                self._draw_car_sprite(
                    int(self.active_sprite["car"]),
                    float(self.active_sprite["x"]),
                    float(self.active_sprite["y"]),
                    car_w, car_h,
                    selected=(
                        self.active_sprite["car"] == self.selected_car
                    ),
                    sprite_tag="active_sprite",
                )
        except tk.TclError as error:
            self._report_error("display error", "draw scene", error)
        except Exception as error:
            self._report_error("unexpected error", "draw scene", error)

    def _refresh_counters_and_tables(self) -> None:
        try:
            data = self.engine.data
            parked = data.lot.size()
            free = data.lot.capacity() - parked
            front_car = data.lot.peek_front()
            rear_car = data.lot.peek_rear()
            front_text = (
                f"Car {front_car}" if front_car is not None else "None"
            )
            rear_text = f"Car {rear_car}" if rear_car is not None else "None"

            self.counter_var.set(
                f"Entries: {data.total_entries}  |  Exits: {data.total_exits}"
                f"  |  Parked: {parked}  |  Free: {free}"
            )
            self.queue_var.set(
                f"Front: {front_text} | Rear: {rear_text} | "
                f"Size: {parked}/{data.lot.capacity()} | "
                f"isFull={data.lot.is_full()} | isEmpty={data.lot.is_empty()}"
            )

            parked_labels = [
                f"Car {num}" for num in self.engine.parked_cars()
            ]
            self.car_menu.configure(values=parked_labels or ["None"])
            if self.selected_car in self.engine.parked_cars():
                self.car_var.set(f"Car {self.selected_car}")
            else:
                self.selected_car = None
                self.car_var.set("None")

            existing = len(self.log_tree.get_children())
            for row in data.logs[existing:]:
                item_id = self.log_tree.insert(
                    "", "end",
                    values=(
                        row.number, row.timestamp, f"Car {row.car}",
                        row.event, row.detail,
                    ),
                    tags=(
                        row.event,
                        "row_even" if row.number % 2 else "row_odd",
                    ),
                )
                self.log_tree.see(item_id)
            if self.log_tree.get_children():
                self.log_empty_label.place_forget()
            else:
                self.log_empty_label.place(
                    relx=0.5, rely=0.72, anchor="center"
                )

            for item_id in self.sum_tree.get_children():
                self.sum_tree.delete(item_id)
            for row_index, car_num in enumerate(
                sorted(data.car_stats.keys())
            ):
                stats = data.car_stats[car_num]
                status_str = (
                    f"PARKED slot {stats.slot}"
                    if stats.status == "PARKED"
                    else "DEPARTED"
                )
                self.sum_tree.insert(
                    "", "end",
                    values=(
                        f"Car {car_num}", status_str,
                        stats.entries, stats.exits,
                    ),
                    tags=(
                        "row_even" if row_index % 2 == 0 else "row_odd",
                    ),
                )
            if self.sum_tree.get_children():
                self.sum_empty_label.place_forget()
            else:
                self.sum_empty_label.place(
                    relx=0.5, rely=0.72, anchor="center"
                )
        except tk.TclError as error:
            self._report_error("display error", "refresh tables", error)
        except Exception as error:
            self._report_error(
                "unexpected error", "refresh tables", error
            )

    def refresh_all(self, status_msg: str | None = None) -> None:
        """Redraw canvas, counters, and tables."""
        try:
            if status_msg is not None:
                self.status_var.set(status_msg)
            self._refresh_counters_and_tables()
            self._draw_scene()
        except tk.TclError as error:
            self._report_error("display error", "refresh all", error)
        except Exception as error:
            self._report_error("unexpected error", "refresh all", error)

    def on_enter_car(self) -> None:
        """Handle Enter Car button or Return key."""
        try:
            if self.is_animating:
                return
            success, car_num, msg = self.engine.enter_car()
            if not success or car_num is None:
                self.refresh_all(msg)
                return
            self.is_animating = True
            self._set_controls_enabled(False)
            self.refresh_all(msg)
            target_idx = self.engine.data.lot.size() - 1
            gate_x, _gate_y = self.gate_center
            slot_x, slot_y = self._slot_center(self.slot_rects, target_idx)
            lot_w = self.slot_rects[0][2] - self.slot_rects[0][0]
            road_mid = (self.road_y + self.canvas_height) / 2.0
            waypoints = [(gate_x, road_mid), (slot_x + lot_w * 0.16, slot_y)]
            self._animate_sprite(car_num, waypoints, self._finish_animation)
        except tk.TclError as error:
            self._report_error("display error", "on enter car", error)
        except Exception as error:
            self._report_error("unexpected error", "on enter car", error)

    def on_fill_lot(self) -> None:
        """Fill the remaining lot slots in one go."""
        try:
            if self.is_animating:
                return
            if self.engine.data.lot.is_full():
                self.status_var.set("Lot is already full (10/10).")
                return
            while not self.engine.data.lot.is_full():
                ok, _car, msg = self.engine.enter_car()
                if not ok:
                    self.refresh_all(msg)
                    return
            self.refresh_all("Filled parking lot to 10/10.")
        except tk.TclError as error:
            self._report_error("display error", "fill lot", error)
        except Exception as error:
            self._report_error("unexpected error", "fill lot", error)

    def on_depart_selected(self) -> None:
        """Start animated FIFO departure for the selected car."""
        try:
            if self.is_animating:
                return
            if self.selected_car is None:
                self.status_var.set("Select a parked car first.")
                return
            ok, steps, msg = self.engine.plan_departure(self.selected_car)
            if not ok:
                self.status_var.set(msg)
                return
            self.is_animating = True
            self._set_controls_enabled(False)
            self.status_var.set(msg)
            self.step_queue = steps
            self._run_next_step()
        except tk.TclError as error:
            self._report_error("display error", "on depart selected", error)
        except Exception as error:
            self._report_error("unexpected error", "on depart selected", error)

    def _run_next_step(self) -> None:
        """Run the next queued departure move with its animation."""
        try:
            if not self.step_queue:
                self._finish_animation()
                return
            action, car_num = self.step_queue.pop(0)
            self._compute_layout()
            lot_w = self.slot_rects[0][2] - self.slot_rects[0][0]
            road_mid = (self.road_y + self.canvas_height) / 2.0
            lot_size = self.engine.data.lot.size()
            street_size = self.engine.data.street.size()
            gate_x = self.gate_center[0]
            if action == "REENTER_LOT":
                # front of street queue moves to rear of lot queue
                start = self._slot_center(self.street_rects, 0)
                end = self._slot_center(self.slot_rects, lot_size)
                waypoints = [
                    start, (start[0], road_mid), (gate_x, road_mid),
                    (end[0] + lot_w * 0.16, end[1]),
                ]
                message = f"Car {car_num} re-entering lot at rear."
            else:
                # front of lot queue exits through the gate
                start = self._slot_center(self.slot_rects, 0)
                first = (start[0] + lot_w * 0.16, start[1])
                if action == "EXIT_STREET":
                    end = self._slot_center(self.street_rects, street_size)
                    waypoints = [
                        first, (gate_x, road_mid), (end[0], road_mid), end,
                    ]
                    message = f"Front Car {car_num} moving to street."
                else:
                    waypoints = [
                        first, (gate_x, road_mid), (-60.0, road_mid)
                    ]
                    message = f"Target Car {car_num} departing permanently."
            ok, result = self.engine.execute_step(action, car_num)
            if not ok:
                self.step_queue.clear()
                self._finish_animation()
                self.status_var.set(result)
                return
            self.refresh_all(message)
            self._animate_sprite(car_num, waypoints, self._run_next_step)
        except tk.TclError as error:
            self._report_error("display error", "next step", error)
        except Exception as error:
            self._report_error("unexpected error", "next step", error)

    def _animate_sprite(
        self, car_num: int, waypoints: list[tuple[float, float]],
        on_done: object,
    ) -> None:
        """Slide one car sprite along the given waypoints."""
        try:
            speed = max(0.5, float(self.speed_slider.get()))
            frames = max(4, int(round(ANIMATION_FRAMES / speed)))
            points: list[tuple[float, float]] = []
            for seg_idx in range(len(waypoints) - 1):
                start_x, start_y = waypoints[seg_idx]
                end_x, end_y = waypoints[seg_idx + 1]
                for step_idx in range(1, frames + 1):
                    ratio = step_idx / frames
                    points.append((
                        start_x + (end_x - start_x) * ratio,
                        start_y + (end_y - start_y) * ratio,
                    ))

            def tick(frame_idx: int) -> None:
                try:
                    if frame_idx >= len(points):
                        self.active_sprite = None
                        self._draw_scene()
                        on_done()
                        return
                    pos_x, pos_y = points[frame_idx]
                    previous_sprite = self.active_sprite
                    self.active_sprite = {
                        "car": car_num, "x": pos_x, "y": pos_y
                    }
                    if previous_sprite is None:
                        self._draw_scene()
                    else:
                        delta_x = pos_x - float(previous_sprite["x"])
                        delta_y = pos_y - float(previous_sprite["y"])
                        self.canvas.move(
                            "active_sprite", delta_x, delta_y
                        )
                    self.after(FRAME_DELAY_MS, lambda: tick(frame_idx + 1))
                except tk.TclError as error:
                    self._report_error("display error", "animation", error)
                except Exception as error:
                    self._report_error(
                        "unexpected error", "animation", error
                    )

            tick(0)
        except Exception as error:
            self._report_error("unexpected error", "animate sprite", error)

    def _finish_animation(self) -> None:
        try:
            self.active_sprite = None
            self.is_animating = False
            self._set_controls_enabled(True)
            self.refresh_all("Ready.")
        except tk.TclError as error:
            self._report_error("display error", "finish animation", error)
        except Exception as error:
            self._report_error("unexpected error", "finish animation", error)

    def on_reset(self) -> None:
        """Reset all queues, tables, and canvas."""
        try:
            if self.is_animating:
                return
            self.engine.reset()
            self.selected_car = None
            for item_id in self.log_tree.get_children():
                self.log_tree.delete(item_id)
            self.refresh_all("Lot reset. Ready for Car 1.")
        except tk.TclError as error:
            self._report_error("display error", "on reset", error)
        except Exception as error:
            self._report_error("unexpected error", "on reset", error)

    def on_export_log(self) -> None:
        """Save the movement log to a CSV file."""
        try:
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                title="Export Parking Log",
            )
            if not path:
                return
            with open(path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["No.", "Time", "Car", "Event", "Detail"])
                for row in self.engine.data.logs:
                    writer.writerow([
                        row.number, row.timestamp, row.car,
                        row.event, row.detail,
                    ])
            self.status_var.set(f"Exported log to {path}")
        except OSError as err:
            self.status_var.set(f"Export failed: {err}")
        except Exception as err:
            self.status_var.set(f"Unexpected export error: {err}")


class ParkingQueueSelfTest:
    """Headless checks for the FIFO queue and departure rules."""

    def run(self) -> None:
        """Assert every parking scenario; raise on mismatch."""
        engine = ParkingQueueEngine()
        assert engine.data.lot.capacity() == LOT_CAPACITY
        assert engine.data.lot.is_empty()

        # case a: fill 1-10, depart Car 1 (front shifts up, no re-entry)
        for _idx in range(10):
            ok, _car, _msg = engine.enter_car()
            assert ok
        assert engine.data.lot.is_full()
        ok, _msg = engine.depart_car_immediate(1)
        assert ok
        assert engine.data.total_exits == 1
        assert engine.data.total_entries == 10
        assert engine.parked_cars() == [2, 3, 4, 5, 6, 7, 8, 9, 10]
        assert engine.data.car_stats[1].entries == 1
        assert engine.data.car_stats[1].exits == 1
        assert engine.data.car_stats[2].slot == 1
        for num in range(2, 11):
            assert engine.data.car_stats[num].entries == 1
            assert engine.data.car_stats[num].exits == 0

        # case b: fill 1-10, depart Car 4 (1, 2, 3 exit and re-enter)
        engine.reset()
        for _idx in range(10):
            engine.enter_car()
        ok, _msg = engine.depart_car_immediate(4)
        assert ok
        assert engine.data.total_exits == 4
        assert engine.data.total_entries == 13
        assert engine.parked_cars() == [5, 6, 7, 8, 9, 10, 1, 2, 3]
        for num in range(1, 4):
            assert engine.data.car_stats[num].entries == 2
            assert engine.data.car_stats[num].exits == 1
        assert engine.data.car_stats[4].entries == 1
        assert engine.data.car_stats[4].exits == 1
        assert engine.data.car_stats[5].slot == 1

        # case c: 11th car on full lot rejected, no log row added
        engine.reset()
        for _idx in range(10):
            engine.enter_car()
        log_len_before = len(engine.data.logs)
        ok, car_num, _msg = engine.enter_car()
        assert not ok and car_num is None
        assert len(engine.data.logs) == log_len_before
        assert engine.parked_cars() == list(range(1, 11))

        # case d: departing non-parked car rejected
        ok, _msg = engine.depart_car_immediate(99)
        assert not ok

        # case e: after departure, next new car gets next unused number
        ok, _msg = engine.depart_car_immediate(1)
        assert ok
        ok, new_car, _msg = engine.enter_car()
        assert ok and new_car == 11
        assert engine.parked_cars() == [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
        print("All --selftest assertions passed.")


if __name__ == "__main__":
    try:
        if "--selftest" in sys.argv:
            ParkingQueueSelfTest().run()
        else:
            app = ParkingQueueApp()
            app.mainloop()
    except AssertionError as err:
        print(f"Selftest failed: {err}")
        sys.exit(1)
    except tk.TclError as err:
        print(f"GUI could not start (display unavailable): {err}")
        sys.exit(1)
    except Exception as err:
        print(f"Application error: {err}")
        sys.exit(1)
