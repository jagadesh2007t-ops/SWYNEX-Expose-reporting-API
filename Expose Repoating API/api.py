import csv
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

CSV_FILE = "working-data.csv"  # Change to "practice-data (2).csv" if not renamed


def load_and_summarize():
    summaries = {}
    with open(CSV_FILE, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cust = (row.get("customer_code") or "").strip()
            qty_raw = (row.get("quantity") or "").strip()
            price_raw = (row.get("unit_price") or "").strip()
            tax_raw = (row.get("tax_rate") or "").strip()

            # Skip incomplete or invalid rows without guessing values
            if not cust or not qty_raw or not price_raw or not tax_raw:
                continue

            try:
                qty = Decimal(qty_raw)
                price = Decimal(price_raw)
                tax_rate = Decimal(tax_raw) / Decimal("100")
                if qty <= 0 or price < 0 or tax_rate < 0:
                    continue
            except InvalidOperation:
                continue

            subtotal = qty * price
            tax_amount = subtotal * tax_rate
            total = subtotal + tax_amount

            if cust not in summaries:
                summaries[cust] = {
                    "customer_code": cust,
                    "invoice_count": 0,
                    "total_quantity": Decimal("0"),
                    "subtotal": Decimal("0"),
                    "total_tax": Decimal("0"),
                    "grand_total": Decimal("0"),
                }

            summaries[cust]["invoice_count"] += 1
            summaries[cust]["total_quantity"] += qty
            summaries[cust]["subtotal"] += subtotal
            summaries[cust]["total_tax"] += tax_amount
            summaries[cust]["grand_total"] += total

    # Format Decimal totals cleanly to 2 decimal places
    for cust, data in summaries.items():
        data["total_quantity"] = int(data["total_quantity"])
        data["subtotal"] = str(data["subtotal"].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        data["total_tax"] = str(data["total_tax"].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        data["grand_total"] = str(data["grand_total"].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    return summaries


class ReportingAPIHandler(BaseHTTPRequestHandler):
    def send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload, indent=2).encode("utf-8"))

    def do_GET(self):
        parsed_url = urlparse(self.path)

        if parsed_url.path == "/summary":
            params = parse_qs(parsed_url.query)
            customer = params.get("customer", [""])[0].strip()

            # T02: Missing or empty input check
            if not customer:
                self.send_json(400, {"error": "Missing required 'customer' query parameter."})
                return

            summaries = load_and_summarize()

            # T03: Constraint violation / unknown customer check
            if customer not in summaries:
                self.send_json(404, {"error": f"Customer '{customer}' not found or has no valid records."})
                return

            # T01: Valid summary response
            self.send_json(200, summaries[customer])

        elif parsed_url.path == "/summaries":
            # Optional endpoint to view all customers at once
            summaries = load_and_summarize()
            self.send_json(200, {"customers": list(summaries.values())})

        else:
            self.send_json(404, {"error": "Endpoint not found. Use /summary?customer=<customer_code>"})


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), ReportingAPIHandler)
    print("Reporting API running at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop the server.")
    server.serve_forever()
