import json
def read_matrix(source):
    with open(source, "r", encoding="utf-8") as f:
        return json.load(f)
def build_input_json(n, m, matrix):
    return {"n": n, "m": m, "matrix": matrix}