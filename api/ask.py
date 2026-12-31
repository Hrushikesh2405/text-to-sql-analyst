import json
import os
import sys
from http.server import BaseHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from main import TextToSQLAnalyst

DB_PATH = os.path.join(BASE_DIR, "real_ecommerce.db")
analyst = TextToSQLAnalyst(db_name=DB_PATH)


class handler(BaseHTTPRequestHandler):
    def send_json(self, payload, status=200):
        response_bytes = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()
        self.wfile.write(response_bytes)

    def do_OPTIONS(self):
        self.send_json({})

    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"
            data = json.loads(body)
            question = data.get("question", "").strip()

            if not question:
                self.send_json({"success": False, "answer": "Please enter a question."}, status=400)
                return

            response_data = analyst.ask(question)
            self.send_json(response_data)
        except Exception as e:
            self.send_json({"success": False, "answer": f"Server error: {str(e)}"}, status=500)