"""
utils/formatting.py — Display and formatting helpers.

Pure functions with no side-effects, usable from any layer.
"""

from config.constants import CM_LNAME, CM_FNAME


def build_display_name(row: list[str]) -> str:
    """
    Build a human-readable 'LastName, FirstName' string from a master record.

    Parameters
    ----------
    row : list[str]
        A customer-master record with at least CM_FNAME + 1 fields.

    Returns
    -------
    str
        'LastName, FirstName' if both fields are present; 'LastName' otherwise.
    """
    if len(row) > CM_FNAME:
        return f"{row[CM_LNAME]}, {row[CM_FNAME]}"
    return row[CM_LNAME]
