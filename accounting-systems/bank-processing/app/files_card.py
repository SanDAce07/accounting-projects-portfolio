"""
Files card: three labelled path-entry rows with browse buttons,
focus borders, and hint labels.
"""

import os
import tkinter as tk
from tkinter import filedialog

from config.constants import (
    C_PANEL, C_BORDER, C_BORDER_FOCUS, C_BORDER_OK, C_BORDER_ERR,
    C_TEXT, C_TEXT_SEC, C_TEXT_MUTED,
    OUTPUT_MASTER, OUTPUT_ERRORS,
)
from app.widgets import make_card, make_section_header, make_button


class FilesCard:
    """
    Card 1 — file selection.

    Exposes path variables: master_path, trans_path, output_dir (StringVar).
    Call refresh_borders() to revalidate all three fields.
    """

    def __init__(self, parent: tk.Widget, fonts: dict, state_vars: dict) -> None:
        self._fonts  = fonts
        self._paths  = state_vars           # {"master": StringVar, "trans": StringVar, "output": StringVar}
        self._hint_vars: dict[str, tk.StringVar]  = {}
        self._frames:    dict[str, tk.Frame]       = {}
        self._hints:     dict[str, tk.Label]       = {}

        content = make_card(parent, accent_color="#1B3A6B")
        self._build(content)

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def _build(self, content: tk.Frame) -> None:
        make_section_header(
            content, self._fonts,
            icon="📂",
            title="Required Files  (Step 1)",
            description=(
                "Provide the three paths below.  You can type a path directly, "
                "paste from the clipboard, or use the Browse buttons."
            ),
        )

        self._add_row(
            content, key="master",
            label="Customer Master File  *",
            description="CSV with columns: AccountNo, LastName, FirstName, …, Balance",
            browse_fn=self._browse_master, btn_text="📄  Browse…", kind="file",
        )
        self._add_row(
            content, key="trans",
            label="Transaction File  *",
            description="CSV with columns: AccountNo, Date, Amount, Type (DEP or check#)",
            browse_fn=self._browse_trans, btn_text="📄  Browse…", kind="file",
        )
        self._add_row(
            content, key="output",
            label="Output Folder  *",
            description=f"Destination for  {OUTPUT_MASTER}  and  {OUTPUT_ERRORS}",
            browse_fn=self._browse_output, btn_text="📁  Browse…", kind="dir",
        )

        # Tip box
        tip = tk.Frame(
            content, bg="#EFF6FF", padx=12, pady=8,
            highlightthickness=1, highlightbackground="#BFDBFE",
        )
        tip.pack(fill=tk.X, pady=(4, 0))
        tk.Label(
            tip,
            text="💡  Tip: Fields marked * are required.  Border turns green when a valid path is detected.",
            font=self._fonts["body"],
            bg="#EFF6FF",
            fg=C_TEXT_SEC,
            anchor=tk.W,
            justify=tk.LEFT,
        ).pack(anchor=tk.W)

    def _add_row(
        self, parent: tk.Frame, key: str, label: str, description: str,
        browse_fn, btn_text: str, kind: str,
    ) -> None:
        """Build one labelled path-entry row."""
        self._hint_vars[key] = tk.StringVar(value="No file selected yet.")

        row = tk.Frame(parent, bg=C_PANEL)
        row.pack(fill=tk.X, pady=(0, 20))

        tk.Label(row, text=label, font=self._fonts["label"],
                 bg=C_PANEL, fg=C_TEXT, anchor=tk.W).pack(anchor=tk.W)

        tk.Label(row, text=description, font=self._fonts["body"],
                 bg=C_PANEL, fg=C_TEXT_SEC, anchor=tk.W,
                 justify=tk.LEFT).pack(anchor=tk.W, pady=(2, 8))

        # Entry + browse button
        input_row = tk.Frame(row, bg=C_PANEL)
        input_row.pack(fill=tk.X)

        border = tk.Frame(input_row, bg=C_BORDER, padx=2, pady=2)
        border.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self._frames[key] = border

        inner = tk.Frame(border, bg=C_PANEL)
        inner.pack(fill=tk.BOTH, expand=True)

        entry = tk.Entry(
            inner, textvariable=self._paths[key],
            font=self._fonts["entry"],
            bg=C_PANEL, fg=C_TEXT,
            insertbackground=C_TEXT,
            relief=tk.FLAT, bd=0, highlightthickness=0,
        )
        entry.pack(fill=tk.X, ipady=8, padx=6)

        entry.bind("<FocusIn>",  lambda _, k=key: self._frames[k].configure(bg=C_BORDER_FOCUS))
        entry.bind("<FocusOut>", lambda _, k=key: self.refresh_border(k))

        browse_btn = make_button(
            input_row, self._fonts,
            text=btn_text, command=browse_fn, tone="secondary", width=18,
        )
        browse_btn.pack(side=tk.LEFT, padx=(10, 0))

        # Hint label
        hint = tk.Label(
            row, textvariable=self._hint_vars[key],
            font=self._fonts["body"], bg=C_PANEL,
            fg=C_TEXT_MUTED, anchor=tk.W, justify=tk.LEFT, wraplength=800,
        )
        hint.pack(anchor=tk.W, pady=(5, 0))
        self._hints[key] = hint

    # ------------------------------------------------------------------
    # Browse callbacks
    # ------------------------------------------------------------------

    def _browse_master(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Customer Master File",
            filetypes=[("Data files", "*.csv *.txt"), ("All files", "*.*")],
        )
        if path:
            self._paths["master"].set(path)

    def _browse_trans(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Transaction File",
            filetypes=[("Data files", "*.csv *.txt"), ("All files", "*.*")],
        )
        if path:
            self._paths["trans"].set(path)

    def _browse_output(self) -> None:
        path = filedialog.askdirectory(title="Select Output Folder")
        if path:
            self._paths["output"].set(path)

    # ------------------------------------------------------------------
    # Border / hint refresh
    # ------------------------------------------------------------------

    def refresh_border(self, key: str) -> None:
        val   = self._paths[key].get().strip()
        frame = self._frames.get(key)
        hint  = self._hints.get(key)
        if not frame:
            return

        if not val:
            color      = C_BORDER
            hint_color = C_TEXT_MUTED
            hint_text  = "No file selected yet." if key != "output" else "Using current working directory."
        elif key == "output":
            if os.path.isdir(val):
                color = hint_color = C_BORDER_OK
                hint_text = f"✓  Output folder found: {val}"
            else:
                color = hint_color = C_BORDER_ERR
                hint_text = "✕  This folder does not exist. Choose an existing folder."
        else:
            if os.path.isfile(val):
                color = hint_color = C_BORDER_OK
                hint_text = f"✓  File found: {os.path.basename(val)}"
            else:
                color = hint_color = C_BORDER_ERR
                hint_text = "✕  File not found. Re-select or type the correct path."

        frame.configure(bg=color)
        if hint:
            hint.configure(fg=hint_color)
        self._hint_vars[key].set(hint_text)

    def refresh_all_borders(self) -> None:
        for key in self._paths:
            self.refresh_border(key)
