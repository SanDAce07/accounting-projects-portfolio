"""
config/constants.py — All shared constants for the Bank Reconciliation System.

Covers:
    - Business rules  (interest rate, transaction codes)
    - File column indices  (customer master, transactions)
    - Output file names and CSV header
    - UI colour palette (WCAG AA verified)
    - UI typography point sizes
"""

# ---------------------------------------------------------------------------
# Business constants
# ---------------------------------------------------------------------------

INTEREST_RATE = 0.00025          # 0.025 % per period applied to positive balances
DEPOSIT_CODE  = "DEP"            # Transaction type code identifying a deposit

OUTPUT_MASTER = "updated_customers.csv"   # New-master output filename
OUTPUT_ERRORS = "error_report.txt"        # Error/orphan report filename

# ---------------------------------------------------------------------------
# Customer-master CSV column indices
# (AccountNo, LastName, FirstName, Addr1, Addr2, City, State, Zip, Balance)
# ---------------------------------------------------------------------------

CM_ACCT    = 0    # Account number (sort key)
CM_LNAME   = 1    # Last name
CM_FNAME   = 2    # First name
CM_BAL     = 8    # Current balance
CM_MIN_LEN = 9    # Minimum number of fields required per row

OUTPUT_MASTER_HEADER = [
    "AccountNo", "LastName", "FirstName",
    "Address1", "Address2", "City", "State", "Zip", "Balance",
]

# ---------------------------------------------------------------------------
# Transaction CSV column indices
# (AccountNo, Date, Amount, Type)
# ---------------------------------------------------------------------------

TR_ACCT    = 0    # Account number (links to master)
TR_DATE    = 1    # Transaction date
TR_AMT     = 2    # Dollar amount
TR_TYPE    = 3    # "DEP" for deposit; check number string for withdrawal
TR_MIN_LEN = 4    # Minimum number of fields required per row

# ---------------------------------------------------------------------------
# UI colour palette — WCAG AA contrast verified
# ---------------------------------------------------------------------------

C_BG           = "#F0F4F8"    # Window background
C_PANEL        = "#FFFFFF"    # Card background
C_PANEL_ALT    = "#F8FAFC"    # Alternate panel / summary strip
C_ACCENT       = "#1B3A6B"    # Navy — header / footer bar
C_ACCENT_LIGHT = "#2563EB"    # Mid-blue — step strip / primary button
C_ACCENT_HOVER = "#1D4ED8"    # Darker blue for hover state
C_GOLD         = "#B45309"    # Amber — accent stripe on header
C_BORDER       = "#CBD5E1"    # Default border
C_BORDER_FOCUS = "#2563EB"    # Focused entry border
C_BORDER_OK    = "#16A34A"    # Valid-path border (green)
C_BORDER_ERR   = "#DC2626"    # Invalid-path border (red)
C_TEXT         = "#0F172A"    # Primary text
C_TEXT_SEC     = "#475569"    # Secondary / description text
C_TEXT_MUTED   = "#94A3B8"    # Placeholder / muted hint text
C_BTN_SEC      = "#E2E8F0"    # Secondary button background
C_BTN_SEC_H    = "#CBD5E1"    # Secondary button hover
C_BTN_DANGER   = "#DC2626"    # Danger button background
C_BTN_DANGER_H = "#B91C1C"    # Danger button hover

# Log panel colours
C_LOG_BG   = "#0F172A"    # Dark terminal background
C_LOG_TEXT = "#E2E8F0"    # Default log text
C_LOG_ALT  = "#1E293B"    # Alternating row background
C_LOG_TS   = "#64748B"    # Timestamp colour
C_LOG_OK   = "#4ADE80"    # Success / OK messages
C_LOG_ERR  = "#F87171"    # Error messages
C_LOG_INFO = "#60A5FA"    # Informational messages

# Status banner colours
C_STATUS_INFO  = "#DBEAFE"
C_STATUS_OK    = "#DCFCE7"
C_STATUS_WARN  = "#FEF3C7"
C_STATUS_ERR   = "#FEE2E2"

# ---------------------------------------------------------------------------
# UI typography — explicit point sizes for cross-platform consistency
# ---------------------------------------------------------------------------

FS_TITLE   = 18   # Main window title
FS_STEP    = 10   # Step-strip labels
FS_SECTION = 12   # Card section headers
FS_LABEL   = 10   # Field labels
FS_BODY    = 9    # Body / description text
FS_ENTRY   = 10   # Entry widget text
FS_BUTTON  = 9    # Button labels
FS_MONO    = 9    # Log panel monospace text
FS_FOOTER  = 9    # Footer bar text
