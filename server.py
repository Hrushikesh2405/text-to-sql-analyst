import json
import os
import sqlite3
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from main import TextToSQLAnalyst

DB_PATH = "real_ecommerce.db"
analyst = TextToSQLAnalyst(db_name=DB_PATH)

def get_dashboard_metadata():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    table_names = [row[0] for row in cursor.fetchall()]

    schema_info = []
    total_records = 0
    for t in table_names:
        cursor.execute(f'SELECT COUNT(*) FROM "{t}"')
        count = cursor.fetchone()[0]
        total_records += count
        cursor.execute(f'PRAGMA table_info("{t}")')
        cols = [f"{col[1]} ({col[2]})" for col in cursor.fetchall()]
        schema_info.append({"table": t, "rows": count, "columns": cols})

    kpis = {
        "total_records": total_records,
        "table_count": len(table_names),
        "total_orders": 0,
        "total_customers": 0,
        "total_revenue": 0.0,
        "total_profit": 0.0
    }

    try:
        if "orders" in table_names:
            cursor.execute("SELECT COUNT(*) FROM orders")
            kpis["total_orders"] = cursor.fetchone()[0]
        if "customers" in table_names:
            cursor.execute("SELECT COUNT(*) FROM customers")
            kpis["total_customers"] = cursor.fetchone()[0]
        if "order_items" in table_names:
            cursor.execute("PRAGMA table_info(order_items)")
            oi_cols = [c[1] for c in cursor.fetchall()]
            rev_col = next((c for c in ["total_price", "revenue", "subtotal", "item_total", "price"] if c in oi_cols), None)
            prof_col = next((c for c in ["profit", "net_profit", "margin"] if c in oi_cols), None)
            if rev_col:
                cursor.execute(f'SELECT COALESCE(SUM("{rev_col}"), 0) FROM order_items')
                kpis["total_revenue"] = round(cursor.fetchone()[0], 2)
            if prof_col:
                cursor.execute(f'SELECT COALESCE(SUM("{prof_col}"), 0) FROM order_items')
                kpis["total_profit"] = round(cursor.fetchone()[0], 2)
    except Exception:
        pass

    conn.close()
    return {"kpis": kpis, "schema": schema_info}

class AnalystRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="web", **kwargs)

    def send_json(self, payload, status=200):
        response_bytes = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()
        self.wfile.write(response_bytes)

    def do_OPTIONS(self):
        self.send_json({})

    def do_GET(self):
        if self.path == "/metadata":
            self.send_json(get_dashboard_metadata())
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/ask":
            try:
                content_length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_length).decode("utf-8")
                data = json.loads(body)
                question = data.get("question", "").strip()

                if not question:
                    self.send_json({"success": False, "answer": "Please enter a question."}, status=400)
                    return

                response_data = analyst.ask(question)
                self.send_json(response_data)
            except Exception as e:
                self.send_json({"success": False, "answer": f"Server error: {str(e)}"}, status=500)
        else:
            self.send_error(404, "Endpoint not found")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    server = ThreadingHTTPServer(("0.0.0.0", port), AnalystRequestHandler)
    print(f"Executive BI Dashboard running on port {port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()