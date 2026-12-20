# Naija Bank Statement Parser

Open-source Python toolkit that converts Nigerian bank statement PDFs into clean, formatted Excel workbooks.

## Why this exists

Nigerian bank statements come as PDFs with no standard layout. Column positions shift between pages, rows split across page breaks, and some files hold several accounts in one PDF. Freelancers, small businesses and accountants often retype these by hand. This project automates that work.

## Status

Early version. Currently supports OPay wallet statements. Support for Moniepoint, GTBank, FirstBank and Union Bank is planned.

## Features

- Reads statement PDFs with pdfplumber
- Groups words into transaction rows using column positions
- Runs a running-balance check: previous balance minus debit plus credit must equal the next balance
- Writes a formatted Excel file with real numbers, not text

## Install

pip install -r requirements.txt

## Usage

python opay_parser.py statement.pdf output.xlsx

The script prints whether the balance check passed.

## Privacy

Never upload real statements to this repository. Use only fake or anonymised sample data. PDF and Excel files are ignored by git on purpose.

## Roadmap

- Add parsers for more Nigerian banks
- Handle multi-account PDFs such as wallet plus savings
- Handle rows that split across page breaks
- Add automated tests using synthetic statements
- Add a simple command-line tool for non-programmers

## Contributing

Issues and pull requests are welcome, especially sample layouts from other banks, with all personal data removed.

## License

MIT
