"""Execution engine, GUI, and animation for Towers of Hanoi."""

from __future__ import annotations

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

from hanoi_data import (
    ACCENT_BLUE,
    ACCENT_LIGHT_BLUE,
    ANIMATION_FRAMES,
    BASE_BG,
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
    DEFAULT_DISKS,
    DISK_PALETTE,
    DISK_TEXT_PALETTE,
    DiskStats,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_DISK_NUM,
    FONT_LOG,
    FONT_PEG_LABEL,
    FONT_STATS,
    FONT_SUBHEAD,
    FONT_TABLE_HEADING,
    FRAME_DELAY_MS,
    GLASS_BORDER,
    GLASS_HIGHLIGHT,
    HEADER_BG,
    HEADER_SUBTEXT,
    HEADER_TEXT,
    HanoiData,
    MAX_DISKS,
    MIN_DISKS,
    MOVE_GREEN,
    MoveRecord,
    PANEL_BG,
    PEG_BORDER,
    PEG_FILL,
    PEG_NAMES,
    PEG_ROLES,
    SLIDER_TRACK,
    TABLE_ALT,
    TABLE_BG,
    TABLE_HEADER,
    TEXT_DARK,
    TEXT_MUTED,
    TEXT_OFFWHITE,
    TEXT_PRIMARY,
    UNDO_RED,
    WINDOW_BG,
)

BASE_APP_CLASS = ctk.CTk if ctk is not None else object


class PegStack:
    """List-backed LIFO stack enforcing Towers of Hanoi order.

    push and pop raise on misuse; the engine catches those errors.
    """

    def __init__(self, peg_name: str, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("Capacity must be positive.")
        self._peg_name = peg_name
        self._items: list[int] = []
        self._capacity = capacity

    def push(self, disk: int) -> None:
        """Place a smaller disk on top of the peg stack."""
        if self.is_full():
            raise OverflowError(f"Peg {self._peg_name} is full.")
        top_disk = self.peek()
        if top_disk is not None and disk > top_disk:
            raise ValueError(
                f"Cannot place Disk {disk} on smaller Disk {top_disk}."
            )
        self._items.append(disk)

    def pop(self) -> int:
        """Remove and return the top disk from this peg."""
        if self.is_empty():
            raise IndexError(f"Peg {self._peg_name} is empty.")
        return self._items.pop()

    def peek(self) -> int | None:
        """Return the top disk without removing it, or None."""
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True when the peg holds no disks."""
        return len(self._items) == 0

    def is_full(self) -> bool:
        """Return True when the peg reached its capacity."""
        return len(self._items) >= self._capacity

    def size(self) -> int:
        """Return how many disks are currently on the peg."""
        return len(self._items)

    def capacity(self) -> int:
        """Return the maximum number of disks for this peg."""
        return self._capacity

    def items(self) -> tuple[int, ...]:
        """Return a bottom-to-top snapshot of disks on the peg."""
        return tuple(self._items)

    def clear(self) -> None:
        """Remove all disks from the peg."""
        self._items.clear()


class HanoiEngine:
    """Handles peg stacks, move validation, solver, and logging."""

    def __init__(self, disk_count: int = DEFAULT_DISKS) -> None:
        self.data = HanoiData(pegs={})
        self.reset(disk_count)

    def reset(self, disk_count: int | None = None) -> tuple[bool, str]:
        """Reset all three pegs, counters, and move history."""
        try:
            count = (
                self.data.disk_count if disk_count is None else disk_count
            )
            if count < MIN_DISKS or count > MAX_DISKS:
                msg = (
                    f"Disk count must be between {MIN_DISKS} and "
                    f"{MAX_DISKS}."
                )
                return False, msg

            pegs = {
                name: PegStack(name, count) for name in PEG_NAMES
            }
            # stack disks largest-first so Disk 1 sits on top
            for disk in range(count, 0, -1):
                pegs["A"].push(disk)

            disk_stats: dict[int, DiskStats] = {}
            for disk in range(1, count + 1):
                optimal_for_disk = 1 << (count - disk)
                disk_stats[disk] = DiskStats(
                    disk=disk,
                    peg="A",
                    moves=0,
                    optimal_moves=optimal_for_disk,
                )

            self.data = HanoiData(
                pegs=pegs,
                disk_count=count,
                move_count=0,
                optimal_total=(1 << count) - 1,
                logs=[],
                disk_stats=disk_stats,
                move_history=[],
            )
            return True, (
                f"Reset puzzle with {count} disks on Peg A. "
                f"Optimal moves: {self.data.optimal_total}."
            )
        except (ValueError, OverflowError) as error:
            return False, f"Reset error: {error}"
        except Exception as error:
            return False, f"Unexpected reset error: {error}"

    def peg_items(self, peg_name: str) -> list[int]:
        """Return disks on a peg from bottom to top."""
        try:
            return list(self.data.pegs[peg_name].items())
        except KeyError:
            return []
        except Exception:
            return []

    def is_solved(self) -> bool:
        """Return True when every disk is stacked on Peg C."""
        try:
            expected = tuple(range(self.data.disk_count, 0, -1))
            return self.data.pegs["C"].items() == expected
        except (KeyError, AttributeError):
            return False
        except Exception:
            return False

    def can_move(self, source: str, target: str) -> tuple[bool, str]:
        """Check whether moving the top disk between pegs is legal."""
        try:
            if source not in self.data.pegs or target not in self.data.pegs:
                return False, "Invalid peg selection."
            if source == target:
                return False, "Source and destination pegs must differ."
            source_peg = self.data.pegs[source]
            target_peg = self.data.pegs[target]
            if source_peg.is_empty():
                return False, f"Peg {source} has no disks to move."
            moving_disk = source_peg.peek()
            target_top = target_peg.peek()
            if moving_disk is None:
                return False, f"Peg {source} has no disks to move."
            if target_top is not None and moving_disk > target_top:
                return False, (
                    f"Illegal move: Disk {moving_disk} cannot go on "
                    f"smaller Disk {target_top}."
                )
            return True, f"Move Disk {moving_disk} from {source} to {target}."
        except Exception as error:
            return False, f"Validation error: {error}"

    def _record_event(
        self,
        disk: int,
        source: str,
        target: str,
        mode: str,
        detail: str,
    ) -> MoveRecord:
        """Append a move record to the live log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        record = MoveRecord(
            number=len(self.data.logs) + 1,
            timestamp=timestamp,
            disk=disk,
            source=source,
            target=target,
            mode=mode,
            detail=detail,
        )
        self.data.logs.append(record)
        return record

    def move_disk(
        self, source: str, target: str, mode: str = "manual"
    ) -> tuple[bool, int | None, str]:
        """Pop the top disk from source and push it onto target."""
        try:
            allowed, check_msg = self.can_move(source, target)
            if not allowed:
                return False, None, check_msg

            # pop from source stack and push onto destination stack
            moved_disk = self.data.pegs[source].pop()
            self.data.pegs[target].push(moved_disk)

            self.data.move_count += 1
            self.data.move_history.append((moved_disk, source, target))
            stats = self.data.disk_stats[moved_disk]
            stats.peg = target
            stats.moves += 1

            detail = f"{source}.pop() -> {target}.push() ({mode})"
            self._record_event(moved_disk, source, target, "MOVE", detail)

            if self.is_solved():
                return True, moved_disk, (
                    f"Solved in {self.data.move_count} moves "
                    f"(optimal: {self.data.optimal_total})!"
                )
            return True, moved_disk, (
                f"Moved Disk {moved_disk}: Peg {source} -> Peg {target}."
            )
        except (KeyError, IndexError, ValueError, OverflowError) as error:
            return False, None, f"Move error: {error}"
        except Exception as error:
            return False, None, f"Unexpected move error: {error}"

    def undo_last_move(
        self,
    ) -> tuple[bool, tuple[int, str, str] | None, str]:
        """Reverse the most recent disk move on the peg stacks."""
        try:
            if not self.data.move_history:
                return False, None, "No moves to undo."
            disk, prev_source, prev_target = self.data.move_history.pop()
            # pop from the peg where the disk landed and restore it
            restored_disk = self.data.pegs[prev_target].pop()
            if restored_disk != disk:
                self.data.pegs[prev_target].push(restored_disk)
                self.data.move_history.append(
                    (disk, prev_source, prev_target)
                )
                return False, None, "Undo mismatch with peg top."
            self.data.pegs[prev_source].push(restored_disk)

            self.data.move_count = max(0, self.data.move_count - 1)
            stats = self.data.disk_stats[disk]
            stats.peg = prev_source
            stats.moves = max(0, stats.moves - 1)

            detail = f"{prev_target}.pop() -> {prev_source}.push() (undo)"
            self._record_event(
                disk, prev_target, prev_source, "UNDO", detail
            )
            return True, (disk, prev_target, prev_source), (
                f"Undid move: Disk {disk} returned "
                f"Peg {prev_target} -> Peg {prev_source}."
            )
        except (KeyError, IndexError, ValueError, OverflowError) as error:
            return False, None, f"Undo error: {error}"
        except Exception as error:
            return False, None, f"Unexpected undo error: {error}"

    def _third_peg(self, first_peg: str, second_peg: str) -> str:
        """Return the remaining auxiliary peg name."""
        for peg_name in PEG_NAMES:
            if peg_name != first_peg and peg_name != second_peg:
                return peg_name
        raise ValueError("Could not determine auxiliary peg.")

    def _solve_recursive(
        self,
        disk_limit: int,
        goal_peg: str,
        disk_positions: dict[int, str],
        planned_moves: list[tuple[int, str, str]],
    ) -> None:
        """Append optimal moves to bring disks 1..disk_limit to goal."""
        if disk_limit <= 0:
            return
        current_peg = disk_positions[disk_limit]
        if current_peg == goal_peg:
            # largest disk in this subproblem is already in place
            self._solve_recursive(
                disk_limit - 1, goal_peg, disk_positions, planned_moves
            )
            return

        aux_peg = self._third_peg(current_peg, goal_peg)
        # clear smaller disks onto the auxiliary peg first
        self._solve_recursive(
            disk_limit - 1, aux_peg, disk_positions, planned_moves
        )
        planned_moves.append((disk_limit, current_peg, goal_peg))
        disk_positions[disk_limit] = goal_peg
        # move smaller disks on top of the newly placed disk
        self._solve_recursive(
            disk_limit - 1, goal_peg, disk_positions, planned_moves
        )

    def plan_optimal_moves(
        self, target_peg: str = "C"
    ) -> tuple[bool, list[tuple[int, str, str]], str]:
        """Compute shortest legal move sequence from current state."""
        try:
            if target_peg not in self.data.pegs:
                return False, [], f"Unknown target peg: {target_peg}"
            if self.is_solved() and target_peg == "C":
                return True, [], "Puzzle is already solved."

            disk_positions: dict[int, str] = {}
            for peg_name in PEG_NAMES:
                for disk in self.data.pegs[peg_name].items():
                    disk_positions[disk] = peg_name

            planned_moves: list[tuple[int, str, str]] = []
            self._solve_recursive(
                self.data.disk_count,
                target_peg,
                disk_positions,
                planned_moves,
            )
            return True, planned_moves, (
                f"Planned {len(planned_moves)} optimal move(s) to "
                f"Peg {target_peg}."
            )
        except (KeyError, ValueError) as error:
            return False, [], f"Solver planning error: {error}"
        except Exception as error:
            return False, [], f"Unexpected solver error: {error}"

    def next_optimal_move(
        self, target_peg: str = "C"
    ) -> tuple[bool, tuple[int, str, str] | None, str]:
        """Return the single next optimal move toward target_peg."""
        try:
            ok, moves, msg = self.plan_optimal_moves(target_peg)
            if not ok:
                return False, None, msg
            if not moves:
                return False, None, "Puzzle is already solved."
            return True, moves[0], msg
        except Exception as error:
            return False, None, f"Unexpected step error: {error}"

    def solve_immediate(self, target_peg: str = "C") -> tuple[bool, str]:
        """Execute the full optimal move plan synchronously."""
        try:
            ok, moves, msg = self.plan_optimal_moves(target_peg)
            if not ok:
                return False, msg
            for _disk, source, target in moves:
                moved, _moved_disk, move_msg = self.move_disk(
                    source, target, mode="auto"
                )
                if not moved:
                    return False, move_msg
            return True, (
                f"Solved in {self.data.move_count} moves "
                f"(optimal: {self.data.optimal_total})."
            )
        except Exception as error:
            return False, f"Unexpected solve error: {error}"


class HanoiApp(BASE_APP_CLASS):
    """Projector-friendly GUI for the Case 5 Towers of Hanoi."""

    def __init__(self) -> None:
        if ctk is None:
            raise ImportError(
                "customtkinter is required to launch the GUI. "
                "Install it with: python -m pip install customtkinter"
            )
        self._set_dpi_awareness()
        super().__init__()
        self.engine = HanoiEngine(DEFAULT_DISKS)
        self.selected_peg: str | None = None
        self.is_animating = False
        self.is_auto_solving = False
        self.pause_requested = False
        self.step_queue: list[tuple[int, str, str, str]] = []
        self.active_sprite: dict[str, object] | None = None
        self.peg_hitboxes: dict[str, tuple[float, float, float, float]] = {}
        self.peg_centers: dict[str, float] = {}
        self.base_top_y: float = 0.0
        self.rod_top_y: float = 0.0
        self.disk_height: float = 28.0
        self.canvas_width: float = 600.0
        self.canvas_height: float = 680.0

        ctk.set_appearance_mode("light")
        self.title("Case Study #5 - Towers of Hanoi (Stack)")
        window_scaling = ctk.ScalingTracker.get_window_scaling(self)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        physical_width = max(1200, min(1600, int(screen_width * 0.94)))
        physical_height = max(680, min(900, int(screen_height * 0.90)))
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
        self.bind("<space>", lambda _evt: self.on_step_move())
        self.bind("<Escape>", lambda _evt: self._on_escape())
        self.bind("a", lambda _evt: self._handle_peg_action("A"))
        self.bind("A", lambda _evt: self._handle_peg_action("A"))
        self.bind("1", lambda _evt: self._handle_peg_action("A"))
        self.bind("b", lambda _evt: self._handle_peg_action("B"))
        self.bind("B", lambda _evt: self._handle_peg_action("B"))
        self.bind("2", lambda _evt: self._handle_peg_action("B"))
        self.bind("c", lambda _evt: self._handle_peg_action("C"))
        self.bind("C", lambda _evt: self._handle_peg_action("C"))
        self.bind("3", lambda _evt: self._handle_peg_action("C"))
        self.refresh_all(
            "Ready. Click pegs (or press A/B/C) to move, or click "
            "[Auto Solve]."
        )

    def _set_dpi_awareness(self) -> None:
        """Enable per-monitor DPI handling on Windows when available."""
        try:
            awareness = ctypes.c_int()
            result = ctypes.windll.shcore.GetProcessDpiAwareness(
                0, ctypes.byref(awareness)
            )
            if result == 0 and awareness.value != 2:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError, OSError):
            # skip safely on non-Windows platforms or restricted hosts
            return
        except Exception:
            return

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
            header_card = ctk.CTkFrame(
                parent,
                fg_color=HEADER_BG,
                corner_radius=18,
                border_width=1,
                border_color=ACCENT_BLUE,
            )
            header_card.grid(
                row=0, column=0, sticky="ew", padx=12, pady=(8, 4)
            )
            self._add_top_highlight(header_card, GLASS_HIGHLIGHT)
            ctk.CTkLabel(
                header_card,
                text="TOWERS OF HANOI (STACK)",
                font=FONT_SUBHEAD,
                text_color=HEADER_TEXT,
            ).pack(anchor="w", padx=12, pady=(6, 0))
            self.status_var = tk.StringVar(value="")
            self.status_label = ctk.CTkLabel(
                header_card,
                textvariable=self.status_var,
                font=FONT_BODY,
                text_color=HEADER_SUBTEXT,
                anchor="w",
                wraplength=560,
            )
            self.status_label.pack(fill="x", padx=12, pady=(0, 6))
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
                "width": 108,
                "height": 32,
            }

            self.solve_btn = ctk.CTkButton(
                controls,
                text="Auto Solve",
                command=self.on_auto_solve,
                **btn_style,
            )
            self.solve_btn.grid(
                row=0, column=0, padx=(6, 2), pady=(4, 3), sticky="ew"
            )

            self.step_btn = ctk.CTkButton(
                controls,
                text="Step Move",
                command=self.on_step_move,
                **btn_style,
            )
            self.step_btn.grid(
                row=0, column=1, padx=2, pady=(4, 3), sticky="ew"
            )

            self.undo_btn = ctk.CTkButton(
                controls,
                text="Undo",
                command=self.on_undo_move,
                **btn_style,
            )
            self.undo_btn.grid(
                row=0, column=2, padx=2, pady=(4, 3), sticky="ew"
            )

            self.reset_btn = ctk.CTkButton(
                controls,
                text="Reset",
                command=self.on_reset,
                **btn_style,
            )
            self.reset_btn.grid(
                row=0, column=3, padx=2, pady=(4, 3), sticky="ew"
            )

            self.export_btn = ctk.CTkButton(
                controls,
                text="Export Log",
                command=self.on_export_log,
                **btn_style,
            )
            self.export_btn.grid(
                row=0, column=4, padx=(2, 6), pady=(4, 3), sticky="ew"
            )

            for button in (
                self.solve_btn,
                self.step_btn,
                self.undo_btn,
                self.reset_btn,
                self.export_btn,
            ):
                button.bind(
                    "<ButtonPress-1>",
                    lambda _evt, target=button: self._set_button_color(
                        target, BTN_PRESSED
                    ),
                    add="+",
                )
                button.bind(
                    "<ButtonRelease-1>",
                    lambda _evt, target=button: self._set_button_color(
                        target, BTN_BG
                    ),
                    add="+",
                )
                button.bind(
                    "<Leave>",
                    lambda _evt, target=button: self._set_button_color(
                        target, BTN_BG
                    ),
                    add="+",
                )

            second_row = ctk.CTkFrame(controls, fg_color="transparent")
            second_row.grid(
                row=1,
                column=0,
                columnspan=5,
                sticky="ew",
                padx=8,
                pady=(0, 6),
            )
            second_row.grid_columnconfigure(3, weight=1)

            ctk.CTkLabel(
                second_row,
                text="Disks:",
                font=FONT_BODY_BOLD,
                text_color=TEXT_DARK,
            ).grid(row=0, column=0, padx=(4, 6))

            disk_choices = [
                f"{count} Disks"
                for count in range(MIN_DISKS, MAX_DISKS + 1)
            ]
            self.disk_var = tk.StringVar(value=f"{DEFAULT_DISKS} Disks")
            self.disk_menu = ctk.CTkOptionMenu(
                second_row,
                variable=self.disk_var,
                values=disk_choices,
                font=FONT_BODY,
                width=116,
                height=30,
                fg_color=TABLE_BG,
                button_color=BTN_BG,
                button_hover_color=BTN_HOVER,
                text_color=TEXT_DARK,
                dropdown_fg_color=TABLE_BG,
                dropdown_hover_color=BTN_HOVER,
                dropdown_text_color=TEXT_DARK,
                corner_radius=12,
                command=self._on_disk_count_change,
            )
            self.disk_menu.grid(row=0, column=1, sticky="w", padx=(0, 8))

            self.speed_label_var = tk.StringVar(value="Speed: 1.5x")
            ctk.CTkLabel(
                second_row,
                textvariable=self.speed_label_var,
                font=FONT_BODY_BOLD,
                text_color=TEXT_DARK,
            ).grid(row=0, column=2, padx=(4, 4))

            self.speed_slider = ctk.CTkSlider(
                second_row,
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
            self.stack_var = tk.StringVar(value="")
            ctk.CTkLabel(
                counter_bar,
                textvariable=self.counter_var,
                font=FONT_STATS,
                text_color=TEXT_DARK,
            ).pack(anchor="w", padx=10, pady=(4, 0))
            ctk.CTkLabel(
                counter_bar,
                textvariable=self.stack_var,
                font=FONT_STATS,
                text_color=TEXT_MUTED,
            ).pack(anchor="w", padx=10, pady=(0, 4))
        except tk.TclError as error:
            self._report_error("display error", "build counters", error)
        except Exception as error:
            self._report_error("unexpected error", "build counters", error)

    def _make_tree(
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
            tree.heading(col_id, text=head_text)
            tree.column(
                col_id,
                width=col_width,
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
                rowheight=24,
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
            style.map(
                "Glass.Vertical.TScrollbar",
                background=[("active", TABLE_HEADER)],
            )

            self.log_tree, self.log_empty_label = self._make_tree(
                parent,
                3,
                "Live Move Log",
                ("no", "time", "disk", "move", "detail"),
                ("No.", "Time", "Disk", "Move", "Detail"),
                (55, 105, 76, 86, 320),
                "No moves yet",
            )
            self.log_tree.tag_configure("MOVE", foreground=MOVE_GREEN)
            self.log_tree.tag_configure("UNDO", foreground=UNDO_RED)
            self.log_tree.tag_configure("row_even", background=TABLE_BG)
            self.log_tree.tag_configure("row_odd", background=TABLE_ALT)

            self.sum_tree, self.sum_empty_label = self._make_tree(
                parent,
                4,
                "Per-Disk Summary",
                ("disk", "peg", "moves", "optimal"),
                ("Disk", "Current Peg", "Moves", "Optimal (2^(n-k))"),
                (95, 175, 95, 150),
                "No disks",
            )
            self.sum_tree.tag_configure("row_even", background=TABLE_BG)
            self.sum_tree.tag_configure("row_odd", background=TABLE_ALT)
        except tk.TclError as error:
            self._report_error("display error", "build tables", error)
        except Exception as error:
            self._report_error("unexpected error", "build tables", error)

    def _report_error(self, kind: str, where: str, error: Exception) -> None:
        """Show an error in the status bar instead of crashing."""
        try:
            print(f"{kind} in {where}: {error}")
            self.status_var.set(f"{kind.capitalize()} ({where}): {error}")
        except Exception:
            print(f"{kind} in {where}: {error}")

    def _set_controls_enabled(
        self, enabled: bool, keep_pause_active: bool = False
    ) -> None:
        try:
            state = "normal" if enabled else "disabled"
            btn_fg = BTN_BG if enabled else BTN_DISABLED
            for widget in (
                self.step_btn,
                self.undo_btn,
                self.reset_btn,
            ):
                widget.configure(state=state, fg_color=btn_fg)
            self.disk_menu.configure(state=state)
            if keep_pause_active:
                self.solve_btn.configure(
                    text="Pause", state="normal", fg_color=BTN_BG
                )
            else:
                self.solve_btn.configure(
                    text="Auto Solve", state=state, fg_color=btn_fg
                )
        except tk.TclError as error:
            self._report_error("display error", "set controls", error)
        except Exception as error:
            self._report_error("unexpected error", "set controls", error)

    def _on_speed_change(self, value: float) -> None:
        try:
            self.speed_label_var.set(f"Speed: {value:.1f}x")
        except tk.TclError as error:
            self._report_error("display error", "speed change", error)
        except Exception as error:
            self._report_error("unexpected error", "speed change", error)

    def _on_disk_count_change(self, choice: str) -> None:
        try:
            if self.is_animating or self.is_auto_solving:
                return
            parsed = int(choice.split()[0])
            ok, msg = self.engine.reset(parsed)
            if not ok:
                self.status_var.set(msg)
                return
            self.selected_peg = None
            self._clear_log_tree()
            self.refresh_all(msg)
        except ValueError as error:
            self._report_error("input error", "disk count", error)
        except tk.TclError as error:
            self._report_error("display error", "disk count", error)
        except Exception as error:
            self._report_error("unexpected error", "disk count", error)

    def _on_escape(self) -> None:
        try:
            if self.is_auto_solving:
                self.pause_requested = True
                self.status_var.set("Pausing after current move...")
                return
            if self.is_animating:
                return
            self.selected_peg = None
            self.status_var.set("Peg selection cleared.")
            self._draw_scene()
        except tk.TclError as error:
            self._report_error("display error", "escape action", error)
        except Exception as error:
            self._report_error("unexpected error", "escape action", error)

    def _on_canvas_resize(self, event: tk.Event) -> None:
        try:
            self.canvas_width = max(float(event.width), 340.0)
            self.canvas_height = max(float(event.height), 340.0)
            self._draw_scene()
        except tk.TclError as error:
            self._report_error("display error", "canvas resize", error)
        except Exception as error:
            self._report_error("unexpected error", "canvas resize", error)

    def _on_canvas_click(self, event: tk.Event) -> None:
        try:
            if self.is_animating or self.is_auto_solving:
                return
            for peg_name, box in self.peg_hitboxes.items():
                left, top, right, bottom = box
                if left <= event.x <= right and top <= event.y <= bottom:
                    self._handle_peg_action(peg_name)
                    return
        except tk.TclError as error:
            self._report_error("display error", "canvas click", error)
        except Exception as error:
            self._report_error("unexpected error", "canvas click", error)

    def _handle_peg_action(self, peg_name: str) -> None:
        """Select a source peg or execute a manual move to target."""
        try:
            if self.is_animating or self.is_auto_solving:
                return
            if self.selected_peg is None:
                if self.engine.data.pegs[peg_name].is_empty():
                    self.status_var.set(
                        f"Peg {peg_name} is empty. Pick a peg with disks."
                    )
                    return
                self.selected_peg = peg_name
                top_disk = self.engine.data.pegs[peg_name].peek()
                self.status_var.set(
                    f"Selected Disk {top_disk} on Peg {peg_name}. "
                    "Click a destination peg."
                )
                self._draw_scene()
                return

            if self.selected_peg == peg_name:
                self.selected_peg = None
                self.status_var.set("Selection cleared.")
                self._draw_scene()
                return

            source = self.selected_peg
            allowed, check_msg = self.engine.can_move(source, peg_name)
            if not allowed:
                self.selected_peg = None
                self.status_var.set(check_msg)
                self._draw_scene()
                return

            self.selected_peg = None
            top_disk = self.engine.data.pegs[source].peek()
            if top_disk is None:
                return
            self.is_animating = True
            self._set_controls_enabled(False)
            self.step_queue = [(top_disk, source, peg_name, "manual")]
            self._run_next_step()
        except tk.TclError as error:
            self._report_error("display error", "peg action", error)
        except Exception as error:
            self._report_error("unexpected error", "peg action", error)

    def _compute_layout(self) -> None:
        try:
            width = self.canvas_width
            height = self.canvas_height
            self.base_top_y = height - max(108.0, height * 0.17)
            self.rod_top_y = max(124.0, height * 0.20)
            usable_height = max(120.0, self.base_top_y - self.rod_top_y - 18.0)
            max_slots = max(self.engine.data.disk_count, 4)
            self.disk_height = min(34.0, max(18.0, usable_height / max_slots))

            side_margin = max(24.0, width * 0.05)
            zone_gap = max(12.0, width * 0.025)
            zone_width = (width - side_margin * 2.0 - zone_gap * 2.0) / 3.0

            self.peg_hitboxes = {}
            self.peg_centers = {}
            for idx, peg_name in enumerate(PEG_NAMES):
                left = side_margin + idx * (zone_width + zone_gap)
                right = left + zone_width
                self.peg_centers[peg_name] = (left + right) / 2.0
                self.peg_hitboxes[peg_name] = (
                    left,
                    self.rod_top_y - 24.0,
                    right,
                    self.base_top_y + 42.0,
                )
        except Exception as error:
            self._report_error("unexpected error", "compute layout", error)

    def _disk_width(self, disk: int) -> float:
        """Compute proportional pixel width for a disk number."""
        box = self.peg_hitboxes["A"]
        zone_width = box[2] - box[0]
        max_width = max(56.0, zone_width * 0.84)
        min_width = max(34.0, zone_width * 0.28)
        count = max(1, self.engine.data.disk_count)
        if count == 1:
            return max_width
        ratio = (disk - 1) / (count - 1)
        return min_width + (max_width - min_width) * ratio

    def _disk_center(
        self, peg_name: str, level_idx: int
    ) -> tuple[float, float]:
        """Return the canvas center for a disk at stack level_idx."""
        center_x = self.peg_centers[peg_name]
        center_y = (
            self.base_top_y
            - self.disk_height * 0.5
            - level_idx * (self.disk_height + 2.0)
            - 3.0
        )
        return center_x, center_y

    def _draw_rounded_rect(
        self,
        left: float,
        top: float,
        right: float,
        bottom: float,
        radius: float,
        **kwargs: object,
    ) -> int:
        """Draw a smooth rounded rectangle on the canvas."""
        try:
            rad = min(radius, (right - left) / 2.0, (bottom - top) / 2.0)
            points = (
                left + rad,
                top,
                right - rad,
                top,
                right,
                top,
                right,
                top + rad,
                right,
                bottom - rad,
                right,
                bottom,
                right - rad,
                bottom,
                left + rad,
                bottom,
                left,
                bottom,
                left,
                bottom - rad,
                left,
                top + rad,
                left,
                top,
            )
            return self.canvas.create_polygon(
                points, smooth=True, splinesteps=12, **kwargs
            )
        except Exception as error:
            self._report_error("unexpected error", "draw rounded rect", error)
            return 0

    def _draw_disk_sprite(
        self,
        disk: int,
        center_x: float,
        center_y: float,
        selected: bool = False,
    ) -> None:
        try:
            disk_w = self._disk_width(disk)
            disk_h = self.disk_height
            left = center_x - disk_w / 2.0
            top = center_y - disk_h / 2.0
            right = center_x + disk_w / 2.0
            bottom = center_y + disk_h / 2.0
            palette_idx = (disk - 1) % len(DISK_PALETTE)
            fill_color = DISK_PALETTE[palette_idx]
            text_color = DISK_TEXT_PALETTE[palette_idx]

            self._draw_rounded_rect(
                left,
                top,
                right,
                bottom,
                9.0,
                fill=fill_color,
                outline=ACCENT_LIGHT_BLUE if selected else TEXT_OFFWHITE,
                width=3 if selected else 1,
            )
            self.canvas.create_line(
                left + 8.0,
                top + 2.0,
                right - 8.0,
                top + 2.0,
                fill=TEXT_PRIMARY,
                width=1,
            )
            self.canvas.create_text(
                center_x,
                center_y,
                text=f"D{disk}",
                fill=text_color,
                font=FONT_DISK_NUM,
            )
        except tk.TclError as error:
            self._report_error("display error", "draw disk sprite", error)
        except Exception as error:
            self._report_error("unexpected error", "draw disk sprite", error)

    def _draw_scene(self) -> None:
        try:
            self.canvas.delete("all")
            self._compute_layout()
            width = self.canvas_width
            height = self.canvas_height

            self.canvas.create_text(
                width / 2.0,
                34.0,
                text="TOWERS OF HANOI (3 LIFO STACKS)",
                fill=TEXT_PRIMARY,
                font=FONT_BODY_BOLD,
            )
            self.canvas.create_text(
                width / 2.0,
                58.0,
                text="Click any peg (or press A / B / C) to move top disk",
                fill=HEADER_SUBTEXT,
                font=FONT_STATS,
            )

            # draw base platform below the three pegs
            self.canvas.create_rectangle(
                0, self.base_top_y, width, height, fill=BASE_BG, outline=""
            )
            self.canvas.create_line(
                14.0,
                self.base_top_y,
                width - 14.0,
                self.base_top_y,
                fill=ACCENT_LIGHT_BLUE,
                width=3,
            )

            moving_disk = (
                self.active_sprite["disk"] if self.active_sprite else None
            )

            for peg_name in PEG_NAMES:
                left, top, right, _bot = self.peg_hitboxes[peg_name]
                center_x = self.peg_centers[peg_name]
                is_selected = peg_name == self.selected_peg
                zone_outline = (
                    ACCENT_LIGHT_BLUE if is_selected else PEG_BORDER
                )

                self._draw_rounded_rect(
                    left,
                    top,
                    right,
                    self.base_top_y - 2.0,
                    14.0,
                    fill=PEG_FILL,
                    outline=zone_outline,
                    width=2 if is_selected else 1,
                )
                self.canvas.create_line(
                    left + 12.0,
                    top + 2.0,
                    right - 12.0,
                    top + 2.0,
                    fill=GLASS_HIGHLIGHT,
                    width=1,
                )

                # draw vertical peg rod
                rod_half = 5.5
                self._draw_rounded_rect(
                    center_x - rod_half,
                    self.rod_top_y,
                    center_x + rod_half,
                    self.base_top_y,
                    5.0,
                    fill=ACCENT_LIGHT_BLUE if is_selected else ACCENT_BLUE,
                    outline="",
                )

                peg_role = PEG_ROLES[peg_name]
                self.canvas.create_text(
                    center_x,
                    self.base_top_y + 24.0,
                    text=f"PEG {peg_name}",
                    fill=ACCENT_LIGHT_BLUE if is_selected else TEXT_PRIMARY,
                    font=FONT_PEG_LABEL,
                )
                self.canvas.create_text(
                    center_x,
                    self.base_top_y + 46.0,
                    text=peg_role,
                    fill=HEADER_SUBTEXT,
                    font=FONT_DISK_NUM,
                )

                peg_disks = self.engine.peg_items(peg_name)
                for level_idx, disk in enumerate(peg_disks):
                    if disk == moving_disk:
                        continue
                    disk_x, disk_y = self._disk_center(peg_name, level_idx)
                    is_top = level_idx == len(peg_disks) - 1
                    lift_offset = 10.0 if (is_selected and is_top) else 0.0
                    self._draw_disk_sprite(
                        disk,
                        disk_x,
                        disk_y - lift_offset,
                        selected=(is_selected and is_top),
                    )

                if peg_disks:
                    top_disk = peg_disks[-1]
                    badge_text = (
                        f"SELECTED: D{top_disk}"
                        if is_selected
                        else f"TOP: D{top_disk}"
                    )
                    self.canvas.create_text(
                        center_x,
                        top + 14.0,
                        text=badge_text,
                        fill=ACCENT_LIGHT_BLUE,
                        font=FONT_DISK_NUM,
                    )

            if self.engine.is_solved() and self.active_sprite is None:
                self.canvas.create_text(
                    width / 2.0,
                    height - 24.0,
                    text=(
                        f"SOLVED! {self.engine.data.move_count} moves "
                        f"(optimal: {self.engine.data.optimal_total})"
                    ),
                    fill=ACCENT_LIGHT_BLUE,
                    font=FONT_BODY_BOLD,
                )

            if self.active_sprite is not None:
                self._draw_disk_sprite(
                    int(self.active_sprite["disk"]),
                    float(self.active_sprite["pos_x"]),
                    float(self.active_sprite["pos_y"]),
                    selected=True,
                )
        except tk.TclError as error:
            self._report_error("display error", "draw scene", error)
        except Exception as error:
            self._report_error("unexpected error", "draw scene", error)

    def _clear_log_tree(self) -> None:
        for item_id in self.log_tree.get_children():
            self.log_tree.delete(item_id)

    def _refresh_counters_and_tables(self) -> None:
        try:
            data = self.engine.data
            status_word = "SOLVED" if self.engine.is_solved() else "ACTIVE"
            self.counter_var.set(
                f"Moves: {data.move_count}  |  "
                f"Optimal (2^n-1): {data.optimal_total}  |  "
                f"Disks: {data.disk_count}  |  Status: {status_word}"
            )

            peg_parts: list[str] = []
            for peg_name in PEG_NAMES:
                stack = data.pegs[peg_name]
                top_val = stack.peek()
                top_str = f"Top D{top_val}" if top_val is not None else "Empty"
                peg_parts.append(f"Peg {peg_name}: {stack.size()} ({top_str})")
            self.stack_var.set("  |  ".join(peg_parts))

            existing = len(self.log_tree.get_children())
            for row in data.logs[existing:]:
                item_id = self.log_tree.insert(
                    "",
                    "end",
                    values=(
                        row.number,
                        row.timestamp,
                        f"Disk {row.disk}",
                        f"{row.source} -> {row.target}",
                        row.detail,
                    ),
                    tags=(
                        row.mode,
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
            for row_idx, disk_num in enumerate(
                sorted(data.disk_stats.keys())
            ):
                stats = data.disk_stats[disk_num]
                self.sum_tree.insert(
                    "",
                    "end",
                    values=(
                        f"Disk {disk_num}",
                        f"Peg {stats.peg} ({PEG_ROLES[stats.peg]})",
                        stats.moves,
                        stats.optimal_moves,
                    ),
                    tags=("row_even" if row_idx % 2 == 0 else "row_odd",),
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
            self._report_error("unexpected error", "refresh tables", error)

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

    def on_auto_solve(self) -> None:
        """Start or pause optimal solving from the current state."""
        try:
            if self.is_auto_solving:
                self.pause_requested = True
                self.status_var.set("Pausing after current move...")
                return
            if self.is_animating:
                return
            if self.engine.is_solved():
                self.status_var.set(
                    "Puzzle is already solved! Click [Reset] to play again."
                )
                return

            ok, moves, msg = self.engine.plan_optimal_moves("C")
            if not ok or not moves:
                self.status_var.set(msg)
                return

            self.selected_peg = None
            self.is_animating = True
            self.is_auto_solving = True
            self.pause_requested = False
            self._set_controls_enabled(False, keep_pause_active=True)
            self.step_queue = [
                (disk, src, dst, "auto") for disk, src, dst in moves
            ]
            self.status_var.set(
                f"Auto-solving ({len(moves)} move(s) remaining)..."
            )
            self._run_next_step()
        except tk.TclError as error:
            self._report_error("display error", "auto solve", error)
        except Exception as error:
            self._report_error("unexpected error", "auto solve", error)

    def on_step_move(self) -> None:
        """Execute one optimal move toward solving the puzzle."""
        try:
            if self.is_animating or self.is_auto_solving:
                return
            ok, next_move, msg = self.engine.next_optimal_move("C")
            if not ok or next_move is None:
                self.status_var.set(msg)
                return
            disk, source, target = next_move
            self.selected_peg = None
            self.is_animating = True
            self._set_controls_enabled(False)
            self.step_queue = [(disk, source, target, "step")]
            self._run_next_step()
        except tk.TclError as error:
            self._report_error("display error", "step move", error)
        except Exception as error:
            self._report_error("unexpected error", "step move", error)

    def on_undo_move(self) -> None:
        """Reverse and animate the most recent disk move."""
        try:
            if self.is_animating or self.is_auto_solving:
                return
            if not self.engine.data.move_history:
                self.status_var.set("No moves to undo.")
                return
            self.selected_peg = None
            self._compute_layout()
            disk, prev_source, prev_target = self.engine.data.move_history[-1]
            start_level = self.engine.data.pegs[prev_target].size() - 1
            end_level = self.engine.data.pegs[prev_source].size()
            waypoints = self._build_arc_waypoints(
                prev_target, start_level, prev_source, end_level
            )
            ok, _move, msg = self.engine.undo_last_move()
            if not ok:
                self.status_var.set(msg)
                return
            self.is_animating = True
            self._set_controls_enabled(False)
            self.refresh_all(msg)
            self._animate_disk(disk, waypoints, self._finish_animation)
        except tk.TclError as error:
            self._report_error("display error", "undo move", error)
        except Exception as error:
            self._report_error("unexpected error", "undo move", error)

    def _build_arc_waypoints(
        self,
        source: str,
        start_level: int,
        target: str,
        end_level: int,
    ) -> list[tuple[float, float]]:
        """Build lift, horizontal glide, and drop waypoints."""
        start_x, start_y = self._disk_center(source, max(0, start_level))
        end_x, end_y = self._disk_center(target, max(0, end_level))
        lift_y = max(84.0, self.rod_top_y - 26.0)
        return [
            (start_x, start_y),
            (start_x, lift_y),
            (end_x, lift_y),
            (end_x, end_y),
        ]

    def _run_next_step(self) -> None:
        """Execute and animate the next queued disk move."""
        try:
            if self.pause_requested:
                self.step_queue.clear()
                self.pause_requested = False
                self._finish_animation("Auto-solve paused.")
                return
            if not self.step_queue:
                final_msg = (
                    f"Solved in {self.engine.data.move_count} moves "
                    f"(optimal: {self.engine.data.optimal_total})!"
                    if self.engine.is_solved()
                    else "Ready."
                )
                self._finish_animation(final_msg)
                return

            disk, source, target, mode = self.step_queue.pop(0)
            self._compute_layout()
            start_level = self.engine.data.pegs[source].size() - 1
            end_level = self.engine.data.pegs[target].size()
            waypoints = self._build_arc_waypoints(
                source, start_level, target, end_level
            )

            ok, moved_disk, msg = self.engine.move_disk(
                source, target, mode=mode
            )
            if not ok or moved_disk is None:
                self.step_queue.clear()
                self._finish_animation(msg)
                return

            self.refresh_all(msg)
            self._animate_disk(moved_disk, waypoints, self._run_next_step)
        except tk.TclError as error:
            self._report_error("display error", "run next step", error)
        except Exception as error:
            self._report_error("unexpected error", "run next step", error)

    def _animate_disk(
        self,
        disk: int,
        waypoints: list[tuple[float, float]],
        on_done: object,
    ) -> None:
        """Slide one disk smoothly along its lift-glide-drop path."""
        try:
            speed = max(0.5, float(self.speed_slider.get()))
            frames = max(2, int(round(ANIMATION_FRAMES / speed)))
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
                    self.active_sprite = {
                        "disk": disk,
                        "pos_x": pos_x,
                        "pos_y": pos_y,
                    }
                    self._draw_scene()
                    self.after(
                        FRAME_DELAY_MS, lambda: tick(frame_idx + 1)
                    )
                except tk.TclError as error:
                    self._report_error("display error", "animation", error)
                except Exception as error:
                    self._report_error(
                        "unexpected error", "animation", error
                    )

            tick(0)
        except Exception as error:
            self._report_error("unexpected error", "animate disk", error)

    def _finish_animation(self, status_msg: str = "Ready.") -> None:
        try:
            self.active_sprite = None
            self.is_animating = False
            self.is_auto_solving = False
            self.pause_requested = False
            self._set_controls_enabled(True)
            self.refresh_all(status_msg)
        except tk.TclError as error:
            self._report_error("display error", "finish animation", error)
        except Exception as error:
            self._report_error("unexpected error", "finish animation", error)

    def on_reset(self) -> None:
        """Reset all pegs, logs, and summary table."""
        try:
            if self.is_animating or self.is_auto_solving:
                return
            ok, msg = self.engine.reset(self.engine.data.disk_count)
            self.selected_peg = None
            self._clear_log_tree()
            self.refresh_all(msg if ok else f"Reset failed: {msg}")
        except tk.TclError as error:
            self._report_error("display error", "on reset", error)
        except Exception as error:
            self._report_error("unexpected error", "on reset", error)

    def on_export_log(self) -> None:
        """Save the live move log to a CSV file."""
        try:
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                title="Export Towers of Hanoi Move Log",
            )
            if not path:
                return
            with open(path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(
                    ["No.", "Time", "Disk", "From", "To", "Mode", "Detail"]
                )
                for row in self.engine.data.logs:
                    writer.writerow([
                        row.number,
                        row.timestamp,
                        row.disk,
                        row.source,
                        row.target,
                        row.mode,
                        row.detail,
                    ])
            self.status_var.set(f"Exported log to {path}")
        except OSError as error:
            self.status_var.set(f"Export failed: {error}")
        except Exception as error:
            self.status_var.set(f"Unexpected export error: {error}")


class HanoiSelfTest:
    """Headless checks for Towers of Hanoi stack and solver rules."""

    def run(self) -> None:
        """Assert every Towers of Hanoi invariant; raise on mismatch."""
        # optimal full solve for 3, 4, and 5 disks
        for disk_total in (3, 4, 5):
            engine = HanoiEngine(disk_total)
            expected_moves = (1 << disk_total) - 1
            assert engine.data.optimal_total == expected_moves
            assert engine.peg_items("A") == list(range(disk_total, 0, -1))
            assert engine.peg_items("B") == []
            assert engine.peg_items("C") == []
            assert not engine.is_solved()

            ok, _msg = engine.solve_immediate("C")
            assert ok
            assert engine.is_solved()
            assert engine.data.move_count == expected_moves
            assert engine.peg_items("A") == []
            assert engine.peg_items("B") == []
            assert engine.peg_items("C") == list(range(disk_total, 0, -1))
            for disk_num in range(1, disk_total + 1):
                expected_disk_moves = 1 << (disk_total - disk_num)
                stats = engine.data.disk_stats[disk_num]
                assert stats.peg == "C"
                assert stats.moves == expected_disk_moves
                assert stats.optimal_moves == expected_disk_moves

        # illegal move checks keep stacks and logs untouched
        engine = HanoiEngine(4)
        ok, disk, _msg = engine.move_disk("A", "C", mode="manual")
        assert ok and disk == 1
        log_count = len(engine.data.logs)
        ok, disk, _msg = engine.move_disk("A", "C", mode="manual")
        assert not ok and disk is None
        assert len(engine.data.logs) == log_count
        ok, disk, _msg = engine.move_disk("B", "C", mode="manual")
        assert not ok and disk is None
        ok, disk, _msg = engine.move_disk("A", "A", mode="manual")
        assert not ok and disk is None

        # undo restores previous peg state and records an UNDO row
        ok, undone, _msg = engine.undo_last_move()
        assert ok and undone == (1, "C", "A")
        assert engine.data.move_count == 0
        assert engine.peg_items("A") == [4, 3, 2, 1]
        assert engine.peg_items("C") == []
        assert engine.data.logs[-1].mode == "UNDO"

        # solver completes cleanly from an arbitrary mid-game state
        ok, _disk, _msg = engine.move_disk("A", "B", mode="manual")
        assert ok
        ok, _disk, _msg = engine.move_disk("A", "C", mode="manual")
        assert ok
        ok, _disk, _msg = engine.move_disk("B", "C", mode="manual")
        assert ok
        ok, _msg = engine.solve_immediate("C")
        assert ok and engine.is_solved()
        assert engine.peg_items("C") == [4, 3, 2, 1]

        # invalid disk count rejected safely
        ok, _msg = engine.reset(2)
        assert not ok
        ok, _msg = engine.reset(9)
        assert not ok

        # low-level PegStack raises on misuse
        test_stack = PegStack("T", 2)
        try:
            test_stack.pop()
            raise AssertionError("Empty pop should raise IndexError.")
        except IndexError:
            pass
        test_stack.push(2)
        try:
            test_stack.push(3)
            raise AssertionError("Larger on smaller should raise ValueError.")
        except ValueError:
            pass
        test_stack.push(1)
        try:
            test_stack.push(1)
            raise AssertionError("Full push should raise OverflowError.")
        except OverflowError:
            pass

        print("All --selftest assertions passed.")


if __name__ == "__main__":
    try:
        if "--selftest" in sys.argv:
            HanoiSelfTest().run()
        else:
            app = HanoiApp()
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
