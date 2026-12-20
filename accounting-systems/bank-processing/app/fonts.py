"""Font factory: build and cache named tkFont objects for the application."""

import tkinter.font as tkfont

from config.constants import (
    FS_TITLE, FS_STEP, FS_SECTION, FS_LABEL,
    FS_BODY, FS_ENTRY, FS_BUTTON, FS_MONO, FS_FOOTER,
)

_SANS_CANDIDATES = ("Segoe UI", "SF Pro Display", "DejaVu Sans", "Helvetica")
_MONO_CANDIDATES = ("Cascadia Code", "Consolas", "Menlo", "DejaVu Sans Mono", "Courier New")


def _best_family(candidates: tuple[str, ...], fallback: str) -> str:
    available = set(tkfont.families())
    for name in candidates:
        if name in available:
            return name
    return fallback


def build_fonts() -> dict[str, tkfont.Font]:
    """
    Return a dict of named Font objects.
    Call after the Tk root has been created.

    Fallback chain:
      sans  — Segoe UI → SF Pro Display → DejaVu Sans → Helvetica → TkDefaultFont
      mono  — Cascadia Code → Consolas → Menlo → DejaVu Sans Mono → Courier New
    """
    sans = _best_family(_SANS_CANDIDATES, "TkDefaultFont")
    mono = _best_family(_MONO_CANDIDATES, "Courier New")

    return {
        "title":     tkfont.Font(family=sans, size=FS_TITLE,   weight="bold"),
        "subtitle":  tkfont.Font(family=sans, size=FS_BODY),
        "section":   tkfont.Font(family=sans, size=FS_SECTION, weight="bold"),
        "step":      tkfont.Font(family=sans, size=FS_STEP,    weight="bold"),
        "label":     tkfont.Font(family=sans, size=FS_LABEL,   weight="bold"),
        "body":      tkfont.Font(family=sans, size=FS_BODY),
        "entry":     tkfont.Font(family=sans, size=FS_ENTRY),
        "button":    tkfont.Font(family=sans, size=FS_BUTTON,  weight="bold"),
        "summary":   tkfont.Font(family=sans, size=FS_BODY),
        "mono":      tkfont.Font(family=mono, size=FS_MONO),
        "mono_bold": tkfont.Font(family=mono, size=FS_MONO,    weight="bold"),
        "footer":    tkfont.Font(family=sans, size=FS_FOOTER),
    }
