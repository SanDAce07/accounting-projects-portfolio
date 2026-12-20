"""Reusable widget helpers shared across all cards."""

import tkinter as tk
from tkinter import ttk

from config.constants import (
    C_ACCENT_LIGHT, C_ACCENT_HOVER,
    C_BTN_SEC, C_BTN_SEC_H,
    C_BTN_DANGER, C_BTN_DANGER_H,
    C_PANEL, C_BORDER, C_TEXT,
)

_BUTTON_PALETTE = {
    "primary":   (C_ACCENT_LIGHT, "#FFFFFF", C_ACCENT_HOVER),
    "secondary": (C_BTN_SEC,      C_TEXT,    C_BTN_SEC_H),
    "danger":    (C_BTN_DANGER,   "#FFFFFF",  C_BTN_DANGER_H),
}


def make_button(
    parent: tk.Widget,
    fonts: dict,
    text: str,
    command,
    tone: str = "secondary",
    width: int = 14,
) -> tk.Button:
    """Create a flat-style button. Tone: 'primary' | 'secondary' | 'danger'."""
    bg, fg, _ = _BUTTON_PALETTE[tone]
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        font=fonts["button"],
        bg=bg,
        fg=fg,
        activebackground=bg,
        activeforeground=fg,
        disabledforeground="#94A3B8",
        relief=tk.FLAT,
        bd=0,
        padx=20,
        pady=11,
        cursor="hand2",
        width=width,
    )
    _attach_hover(btn, tone)
    return btn


def _attach_hover(btn: tk.Button, tone: str) -> None:
    """Swap button bg on <Enter>/<Leave>, respecting disabled state."""
    bg, _, hover_bg = _BUTTON_PALETTE[tone]

    def on_enter(_):
        if str(btn.cget("state")) != "disabled":
            btn.configure(bg=hover_bg)

    def on_leave(_):
        if str(btn.cget("state")) != "disabled":
            btn.configure(bg=bg)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)


def make_card(parent: tk.Widget, accent_color: str | None = None) -> tk.Frame:
    """
    Create a white card with a shadow border and optional left accent stripe.
    Returns the inner content frame.
    """
    outer = tk.Frame(parent, bg=C_BORDER, bd=0)
    outer.pack(fill=tk.X, pady=(0, 18))

    card = tk.Frame(outer, bg=C_PANEL, bd=0)
    card.pack(fill=tk.X, padx=1, pady=1)

    row = tk.Frame(card, bg=C_PANEL)
    row.pack(fill=tk.X)

    if accent_color:
        tk.Frame(row, bg=accent_color, width=5).pack(side=tk.LEFT, fill=tk.Y)

    content = tk.Frame(row, bg=C_PANEL, padx=24, pady=20)
    content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    return content


def make_section_header(
    parent: tk.Widget,
    fonts: dict,
    icon: str,
    title: str,
    description: str = "",
    bg: str = C_PANEL,
) -> None:
    """Render icon + bold title + horizontal rule + optional description."""
    hdr = tk.Frame(parent, bg=bg)
    hdr.pack(fill=tk.X, pady=(0, 4))

    tk.Label(
        hdr,
        text=f"{icon}  {title}",
        font=fonts["section"],
        bg=bg,
        fg=C_TEXT,
        anchor=tk.W,
    ).pack(side=tk.LEFT, anchor=tk.W)

    tk.Frame(parent, bg=C_BORDER, height=1).pack(fill=tk.X, pady=(6, 10))

    if description:
        tk.Label(
            parent,
            text=description,
            font=fonts["body"],
            bg=bg,
            fg="#475569",
            anchor=tk.W,
            justify=tk.LEFT,
            wraplength=900,
        ).pack(anchor=tk.W, pady=(0, 14))


def configure_log_scrollbar_style(root: tk.Tk) -> None:
    """Apply a dark-themed scrollbar style for the log widget."""
    from config.constants import C_TEXT_SEC, C_LOG_BG, C_LOG_TEXT
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure(
        "Log.Vertical.TScrollbar",
        background=C_TEXT_SEC,
        troughcolor=C_LOG_BG,
        bordercolor=C_LOG_BG,
        arrowcolor=C_LOG_TEXT,
        relief=tk.FLAT,
    )
