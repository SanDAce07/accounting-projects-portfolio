"""
Log card: dark terminal-style log with coloured prefixes,
alternating row shading, and a Download Log button.
"""

import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from config.constants import (
    C_PANEL, C_PANEL_ALT, C_BORDER,
    C_LOG_BG, C_LOG_TEXT, C_LOG_ALT, C_LOG_TS,
    C_LOG_OK, C_LOG_ERR, C_LOG_INFO,
    C_TEXT, C_TEXT_SEC,
)
from app.widgets import make_card, make_section_header, make_button


_ERR_KEYWORDS  = {"ERROR", "INVALID", "DUPLICATE", "FAIL"}
_OK_KEYWORDS   = {"COMPLET", "SUCCES", "READY", "WRITTEN"}


class LogPanel:
    """
    Self-contained log card.

    Public interface
    ----------------
    write(message)  — append a timestamped log line
    clear()         — clear all log content
    """

    def __init__(self, parent: tk.Widget, fonts: dict, summary_var: tk.StringVar) -> None:
        self._fonts       = fonts
        self._summary_var = summary_var
        self._row_count   = 0
        self._root        = parent.winfo_toplevel()

        content = make_card(parent, accent_color="#334155")
        self._build(content)

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def _build(self, content: tk.Frame) -> None:
        # Header row: title left, download button right
        hdr_row = tk.Frame(content, bg=C_PANEL)
        hdr_row.pack(fill=tk.X, pady=(0, 4))

        tk.Label(
            hdr_row,
            text="📋  Processing Log  (Step 3)",
            font=self._fonts["section"],
            bg=C_PANEL,
            fg=C_TEXT,
            anchor=tk.W,
        ).pack(side=tk.LEFT, anchor=tk.W)

        self._download_btn = make_button(
            hdr_row, self._fonts,
            text="⬇  Download Log",
            command=self._download,
            tone="secondary",
            width=16,
        )
        self._download_btn.pack(side=tk.RIGHT)
        self._download_btn.configure(state=tk.DISABLED)

        tk.Frame(content, bg=C_BORDER, height=1).pack(fill=tk.X, pady=(6, 10))

        tk.Label(
            content,
            text=(
                "Timestamped progress messages appear below as reconciliation runs.  "
                "Errors are highlighted in red.  Use ⬇ Download Log to save a copy."
            ),
            font=self._fonts["body"],
            bg=C_PANEL,
            fg=C_TEXT_SEC,
            anchor=tk.W,
            justify=tk.LEFT,
            wraplength=900,
        ).pack(anchor=tk.W, pady=(0, 14))

        # Log shell (provides 2 px dark border)
        shell = tk.Frame(content, bg="#1E293B", padx=2, pady=2)
        shell.pack(fill=tk.BOTH, expand=True)

        self.log_text = tk.Text(
            shell,
            height=16,
            font=self._fonts["mono"],
            bg=C_LOG_BG,
            fg=C_LOG_TEXT,
            insertbackground=C_LOG_TEXT,
            selectbackground="#334155",
            selectforeground=C_LOG_TEXT,
            relief=tk.FLAT,
            bd=0,
            padx=14,
            pady=10,
            state=tk.DISABLED,
            wrap=tk.WORD,
            cursor="arrow",
        )

        self.log_text.tag_configure("ts",      foreground=C_LOG_TS)
        self.log_text.tag_configure("ok",      foreground=C_LOG_OK)
        self.log_text.tag_configure("err",     foreground=C_LOG_ERR)
        self.log_text.tag_configure("info",    foreground=C_LOG_INFO)
        self.log_text.tag_configure("row_alt", background=C_LOG_ALT)
        self.log_text.tag_configure("bold",    font=self._fonts["mono_bold"])

        scrollbar = ttk.Scrollbar(
            shell, style="Log.Vertical.TScrollbar",
            command=self.log_text.yview,
        )
        self.log_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Summary strip
        self._build_summary(content)

    def _build_summary(self, content: tk.Frame) -> None:
        strip = tk.Frame(
            content, bg=C_PANEL_ALT,
            highlightthickness=1, highlightbackground=C_BORDER,
        )
        strip.pack(fill=tk.X, pady=(14, 0))

        inner = tk.Frame(strip, bg=C_PANEL_ALT, padx=14, pady=10)
        inner.pack(fill=tk.X)

        tk.Label(inner, text="Latest Result", font=self._fonts["label"],
                 bg=C_PANEL_ALT, fg=C_TEXT, anchor=tk.W).pack(anchor=tk.W)

        tk.Label(inner, textvariable=self._summary_var,
                 font=self._fonts["summary"], bg=C_PANEL_ALT,
                 fg=C_TEXT_SEC, anchor=tk.W, justify=tk.LEFT,
                 wraplength=880).pack(anchor=tk.W, pady=(4, 0))

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def write(self, message: str) -> None:
        """Append a timestamped, colour-tagged line to the log."""
        self.log_text.configure(state=tk.NORMAL)

        ts      = datetime.datetime.now().strftime("%H:%M:%S")
        row_tag = "row_alt" if self._row_count % 2 else ""
        self._row_count += 1

        upper = message.strip().upper()
        if any(kw in upper for kw in _ERR_KEYWORDS):
            ptag, prefix = "err",  "✕ "
        elif any(kw in upper for kw in _OK_KEYWORDS):
            ptag, prefix = "ok",   "✓ "
        else:
            ptag, prefix = "info", "· "

        self.log_text.insert(tk.END, f"[{ts}]  ", ("ts", row_tag))
        self.log_text.insert(tk.END, prefix,      (ptag, row_tag))
        self.log_text.insert(tk.END, message + "\n", row_tag)

        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)
        self._download_btn.configure(state=tk.NORMAL)

        # FIX: Defer the repaint to after_idle instead of calling
        # update_idletasks() synchronously. update_idletasks() forces an
        # immediate full layout recalculation of the entire widget tree; when
        # it fires mid-scroll it resets the canvas scroll position, producing
        # the visible flicker/jump. after_idle schedules the repaint only when
        # the event loop has no pending events, so it never interrupts a scroll.
        self._root.after_idle(self._root.update_idletasks)

    def clear(self) -> None:
        """Remove all log content and reset state."""
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)
        self._row_count = 0
        self._download_btn.configure(state=tk.DISABLED)
        self._summary_var.set("Log cleared.")

    # ------------------------------------------------------------------
    # Download
    # ------------------------------------------------------------------

    def _download(self) -> None:
        """Save the current log to a user-chosen file."""
        ts           = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        default_name = f"reconciliation_log_{ts}.log"

        dest = filedialog.asksaveasfilename(
            title="Save Log File",
            defaultextension=".log",
            initialfile=default_name,
            filetypes=[
                ("Log files", "*.log"),
                ("Text files", "*.txt"),
                ("All files", "*.*"),
            ],
            parent=self._root,
        )
        if not dest:
            return

        self.log_text.configure(state=tk.NORMAL)
        contents = self.log_text.get("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)

        header = (
            "=" * 62 + "\n"
            "  BANK ACCOUNT RECONCILIATION — PROCESSING LOG\n"
            f"  Exported: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            "=" * 62 + "\n\n"
        )

        try:
            with open(dest, "w", encoding="utf-8") as fh:
                fh.write(header + contents)
            messagebox.showinfo(
                "Log Saved",
                f"Processing log saved successfully:\n\n{dest}",
                parent=self._root,
            )
        except OSError as exc:
            messagebox.showerror(
                "Save Failed",
                f"Could not write log file:\n\n{exc}",
                parent=self._root,
            )
