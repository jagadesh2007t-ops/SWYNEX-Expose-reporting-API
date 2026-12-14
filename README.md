# Task 03: Expose Reporting API

## Overview
This project provides a local Python HTTP Reporting API (`api.py`) that reads validated invoice records from `working-data.csv`, groups transactions by `customer_code`, and returns exact financial summaries in JSON format while validating incoming requests.

## Project Files
- `api.py` — Standalone Python reporting server built with `http.server` and the `decimal` module.
- `working-data.csv` — Working copy of the 160-row invoice dataset (`invoice_id`, `date`, `customer_code`, `quantity`, `unit_price`, `tax_rate`).
- `validation-template.csv` — Test log documenting normal, missing-input, and constraint-violation test cases.
- `README.md` — Project setup, usage, and implementation notes.

## How to Run
1. Open a terminal in the project folder.
2. Start the local API server:
   ```bash
   py api.py
   ```
3. The server runs locally at `http://127.0.0.1:8000` (press `Ctrl+C` in the terminal to stop it).

## API Endpoints
- **`GET /summary?customer=<customer_code>`**
  - Returns the aggregated summary (`invoice_count`, `total_quantity`, `subtotal`, `total_tax`, `grand_total`) for a valid `customer_code`.
- **`GET /summaries`**
  - Returns a JSON list of summary reports for all valid customers in the dataset.

## Data Integrity & Error Handling
- **Exact Financial Math:** Uses Python's `Decimal` module (`ROUND_HALF_UP` to 2 decimal places) to calculate subtotals, taxes (`tax_rate / 100`), and grand totals without floating-point errors.
- **No Silent Guesses:** Rows with missing fields or non-positive quantities are skipped rather than defaulted to zero.
- **Input Validation:**
  - Returns **`400 Bad Request`** when the `customer` query parameter is missing or empty.
  - Returns **`404 Not Found`** when the requested `customer_code` does not exist in the dataset or an invalid endpoint path is called.

## Summary of Changes
- Built `api.py` using Python's built-in standard library (`csv`, `json`, `decimal`, `http.server`, `urllib.parse`) so no external dependencies are required.
- Tested and verified all three validation scenarios (`T01` valid customer, `T02` missing parameter, `T03` unknown customer ID) and recorded proof in `validation-template.csv`.
