from database import create_tables, save_result, show_history
create_tables()
save_result("Диана", [[1, 2], [3, 4]], [[1, 3], [2, 4]])
save_result("Диана", [[5]], [[5]])
show_history()