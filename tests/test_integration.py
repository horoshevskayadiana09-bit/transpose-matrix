import pytest
from main import run
def test_run_correct_matrix(tmp_path):
    test_file = tmp_path / "matrix_2x2.json"
    test_file.write_text('{"n": 2, "m": 2, "matrix": [[1, 2], [3, 4]]}', encoding='utf-8')
    result = run(str(test_file))
    assert result is not None
def test_run_1x1_matrix(tmp_path):
    test_file = tmp_path / "matrix_1x1.json"
    test_file.write_text('{"n": 1, "m": 1, "matrix": [[5]]}', encoding='utf-8')
    result = run(str(test_file))
    assert result is not None