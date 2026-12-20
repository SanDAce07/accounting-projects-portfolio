"""
utils/file_io.py — File I/O helpers: loading, writing, and path validation.

All functions are pure (no Tkinter imports, no global state) so they can
be exercised independently or unit-tested without a running GUI.

Public functions
----------------
validate_file(filepath)               -> (bool, str)
load_csv(filepath)                    -> list[list[str]]
write_csv(filepath, records, header)  -> None
write_error_report(filepath, errors)  -> None
"""

import datetime
import os


def validate_file(filepath: str) -> tuple[bool, str]:
    """
    Check that filepath is a non-empty string pointing to an existing file.

    Parameters
    ----------
    filepath : str
        Absolute or relative path to inspect.

    Returns
    -------
    (True,  '')                   if the file exists.
    (False, human-readable reason) otherwise.
    """
    if not filepath or not filepath.strip():
        return False, "No file path provided."
    if not os.path.isfile(filepath):
        return False, f"File not found: {filepath}"
    return True, ""


def load_csv(filepath: str) -> list[list[str]]:
    """
    Read a comma-separated file into a list of field lists.

    Rules
    -----
    - Blank lines are silently skipped.
    - Every field is stripped of surrounding whitespace before storage.
    - No header detection — caller decides whether row 0 is data or a header.

    Parameters
    ----------
    filepath : str
        Path to an existing readable CSV file.

    Returns
    -------
    list[list[str]]
        Each inner list is one non-blank row, split on commas.

    Raises
    ------
    OSError
        If the file cannot be opened (permissions, encoding, etc.).
    """
    records: list[list[str]] = []
    with open(filepath, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if line:
                records.append([f.strip() for f in line.split(",")])
    return records


def write_csv(
    filepath: str,
    records: list[list],
    header: list[str] | None = None,
) -> None:
    """
    Write records to a CSV file, with an optional header row.

    Parameters
    ----------
    filepath : str
        Destination path; parent directory must already exist.
    records  : list[list]
        Each inner list is one output row; fields are converted to str.
    header   : list[str] | None
        Optional column-name row written before the data rows.

    Raises
    ------
    OSError
        If the file cannot be created or written.
    """
    with open(filepath, "w", encoding="utf-8") as fh:
        if header:
            fh.write(",".join(str(h) for h in header) + "\n")
        for row in records:
            fh.write(",".join(str(f) for f in row) + "\n")


def write_error_report(filepath: str, error_lines: list[str]) -> None:
    """
    Write a formatted error/orphan report to filepath.

    The report includes a timestamp, a separator banner, each error message
    on its own line, and a total-error count footer.  If error_lines is empty
    a "No errors found" message is written instead of a blank section.

    Parameters
    ----------
    filepath    : str
        Destination path; parent directory must already exist.
    error_lines : list[str]
        Each element is one human-readable error description.

    Raises
    ------
    OSError
        If the file cannot be created or written.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sep = "=" * 60
    with open(filepath, "w", encoding="utf-8") as fh:
        fh.write(f"{sep}\n")
        fh.write("  BANK ACCOUNT RECONCILIATION — ERROR REPORT\n")
        fh.write(f"  Generated: {timestamp}\n")
        fh.write(f"{sep}\n\n")
        if error_lines:
            for line in error_lines:
                fh.write(line + "\n")
        else:
            fh.write("No errors found during processing.\n")
        fh.write(f"\n{sep}\n")
        fh.write(f"  Total errors: {len(error_lines)}\n")
        fh.write(f"{sep}\n")
