import sqlite3
import json
# БАЗА ЗНАНИЙ (Продукционная модель)
RULES = [
    {
        "id": "R1",
        "desc": "Матрица 1x1",
        "cond": lambda f: f.get('n') == 1 and f.get('m') == 1,
        "result": "Рекомендуется простое копирование (матрица слишком мала)."
    },
    {
        "id": "R2",
        "desc": "Матрица квадратная и целочисленная",
        "cond": lambda f: f.get('is_square') and f.get('is_int'),
        "result": "Рекомендуется быстрое транспонирование (оптимизировано для int)."
    },
    {
        "id": "R3",
        "desc": "Матрица квадратная, но вещественная",
        "cond": lambda f: f.get('is_square') and not f.get('is_int'),
        "result": "Рекомендуется транспонирование с плавающей точкой (float)."
    },
    {
        "id": "R4",
        "desc": "Матрица прямоугольная",
        "cond": lambda f: not f.get('is_square'),
        "result": "Рекомендуется стандартное транспонирование (прямоугольная матрица)."
    },
    {
        "id": "R5",
        "desc": "В матрице есть нули",
        "cond": lambda f: f.get('has_zeros'),
        "result": "Рекомендуется проверить матрицу на разреженность."
    },
    {
        "id": "R6",
        "desc": "Матрица большая (n >= 10)",
        "cond": lambda f: f.get('n', 0) >= 10,
        "result": "Рекомендуется использовать NumPy для ускорения обработки."
    }
]
def run_expert_system(facts):
    """Принимает факты, возвращает рекомендации и объяснения."""
    recommendations = []
    applied_rules = []
    for rule in RULES:
        if rule["cond"](facts):
            recommendations.append(rule["result"])
            applied_rules.append(f"Сработало {rule['id']} ({rule['desc']}) -> {rule['result']}")

    if not recommendations:
        recommendations.append("Стандартная обработка (специфических правил не найдено).")
        applied_rules.append("Правила не сработали, используется базовый алгоритм.")
    return recommendations, applied_rules
# АНАЛИЗ МАТРИЦЫ
def analyze_matrix(matrix):
    n = len(matrix)
    m = len(matrix[0]) if n > 0 else 0
    return {
        "n": n,
        "m": m,
        "is_square": n == m,
        "is_int": all(isinstance(x, int) for row in matrix for x in row),
        "has_zeros": any(x == 0 for row in matrix for x in row)
    }
# ИНТЕГРАЦИЯ С ЛР №5 (Чтение из matrix.db)
def get_matrix_from_db():
    """Достает последнюю матрицу из базы данных, созданной в ЛР №5."""
    try:
        conn = sqlite3.connect('matrix.db')
        cursor = conn.cursor()
        cursor.execute("SELECT original FROM matrices ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        conn.close()

        if row:
            return json.loads(row[0])
        else:
            return None
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")
        return None
# ГЛАВНОЕ МЕНЮ
def main():
    print("Экспертная система: Обработка матриц (Уровень 2)")
    print("1. Ввести матрицу вручную")
    print("2. Загрузить последнюю матрицу из БД (ЛР №5)")
    choice = input("Выберите действие: ")
    matrix = None
    if choice == '1':
        raw = input("Введите матрицу (например: 1,2,3;4,5,6): ")
        try:
            matrix = [[int(x) for x in row.split(',')] for row in raw.split(';')]
        except:
            print("Ошибка ввода.")
            return
    elif choice == '2':
        matrix = get_matrix_from_db()
        if matrix is None:
            print("В базе данных нет матриц. Сначала поработайте в ЛР №5.")
            return
        print(f"Загружена матрица из БД: {matrix}")
    else:
        print("Неверный выбор.")
        return
    # Формируем факты на основе матрицы
    facts = analyze_matrix(matrix)
    print(f"\nФакты о матрице: {facts}")
    # Запускаем ЭС
    recs, rules = run_expert_system(facts)
    print("\nРекомендации ")
    for r in recs:
        print(f"-> {r}")
    print("\n Объяснение вывода (сработавшие правила)")
    for r in rules:
        print(f"* {r}")
if __name__ == "__main__":
    main()