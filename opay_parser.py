"""
opay_parser.py
Convert an OPay wallet statement PDF into an Excel workbook.

Usage:
    python opay_parser.py statement.pdf output.xlsx
"""

import re
import sys
from decimal import Decimal

import pdfplumber
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

# Column boundaries (x positions) for the OPay wallet table.
# These are starting values and may need adjusting per statement.
COLUMNS = [
    ("time", 60, 125),
    ("value_date", 125, 172),
    ("description", 172, 307),
    ("debit", 307, 345),
    ("credit", 345, 383),
    ("balance", 383, 422),
    ("channel", 422, 478),
    ("reference", 478, 580),
]

MONEY = re.compile(r"^-?[\d,]+\.\d{2}$")
ROW_GAP = 15  # vertical gap in points that separates two transactions


def to_number(text):
    """Turn '1,234.50' into a Decimal. Return None if empty."""
    text = (text or "").replace(",", "").strip()
    if not text or text == "--":
        return None
    return Decimal(text)


def bucket(word):
    """Return the column name a word belongs to, based on its x position."""
    for name, left, right in COLUMNS:
        if left <= word["x0"] < right:
            return name
    return None


def read_rows(pdf_path):
    """Read every page and group words into transaction rows."""
    rows = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words(keep_blank_chars=False)
            words.sort(key=lambda w: (round(w["top"]), w["x0"]))
            current, last_top = None, None
            for w in words:
                col = bucket(w)
                if col is None:
                    continue
                if last_top is None or w["top"] - last_top > ROW_GAP:
                    if current:
                        rows.append(current)
                    current = {name: "" for name, _, _ in COLUMNS}
                current[col] = (current[col] + " " + w["text"]).strip()
                last_top = w["top"]
            if current:
                rows.append(current)
    return rows


def keep_transactions(rows):
    """Keep only rows that look like real transactions (they have a balance)."""
    return [r for r in rows if MONEY.match(r["balance"].replace(" ", ""))]


def check_balances(rows):
    """Running balance check: previous - debit + credit should equal balance."""
    problems = []
    for i in range(1, len(rows)):
        prev = to_number(rows[i - 1]["balance"])
        debit = to_number(rows[i]["debit"]) or Decimal(0)
        credit = to_number(rows[i]["credit"]) or Decimal(0)
        bal = to_number(rows[i]["balance"])
        if prev is not None and bal is not None and prev - debit + credit != bal:
            problems.append(i + 1)
    return problems


def write_excel(rows, out_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Transactions"
    headers = ["Time", "Value Date", "Description", "Debit", "Credit",
               "Balance", "Channel", "Reference"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F3864")

    yellow = PatternFill("solid", fgColor="FFF9C4")
    for r in rows:
        ws.append([
            r["time"], r["value_date"], r["description"],
            float(to_number(r["debit"]) or 0),
            float(to_number(r["credit"]) or 0),
            float(to_number(r["balance"]) or 0),
            r["channel"], r["reference"],
        ])
    for row in ws.iter_rows(min_row=2, min_col=4, max_col=6):
        for cell in row:
            cell.number_format = "#,##0.00"
            cell.fill = yellow

    for col, width in zip("ABCDEFGH", [20, 14, 40, 14, 14, 16, 14, 28]):
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"
    wb.save(out_path)


def main():
    if len(sys.argv) != 3:
        print("Usage: python opay_parser.py statement.pdf output.xlsx")
        sys.exit(1)
    rows = keep_transactions(read_rows(sys.argv[1]))
    bad = check_balances(rows)
    if bad:
        print("Balance check failed on rows:", bad[:20])
    else:
        print("Balance check passed for all", len(rows), "rows")
    write_excel(rows, sys.argv[2])
    print("Saved", sys.argv[2])


if __name__ == "__main__":
    main()
