# crm_client.py — интеграция системы обработки матриц с Битрикс24
import json
import logging
import sqlite3
from pathlib import Path
import requests

logging.basicConfig(
    filename="crm_sync.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8"
)

def load_config(path="config.json"):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)["crm_webhook_url"].rstrip("/")

def call_crm_method(webhook_url, method, payload):
    url = f"{webhook_url}/{method}.json"
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        logging.info("Операция %s выполнена успешно", method)
        return result
    except (requests.RequestException, ValueError) as error:
        logging.error("Ошибка операции %s: %s", method, error)
        print(f"[Ошибка CRM] {method}: {error}")
        return None

def load_matrix_from_db(db_path="matrix.db"):
    """Читает последнюю матрицу из хранилища ЛР №5 (таблица matrices, поле original)."""
    if not Path(db_path).exists():
        raise FileNotFoundError(f"Не найден файл хранилища: {db_path}")
    with sqlite3.connect(db_path) as connection:
        row = connection.execute(
            "SELECT original FROM matrices ORDER BY id DESC LIMIT 1"
        ).fetchone()
    if not row:
        raise ValueError("В таблице matrices нет сохранённых матриц")
    matrix = json.loads(row[0])
    validate_matrix(matrix)
    return matrix

def validate_matrix(matrix):
    if not isinstance(matrix, list) or not matrix or not all(isinstance(row, list) for row in matrix):
        raise ValueError("Матрица должна быть непустым двумерным списком")
    width = len(matrix[0])
    if width == 0 or any(len(row) != width for row in matrix):
        raise ValueError("Все строки матрицы должны иметь одинаковую ненулевую длину")
    for row in matrix:
        for value in row:
            if not isinstance(value, (int, float)):
                raise ValueError("Элементы матрицы должны быть числами")

def calculate_matrix_data(matrix):
    validate_matrix(matrix)
    flat = [value for row in matrix for value in row]
    transposed = [list(row) for row in zip(*matrix)]
    return {
        "rows": len(matrix),
        "columns": len(matrix[0]),
        "elements": len(flat),
        "sum": sum(flat),
        "minimum": min(flat),
        "maximum": max(flat),
        "transpose": transposed
    }

def sync_matrix_to_crm(webhook_url, matrix, client):
    """Ищет контакт по телефону, при отсутствии создаёт его, затем создаёт сделку с расчётом."""
    data = calculate_matrix_data(matrix)
    search = call_crm_method(webhook_url, "crm.contact.list", {"filter": {"PHONE": client["phone"]}})
    if search is None:
        return None
    contacts = search.get("result", [])
    if contacts:
        contact_id = contacts[0]["ID"]
        print(f"Найден существующий контакт: ID={contact_id}")
        logging.info("Дубликат контакта предотвращён: телефон %s", client["phone"])
    else:
        contact_payload = {"fields": {
            "NAME": client["name"],
            "LAST_NAME": client["last_name"],
            "PHONE": client["phone"]
        }}
        created = call_crm_method(webhook_url, "crm.contact.add", contact_payload)
        if created is None:
            return None
        contact_id = created["result"]
        print(f"Создан контакт: ID={contact_id}")

    title = f"Расчёт матрицы {data['rows']}x{data['columns']}"
    deal_payload = {"fields": {
        "TITLE": title,
        "OPPORTUNITY": float(data["sum"]),
        "CURRENCY_ID": "RUB",
        "CONTACT_ID": contact_id,
        "COMMENTS": json.dumps(data, ensure_ascii=False)
    }}
    deal = call_crm_method(webhook_url, "crm.deal.add", deal_payload)
    if deal is None:
        return None
    print(f"Создана сделка: ID={deal['result']}; сумма элементов={data['sum']}")
    return {"contact_id": contact_id, "deal_id": deal["result"], "calculation": data}

if __name__ == "__main__":
    url = load_config()
    matrix = load_matrix_from_db()
    client = {"name": "Иван", "last_name": "Петров", "phone": "+79000000001"}
    sync_matrix_to_crm(url, matrix, client)
