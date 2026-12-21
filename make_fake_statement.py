"""
make_fake_statement.py
Creates a fake OPay-style wallet statement PDF using made-up data.
Use it to test opay_parser.py without any real customer information.

Usage:
    pip install reportlab
    python make_fake_statement.py
"""

from decimal import Decimal

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

PAGE_HEIGHT = A4[1]
FONT = "Helvetica"
SIZE = 7
ROW_SPACING = 22
ROWS_PER_PAGE = 10

# Left edge (x position) of each column. These match opay_parser.py.
X = {
    "time": 62,
    "value_date": 127,
    "description": 175,
    "debit": 310,
    "credit": 348,
    "balance": 386,
    "channel": 428,
    "reference": 482,
}

HEADERS = {
    "time": "Time",
    "value_date": "Value Date",
    "description": "Description",
    "debit": "Debit",
    "credit": "Credit",
    "balance": "Balance",
    "channel": "Channel",
    "reference": "Reference",
}

D = Decimal

# (description, debit, credit, channel). All names and amounts are made up.
TRANSACTIONS = [
    ("Transfer to Test One", D("5000.00"), None, "Mobile"),
    ("Airtime Purchase", D("1000.00"), None, "Mobile"),
    ("Received from Test Two", None, D("20000.00"), "Mobile"),
    ("Data Purchase", D("2500.00"), None, "Mobile"),
    ("Transfer to Test Three", D("7500.00"), None, "Mobile"),
    ("Received from Test Four", None, D("15000.00"), "Mobile"),
    ("Electricity Bill", D("10000.00"), None, "Mobile"),
    ("POS Payment", D("3200.50"), None, "POS"),
    ("Received from Test Five", None, D("40000.00"), "Mobile"),
    ("Transfer to Test Six", D("12000.00"), None, "Mobile"),
    ("Airtime Purchase", D("500.00"), None, "Mobile"),
    ("Received from Test Seven", None, D("10000.00"), "Mobile"),
    ("Transfer to Test Eight", D("20000.00"), None, "Mobile"),
    ("Data Purchase", D("1500.00"), None, "Mobile"),
    ("Cable TV", D("4500.00"), None, "Mobile"),
    ("Received from Test Nine", None, D("25000.00"), "Mobile"),
    ("POS Payment", D("8750.25"), None, "POS"),
    ("Transfer to Test Ten", D("15000.00"), None, "Mobile"),
    ("Received from Test Eleven", None, D("5000.00"), "Mobile"),
    ("Airtime Purchase", D("2000.00"), None, "Mobile"),
]


def money(value):
    return f"{value:,.2f}"


def build_rows():
    balance = D("50000.00")
    rows = []
    for i, (desc, debit, credit, channel) in enumerate(TRANSACTIONS, start=1):
        if debit:
            balance -= debit
        if credit:
            balance += credit
        rows.append({
            "time": f"{9 + i // 6:02d}:{(i * 7) % 60:02d}:{(i * 13) % 60:02d}",
            "value_date": f"2026-10-{i:02d}",
            "description": desc,
            "debit": money(debit) if debit else "--",
            "credit": money(credit) if credit else "--",
            "balance": money(balance),
            "channel": channel,
            "reference": f"FAKE{i:010d}",
        })
    return rows


def draw_page(pdf, rows):
    pdf.setFont(FONT, SIZE)
    pdf.drawString(X["time"], PAGE_HEIGHT - 50,
                   "FAKE OPay Wallet Statement - made-up data for testing only")
    for key, text in HEADERS.items():
        pdf.drawString(X[key], PAGE_HEIGHT - 80, text)
    y = PAGE_HEIGHT - 110
    for row in rows:
        for key in X:
            pdf.drawString(X[key], y, row[key])
        y -= ROW_SPACING


def main():
    rows = build_rows()
    pdf = canvas.Canvas("fake_statement.pdf", pagesize=A4)
    for start in range(0, len(rows), ROWS_PER_PAGE):
        draw_page(pdf, rows[start:start + ROWS_PER_PAGE])
        pdf.showPage()
    pdf.save()
    print("Created fake_statement.pdf with", len(rows), "transactions")


if __name__ == "__main__":
    main()
