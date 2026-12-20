"""
Main application window and controller.

BankReconciliationApp wires the three cards (FilesCard, ActionCard, LogPanel)
together, manages the scrollable body, and coordinates the reconciliation run.
"""

import datetime
import os
import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import C_ACCENT, C_BG, C_GOLD, C_ACCENT_LIGHT
from app.fonts import build_fonts
from app.widgets import configure_log_scrollbar_style
from app.files_card import FilesCard
from app.action_card import ActionCard
from app.log_panel import LogPanel
from services.reconciliation import run_reconciliation


class BankReconciliationApp:
    """Top-level application controller."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Bank Account Reconciliation System")
        self.root.geometry("1020x780")
        self.root.minsize(900, 700)
        self.root.configure(bg=C_BG)

        # Shared state
        self._path_vars = {
            "master": tk.StringVar(),
            "trans":  tk.StringVar(),
            "output": tk.StringVar(value=os.getcwd()),
        }
        self._status_var = tk.StringVar(value="  Select the required files to begin.")
        self._summary_var = tk.StringVar(value="No reconciliation has been run yet.")

        # Build
        self._fonts = build_fonts()
        configure_log_scrollbar_style(root)
        self._build_header()
        self._build_step_strip()
        self._build_scrollable_body()
        self._build_footer()
        self._bind_path_traces()
        self._refresh_status()
        self._center_window()

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------

    def _build_header(self) -> None:
        bar = tk.Frame(self.root, bg=C_ACCENT)
        bar.pack(fill=tk.X, side=tk.TOP)

        tk.Frame(bar, bg=C_GOLD, width=6).pack(side=tk.LEFT, fill=tk.Y)

        inner = tk.Frame(bar, bg=C_ACCENT, padx=22, pady=18)
        inner.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            inner, text="🏦  Bank Account Reconciliation System",
            font=self._fonts["title"], bg=C_ACCENT, fg="#FFFFFF", anchor=tk.W,
        ).pack(anchor=tk.W)

        tk.Label(
            inner,
            text=(
                "Load your customer master and transaction files, "
                "then run the automated reconciliation to produce an updated "
                "master file and error report."
            ),
            font=self._fonts["subtitle"], bg=C_ACCENT, fg="#93C5FD",
            anchor=tk.W, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(6, 0))

        tk.Label(
            bar,
            text=datetime.datetime.now().strftime("%A, %d %B %Y"),
            font=self._fonts["body"], bg=C_ACCENT, fg="#94A3B8", padx=22,
        ).pack(side=tk.RIGHT, anchor=tk.N, pady=20)

    # ------------------------------------------------------------------
    # Step strip
    # ------------------------------------------------------------------

    def _build_step_strip(self) -> None:
        strip = tk.Frame(self.root, bg=C_ACCENT_LIGHT)
        strip.pack(fill=tk.X, side=tk.TOP)

        steps = [
            ("1", "Select Files",  "Choose customer & transaction CSVs and output folder"),
            ("2", "Review Status", "Confirm all inputs are valid before continuing"),
            ("3", "Run & Review",  "Start processing and monitor the live log"),
        ]

        for i, (num, title, desc) in enumerate(steps):
            cell = tk.Frame(strip, bg=C_ACCENT_LIGHT, padx=20, pady=12)
            cell.pack(side=tk.LEFT, fill=tk.Y)

            tk.Label(
                cell, text=f" {num} ", font=self._fonts["step"],
                bg=C_GOLD, fg="#FFFFFF", padx=4, pady=1,
            ).pack(side=tk.LEFT, anchor=tk.CENTER)

            block = tk.Frame(cell, bg=C_ACCENT_LIGHT, padx=10)
            block.pack(side=tk.LEFT, anchor=tk.CENTER)

            tk.Label(block, text=title, font=self._fonts["step"],
                     bg=C_ACCENT_LIGHT, fg="#FFFFFF", anchor=tk.W).pack(anchor=tk.W)
            tk.Label(block, text=desc, font=self._fonts["body"],
                     bg=C_ACCENT_LIGHT, fg="#BAE6FD", anchor=tk.W).pack(anchor=tk.W)

            if i < len(steps) - 1:
                tk.Frame(strip, bg="#3B82F6", width=1).pack(side=tk.LEFT, fill=tk.Y, pady=8)

    # ------------------------------------------------------------------
    # Scrollable body
    # ------------------------------------------------------------------

    def _build_scrollable_body(self) -> None:
        container = tk.Frame(self.root, bg=C_BG)
        container.pack(fill=tk.BOTH, expand=True, side=tk.TOP)

        self._canvas = tk.Canvas(container, bg=C_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        body = tk.Frame(self._canvas, bg=C_BG, padx=28, pady=22)
        body_id = self._canvas.create_window((0, 0), window=body, anchor=tk.NW)

        # FIX 1: Keep body width in sync with the visible canvas viewport.
        # Guard with a flag so the Configure → itemconfig → Configure cycle
        # cannot recurse and cause a layout reflow storm.
        self._canvas_width = 0

        def _on_canvas_configure(event):
            if event.width != self._canvas_width:
                self._canvas_width = event.width
                self._canvas.itemconfig(body_id, width=event.width)

        self._canvas.bind("<Configure>", _on_canvas_configure)

        # FIX 2: Debounce body <Configure> so rapid child-resize events don't
        # schedule thousands of scrollregion updates in a single paint cycle.
        # Each new event cancels the previous pending call; only the final
        # settled geometry triggers the actual update.
        self._scroll_region_job = None

        def _on_body_configure(_event):
            if self._scroll_region_job is not None:
                self.root.after_cancel(self._scroll_region_job)
            self._scroll_region_job = self.root.after(
                10,
                lambda: self._canvas.configure(
                    scrollregion=self._canvas.bbox("all")
                ),
            )

        body.bind("<Configure>", _on_body_configure)
        self._bind_wheel(self._canvas)

        # Build cards
        self._files_card  = FilesCard(body, self._fonts, self._path_vars)
        self._action_card = ActionCard(
            body, self._fonts, self._status_var,
            on_run=self._on_run,
            on_clear_log=self._on_clear_log,
            on_exit=self.root.quit,
        )
        self._log_panel = LogPanel(body, self._fonts, self._summary_var)

        # FIX 3: Use after_idle (not a fixed 100 ms timer) so recursive wheel
        # binding runs only after the event loop has finished the first full
        # layout pass — no race condition, no missed widgets.
        self.root.after_idle(lambda: self._bind_wheel_recursive(body))

    # ------------------------------------------------------------------
    # Footer
    # ------------------------------------------------------------------

    def _build_footer(self) -> None:
        bar = tk.Frame(self.root, bg=C_ACCENT)
        bar.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Frame(bar, bg=C_GOLD, width=6).pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(
            bar, textvariable=self._status_var,
            font=self._fonts["footer"], bg=C_ACCENT, fg="#CBD5E1",
            padx=18, pady=8, anchor=tk.W,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, anchor=tk.W)

        tk.Label(
            bar, text="Bank Account Reconciliation System  v3.0",
            font=self._fonts["footer"], bg=C_ACCENT, fg="#475569", padx=18,
        ).pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    # Scroll helpers
    # ------------------------------------------------------------------

    def _scroll(self, event) -> None:
        # Guard: if the scroll region is not set yet, do nothing.
        # Avoids a blank-canvas scroll that shifts the body_id window offset
        # before the first layout pass completes.
        if not self._canvas.cget("scrollregion"):
            return

        if event.num == 4:                        # Linux scroll-up
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:                      # Linux scroll-down
            self._canvas.yview_scroll(1, "units")
        else:
            # Windows/macOS: delta is ±120 per notch; high-res trackpads
            # send smaller values (e.g. ±1, ±3).  Normalise to ±1 per notch
            # and clamp to ±3 so a fast swipe never teleports the view.
            if abs(event.delta) >= 120:
                units = int(-1 * (event.delta / 120))
            else:
                units = -1 if event.delta > 0 else 1
            units = max(-3, min(3, units))
            self._canvas.yview_scroll(units, "units")

    def _bind_wheel(self, widget: tk.Widget) -> None:
        widget.bind("<MouseWheel>", self._scroll)
        widget.bind("<Button-4>",   self._scroll)
        widget.bind("<Button-5>",   self._scroll)

    def _bind_wheel_recursive(self, widget: tk.Widget) -> None:
        self._bind_wheel(widget)
        for child in widget.winfo_children():
            # Skip the log Text widget — it owns its own internal scrollbar.
            if child is getattr(self._log_panel, "log_text", None):
                continue
            # Skip ttk.Scrollbar widgets — stealing their wheel events causes
            # a double-scroll conflict between the log scrollbar and the canvas.
            if isinstance(child, ttk.Scrollbar):
                continue
            self._bind_wheel_recursive(child)

    # ------------------------------------------------------------------
    # Traces & status refresh
    # ------------------------------------------------------------------

    def _bind_path_traces(self) -> None:
        for var in self._path_vars.values():
            var.trace_add("write", lambda *_: self._refresh_status())

    def _refresh_status(self) -> None:
        self._files_card.refresh_all_borders()

        m = self._path_vars["master"].get().strip()
        t = self._path_vars["trans"].get().strip()
        o = self._path_vars["output"].get().strip()

        missing, invalid = [], []

        if not m:           missing.append("customer master file")
        elif not os.path.isfile(m): invalid.append("customer master file")

        if not t:           missing.append("transaction file")
        elif not os.path.isfile(t): invalid.append("transaction file")

        if not o:           missing.append("output folder")
        elif not os.path.isdir(o): invalid.append("output folder")

        if invalid:
            self._action_card.set_status(
                f"  ✕  Invalid path: {', '.join(invalid)}.  Please re-select the highlighted field(s).",
                tone="error",
            )
        elif missing:
            self._action_card.set_status(
                f"  ○  Please select: {', '.join(missing)}.",
                tone="warning",
            )
        else:
            self._action_card.set_status(
                "  ✓  All inputs are valid.  Click  ▶ Start Processing  to continue.",
                tone="success",
            )

    # ------------------------------------------------------------------
    # Run handler
    # ------------------------------------------------------------------

    def _validate_inputs(self) -> bool:
        m = self._path_vars["master"].get().strip()
        t = self._path_vars["trans"].get().strip()
        o = self._path_vars["output"].get().strip()
        issues = []

        if not m:                  issues.append("• Customer master file — no file selected.")
        elif not os.path.isfile(m): issues.append("• Customer master file — path does not exist.")

        if not t:                  issues.append("• Transaction file — no file selected.")
        elif not os.path.isfile(t): issues.append("• Transaction file — path does not exist.")

        if not o:                  issues.append("• Output folder — no folder selected.")
        elif not os.path.isdir(o): issues.append("• Output folder — path does not exist.")

        if issues:
            self._action_card.set_status(
                "  ✕  Correct the highlighted fields before processing.", tone="error"
            )
            messagebox.showerror(
                "Cannot Start Processing",
                "Please fix the following before clicking Start Processing:\n\n"
                + "\n".join(issues),
                parent=self.root,
            )
            return False
        return True

    def _on_run(self) -> None:
        if not self._validate_inputs():
            return

        m = self._path_vars["master"].get().strip()
        t = self._path_vars["trans"].get().strip()
        o = self._path_vars["output"].get().strip()

        self._action_card.set_running(True)
        self._action_card.set_status(
            "  ⏳  Processing is running — see the log below for updates.", tone="info"
        )
        self._log("=" * 56)
        self._log("Starting Bank Account Reconciliation …")

        result = run_reconciliation(m, t, o, log_callback=self._log)

        self._action_card.set_running(False)

        if result[0] == "OK":
            _, _, accounts, applied, errors, out_master, out_errors = result
            summary = (
                f"Completed ✓  —  Accounts: {accounts}  ·  "
                f"Transactions: {applied}  ·  Errors: {errors}  ·  "
                f"Files: {os.path.basename(out_master)}, {os.path.basename(out_errors)}"
            )
            self._summary_var.set(summary)
            self._action_card.set_status(
                "  ✓  Reconciliation completed successfully.  Check the log and output folder.",
                tone="success",
            )
            messagebox.showinfo(
                "Reconciliation Complete",
                f"Processing finished successfully.\n\n"
                f"  Accounts processed    : {accounts}\n"
                f"  Transactions applied  : {applied}\n"
                f"  Errors detected       : {errors}\n\n"
                f"  Updated master file   : {out_master}\n"
                f"  Error report          : {out_errors}",
                parent=self.root,
            )
        else:
            reason = result[1]
            self._summary_var.set(f"Processing failed — {reason}")
            self._action_card.set_status(
                "  ✕  Processing failed.  See the error message and check your files.",
                tone="error",
            )
            self._log(f"ERROR: {reason}")
            messagebox.showerror(
                "Processing Error",
                f"Reconciliation could not complete:\n\n{reason}",
                parent=self.root,
            )

    def _on_clear_log(self) -> None:
        self._log_panel.clear()
        self._refresh_status()

    def _log(self, message: str) -> None:
        self._log_panel.write(message)

    # ------------------------------------------------------------------
    # Window
    # ------------------------------------------------------------------

    def _center_window(self) -> None:
        self.root.update_idletasks()
        w, h   = self.root.winfo_width(), self.root.winfo_height()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{max((sw - w) // 2, 0)}+{max((sh - h) // 2, 0)}")


# ---------------------------------------------------------------------------
# Entry point (called by main.py)
# ---------------------------------------------------------------------------

def main() -> None:
    root = tk.Tk()
    BankReconciliationApp(root)
    root.mainloop()
