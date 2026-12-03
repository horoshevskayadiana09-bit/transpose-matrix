import sqlite3
import json
conn = sqlite3.connect('matrix.db')
cursor = conn.cursor()
def create_tables():
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT
    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS operations (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        date TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS matrices (
        id INTEGER PRIMARY KEY,
        operation_id INTEGER,
        original TEXT,
        result TEXT,
        FOREIGN KEY(operation_id) REFERENCES operations(id)
    )''')
    conn.commit()
def save_result(user_name, original_matrix, result_matrix):
    cursor.execute("INSERT OR IGNORE INTO users (name) VALUES (?)", (user_name,))
    cursor.execute("SELECT id FROM users WHERE name = ?", (user_name,))
    user_id = cursor.fetchone()[0]
    cursor.execute("INSERT INTO operations (user_id, date) VALUES (?, datetime('now'))", (user_id,))
    op_id = cursor.lastrowid
    cursor.execute("INSERT INTO matrices (operation_id, original, result) VALUES (?, ?, ?)",
                   (op_id, json.dumps(original_matrix), json.dumps(result_matrix)))
    conn.commit()
    print("Данные успешно сохранены в БД!")
def show_history():
    cursor.execute('''
        SELECT users.name, operations.date, matrices.original, matrices.result 
        FROM matrices
        JOIN operations ON matrices.operation_id = operations.id
        JOIN users ON operations.user_id = users.id
    ''')
    print("--- История операций ---")
    for row in cursor.fetchall():
        print(f"Пользователь: {row[0]} | Дата: {row[1]}")
        print(f"Вход: {row[2]} -> Результат: {row[3]}\n")