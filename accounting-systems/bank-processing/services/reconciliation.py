"""
services/reconciliation.py — Reconciliation pipeline: validate, sort, process, output.

Assignment specification (Bank_Statement_Processing_V5-1.docx):
    Beginning Balance
    Less Checks
    Plus Deposits
    Plus Interest earned  ← applied to END balance (after transactions)
    Ending Balance        ← becomes new Beginning Balance in updated master

Interest rate: 0.025% of the END balance (positive balances only).

This module is the sole location for all business logic.  It has zero Tkinter
imports, so every function can be unit-tested without a running GUI.

Algorithm overview
------------------
1. Validate that both input files exist (file-level check).
2. Load raw CSV rows from each file.
3. Validate each row for minimum field count and numeric types (row-level check).
4. Sort both validated lists in-place by account number using Shell sort.
5. Apply the Master-Transaction merge algorithm (two-pointer sequential scan):
       a. Orphan transactions (no matching master account) → error report.
       b. Master accounts with no transactions → carry balance forward (no interest
          when there is nothing to process; balance unchanged).
       c. Matching master+transactions → apply all checks (subtract) and deposits
          (add), then apply interest to that END balance.
          Duplicate check numbers within the same account → error report.
6. Write the updated master list to a new CSV and a full error report.

Public API
----------
run_reconciliation(master_path, trans_path, output_dir, log_callback) -> tuple
"""

import os
from typing import Callable

from config.constants import (
    CM_ACCT, CM_BAL, CM_MIN_LEN,
    DEPOSIT_CODE,
    INTEREST_RATE,
    OUTPUT_MASTER, OUTPUT_MASTER_HEADER, OUTPUT_ERRORS,
    TR_ACCT, TR_AMT, TR_TYPE, TR_MIN_LEN,
)
from utils.file_io import load_csv, validate_file, write_csv, write_error_report

# Type alias for the optional logging callback
LogFn = Callable[[str], None]


# ---------------------------------------------------------------------------
# Sorting — Shell sort (efficient for large files per assignment requirement)
# ---------------------------------------------------------------------------

def _shell_sort(records: list[list[str]], col: int) -> None:
    """
    Sort *records* in-place by the string value of records[i][col].

    Uses Shell sort with a halving gap sequence.  Assignment explicitly requires
    an efficient algorithm (Shell sort or insertion sort) suitable for millions
    of transactions.  Shell sort achieves O(n log² n) average with no extra
    memory beyond a single temp reference.

    Parameters
    ----------
    records : list[list[str]]
        The list to sort in-place.
    col     : int
        Zero-based column index used as the sort key.

    Returns
    -------
    None — sort is performed in-place.
    """
    n = len(records)
    gap = n // 2
    while gap > 0:
        for i in range(gap, n):
            temp = records[i]
            j = i
            while j >= gap and records[j - gap][col] > temp[col]:
                records[j] = records[j - gap]
                j -= gap
            records[j] = temp
        gap //= 2


# ---------------------------------------------------------------------------
# Row-level validation
# ---------------------------------------------------------------------------

def _validate_master(records: list[list[str]]) -> tuple[list, list[str]]:
    """
    Validate raw customer-master rows for required fields and numeric balance.

    Parameters
    ----------
    records : list[list[str]]
        Raw rows as returned by load_csv().

    Returns
    -------
    valid  : list[list[str]]   — rows that passed all checks
    errors : list[str]         — human-readable descriptions of every failure
    """
    valid, errors = [], []
    for idx, row in enumerate(records, 1):
        if len(row) < CM_MIN_LEN:
            errors.append(
                f"[MASTER ROW {idx}] Too few fields ({len(row)}, need {CM_MIN_LEN}): {row}"
            )
            continue
        try:
            float(row[CM_BAL])
        except ValueError:
            errors.append(
                f"[MASTER ROW {idx}] Non-numeric balance '{row[CM_BAL]}': {row}"
            )
            continue
        valid.append(row)
    return valid, errors


def _validate_transactions(records: list[list[str]]) -> tuple[list, list[str]]:
    """
    Validate raw transaction rows for required fields and numeric amount.

    Parameters
    ----------
    records : list[list[str]]
        Raw rows as returned by load_csv().

    Returns
    -------
    valid  : list[list[str]]   — rows that passed all checks
    errors : list[str]         — human-readable descriptions of every failure
    """
    valid, errors = [], []
    for idx, row in enumerate(records, 1):
        if len(row) < TR_MIN_LEN:
            errors.append(
                f"[TRANS ROW {idx}] Too few fields ({len(row)}, need {TR_MIN_LEN}): {row}"
            )
            continue
        try:
            float(row[TR_AMT])
        except ValueError:
            errors.append(
                f"[TRANS ROW {idx}] Non-numeric amount '{row[TR_AMT]}': {row}"
            )
            continue
        valid.append(row)
    return valid, errors


# ---------------------------------------------------------------------------
# Interest helper — applied to END balance per assignment spec
# ---------------------------------------------------------------------------

def _apply_interest(balance: float) -> float:
    """
    Apply the per-period interest rate to balance if it is positive.

    Per assignment: interest = 0.025% of the END balance (after transactions).
    Interest is only earned on positive balances.
    Result is rounded to two decimal places.

    Parameters
    ----------
    balance : float
        The account balance AFTER all transactions have been applied.

    Returns
    -------
    float
        Balance after interest, rounded to two decimal places.
    """
    if balance > 0:
        balance += balance * INTEREST_RATE
    return round(balance, 2)


# ---------------------------------------------------------------------------
# Core Master-Transaction merge loop
# ---------------------------------------------------------------------------

def _process_accounts(
    master: list[list[str]],
    transactions: list[list[str]],
) -> tuple[list, list[str], int, int, int]:
    """
    Apply the Master-Transaction sequential merge algorithm.

    Both *master* and *transactions* MUST be sorted by account number
    (ascending string order) before this function is called.

    Three cases per iteration:

    Case A — Orphan transaction (t_acct < m_acct, or master exhausted):
        No matching master account → error report, advance t_idx.

    Case B — Master account with no transactions (m_acct < t_acct, or
        transactions exhausted):
        No transactions this period → carry balance forward unchanged
        (no interest applied when account had no activity).
        Advance m_idx.

    Case C — Matching account:
        Apply checks (subtract) and deposits (add) to beginning balance,
        then apply interest to the resulting END balance.
        Duplicate check numbers within the same account → error report.
        Advance t_idx for each transaction, then advance m_idx.

    Parameters
    ----------
    master       : list[list[str]]   Sorted, validated customer-master records.
    transactions : list[list[str]]   Sorted, validated transaction records.

    Returns
    -------
    updated_masters    : list[list[str]]  Updated master rows (all accounts).
    error_lines        : list[str]        Error descriptions for the report.
    trans_applied      : int              Count of successfully applied transactions.
    trans_errors       : int              Count of rejected/duplicate transactions.
    accounts_processed : int              Count of master accounts written out.
    """
    updated, error_lines = [], []
    trans_applied = trans_errors = accounts_processed = 0
    m_idx = t_idx = 0
    m_len, t_len = len(master), len(transactions)

    while m_idx < m_len or t_idx < t_len:
        m_acct = master[m_idx][CM_ACCT]        if m_idx < m_len else None
        t_acct = transactions[t_idx][TR_ACCT]   if t_idx < t_len else None

        # ------------------------------------------------------------------
        # Case A: Orphan transaction — no matching master account
        # ------------------------------------------------------------------
        if m_acct is None or (t_acct is not None and t_acct < m_acct):
            t_row = transactions[t_idx]
            error_lines.append(
                f"INVALID ACCOUNT: Transaction account {t_acct} not found "
                f"in master file. Type={t_row[TR_TYPE]}, Amount={t_row[TR_AMT]}, "
                f"Date={t_row[1]}"
            )
            trans_errors += 1
            t_idx += 1
            continue

        # ------------------------------------------------------------------
        # Case B: Master account with no transactions for this period
        # ------------------------------------------------------------------
        if t_acct is None or m_acct < t_acct:
            out = list(master[m_idx])
            # No transactions → carry balance forward, no interest
            updated.append(out)
            accounts_processed += 1
            m_idx += 1
            continue

        # ------------------------------------------------------------------
        # Case C: Matching master + one or more transactions
        # ------------------------------------------------------------------
        out = list(master[m_idx])
        balance = float(out[CM_BAL])   # Start with beginning balance
        seen_checks: list[str] = []    # Track check numbers for this account

        while t_idx < t_len and transactions[t_idx][TR_ACCT] == m_acct:
            t_row  = transactions[t_idx]
            t_type = t_row[TR_TYPE].strip().upper()
            t_amt  = float(t_row[TR_AMT])

            if t_type == DEPOSIT_CODE:
                balance += t_amt          # Plus Deposits
                trans_applied += 1
            elif t_type in seen_checks:
                # Duplicate check number for this account — reject
                error_lines.append(
                    f"DUPLICATE CHECK: Account {m_acct} — Check #{t_type} "
                    f"amount ${t_amt:.2f} on {t_row[1]} SKIPPED "
                    f"(already processed this period)"
                )
                trans_errors += 1
            else:
                seen_checks.append(t_type)
                balance -= t_amt          # Less Checks
                trans_applied += 1

            t_idx += 1

        # Apply interest to END balance (per assignment: "interest on end balance")
        balance = _apply_interest(balance)
        out[CM_BAL] = f"{balance:.2f}"
        updated.append(out)
        accounts_processed += 1
        m_idx += 1

    return updated, error_lines, trans_applied, trans_errors, accounts_processed


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def run_reconciliation(
    master_path: str,
    trans_path: str,
    output_dir: str,
    log_callback: LogFn | None = None,
) -> tuple:
    """
    Execute the full bank-account reconciliation pipeline.

    Steps:
        1. File-existence validation for both inputs.
        2. CSV loading.
        3. Row-level validation (field count, numeric types).
        4. Shell sort of both lists by account number.
        5. Master-Transaction merge to compute new balances with interest.
        6. Write updated master CSV and error report to output_dir.

    Parameters
    ----------
    master_path   : str
        Absolute path to the customer-master CSV/TXT file.
    trans_path    : str
        Absolute path to the transaction CSV/TXT file.
    output_dir    : str
        Absolute path to a writable directory for output files.
    log_callback  : callable(str) | None
        Optional function called with each progress message.

    Returns
    -------
    On success:
        ("OK", "", accounts, transactions_applied, total_errors,
         master_out_path, errors_out_path)

    On failure:
        ("ERROR", human-readable-reason, 0, 0, 0, "", "")
    """
    def log(msg: str) -> None:
        """Forward msg to caller's log_callback if one was supplied."""
        if log_callback:
            log_callback(msg)

    failure = ("ERROR", "", 0, 0, 0, "", "")

    # --- Step 1: file-level validation ---
    for label, path in (("Customer master", master_path), ("Transaction", trans_path)):
        ok, err = validate_file(path)
        if not ok:
            failure = ("ERROR", f"{label} file error: {err}", 0, 0, 0, "", "")
            return failure
    log("Files validated — both input files exist.")

    # --- Step 2: load raw rows ---
    raw_master = load_csv(master_path)
    raw_trans  = load_csv(trans_path)
    log(f"Loaded {len(raw_master)} master rows and {len(raw_trans)} transaction rows.")

    # --- Step 3: row-level validation ---
    master, master_errors = _validate_master(raw_master)
    trans,  trans_fmt_errs = _validate_transactions(raw_trans)

    for e in master_errors:
        log(f"  Master validation: {e}")
    for e in trans_fmt_errs:
        log(f"  Transaction validation: {e}")

    if not master:
        return ("ERROR", "No valid master records found after validation.", 0, 0, 0, "", "")

    log(
        f"Validation complete — {len(master)} master records and "
        f"{len(trans)} transaction records accepted."
    )

    # --- Step 4: Shell sort both lists by account number ---
    _shell_sort(master, CM_ACCT)
    _shell_sort(trans,  TR_ACCT)
    log("Records sorted by account number (Shell sort).")

    # --- Step 5: Master-Transaction merge ---
    updated, proc_errors, applied, t_errors, accounts = _process_accounts(master, trans)
    all_errors = master_errors + trans_fmt_errs + proc_errors
    log(
        f"Processing complete — {accounts} accounts processed, "
        f"{applied} transactions applied, {len(all_errors)} total errors."
    )

    # --- Step 6: write output files ---
    try:
        os.makedirs(output_dir, exist_ok=True)
        out_master = os.path.join(output_dir, OUTPUT_MASTER)
        out_errors = os.path.join(output_dir, OUTPUT_ERRORS)
        write_csv(out_master, updated, header=OUTPUT_MASTER_HEADER)
        write_error_report(out_errors, all_errors)
    except OSError as exc:
        return ("ERROR", f"Failed to write output files: {exc}", 0, 0, 0, "", "")

    log(f"Updated master written  → {out_master}")
    log(f"Error report written    → {out_errors}")
    log("Reconciliation completed successfully.")

    return ("OK", "", accounts, applied, len(all_errors), out_master, out_errors)
