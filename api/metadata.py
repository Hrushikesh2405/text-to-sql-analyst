import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "real_ecommerce.db")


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


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        response_bytes = json.dumps(get_dashboard_metadata()).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()
        self.wfile.write(response_bytes)