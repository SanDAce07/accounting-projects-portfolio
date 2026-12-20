"""
Action card: status banner and processing control buttons.
"""

import os
import tkinter as tk
from tkinter import messagebox

from config.constants import (
    C_PANEL, C_TEXT, C_TEXT_MUTED,
    C_STATUS_INFO, C_STATUS_OK, C_STATUS_WARN, C_STATUS_ERR,
    OUTPUT_MASTER, OUTPUT_ERRORS,
)
from app.widgets import make_card, make_section_header, make_button

_STATUS_PALETTE = {
    "info":    (C_STATUS_INFO,  C_TEXT),
    "success": (C_STATUS_OK,    "#15803D"),
    "warning": (C_STATUS_WARN,  "#92400E"),
    "error":   (C_STATUS_ERR,   "#991B1B"),
}


class ActionCard:
    """
    Card 2 — status banner + action buttons.

    Public interface
    ----------------
    set_status(message, tone)   — update banner text and colour
    set_running(is_running)     — toggle run-button state
    """

    def __init__(
        self,
        parent: tk.Widget,
        fonts: dict,
        status_var: tk.StringVar,
        on_run,
        on_clear_log,
        on_exit,
    ) -> None:
        self._fonts      = fonts
        self._status_var = status_var

        content = make_card(parent, accent_color="#B45309")
        self._build(content, on_run, on_clear_log, on_exit)

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def _build(self, content: tk.Frame, on_run, on_clear_log, on_exit) -> None:
        make_section_header(
            content, self._fonts,
            icon="⚡",
            title="Processing Controls  (Steps 2 & 3)",
            description=(
                "The status banner below shows what still needs attention.  "
                "When it turns green, all inputs are valid and processing can begin."
            ),
        )

        self._status_label = tk.Label(
            content,
            textvariable=self._status_var,
            font=self._fonts["body"],
            bg=C_STATUS_INFO,
            fg=C_TEXT,
            anchor=tk.W,
            justify=tk.LEFT,
            padx=14,
            pady=10,
            wraplength=880,
        )
        self._status_label.pack(fill=tk.X, pady=(0, 18))

        btn_row = tk.Frame(content, bg=C_PANEL)
        btn_row.pack(fill=tk.X)

        self._run_btn = make_button(
            btn_row, self._fonts,
            text="▶  Start Processing", command=on_run, tone="primary", width=20,
        )
        self._run_btn.pack(side=tk.LEFT)

        make_button(
            btn_row, self._fonts,
            text="🗑  Clear Log", command=on_clear_log, tone="secondary", width=14,
        ).pack(side=tk.LEFT, padx=(12, 0))

        make_button(
            btn_row, self._fonts,
            text="✕  Exit", command=on_exit, tone="danger", width=10,
        ).pack(side=tk.RIGHT)

        tk.Label(
            content,
            text=f"Output files written to the selected folder:  {OUTPUT_MASTER}   ·   {OUTPUT_ERRORS}",
            font=self._fonts["body"],
            bg=C_PANEL,
            fg=C_TEXT_MUTED,
            anchor=tk.W,
        ).pack(anchor=tk.W, pady=(16, 0))

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def set_status(self, message: str, tone: str = "info") -> None:
        bg, fg = _STATUS_PALETTE.get(tone, _STATUS_PALETTE["info"])
        self._status_var.set(message)
        self._status_label.configure(bg=bg, fg=fg)

    def set_running(self, is_running: bool) -> None:
        if is_running:
            self._run_btn.configure(state=tk.DISABLED, text="⏳  Processing…")
        else:
            self._run_btn.configure(state=tk.NORMAL, text="▶  Start Processing")
