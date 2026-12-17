# crm_mock_server.py
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

CRM_DB = {"contacts": [], "deals": []}

class MockCRMHandler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.send_json({"status": "CRM Mock Server is running", "database": CRM_DB})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        payload = json.loads(raw) if raw else {}
        method = self.path.strip("/").split("/")[-1].replace(".json", "")
        fields = payload.get("filter", payload.get("fields", payload))

        if method == "crm.contact.list":
            phone = fields.get("PHONE")
            found = [c for c in CRM_DB["contacts"] if c.get("PHONE") == phone]
            self.send_json({"result": found})
        elif method == "crm.contact.add":
            new_id = len(CRM_DB["contacts"]) + 1
            record = {"ID": new_id, **fields}
            CRM_DB["contacts"].append(record)
            print(f"[CRM] Создан контакт ID={new_id}: {record}", flush=True)
            self.send_json({"result": new_id})
        elif method == "crm.deal.add":
            new_id = len(CRM_DB["deals"]) + 1
            record = {"ID": new_id, **fields}
            CRM_DB["deals"].append(record)
            print(f"[CRM] Создана сделка ID={new_id}: {record}", flush=True)
            self.send_json({"result": new_id})
        else:
            self.send_json({"error": f"Unknown method: {method}"}, 404)

if __name__ == "__main__":
    host, port = "127.0.0.1", 8080
    print(f"Эмулятор CRM запущен: http://{host}:{port}/rest/1/test/", flush=True)
    HTTPServer((host, port), MockCRMHandler).serve_forever()
