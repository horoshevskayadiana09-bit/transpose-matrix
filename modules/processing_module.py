def transpose(payload):
    n = payload["n"]
    m = payload["m"]
    matrix = payload["matrix"]
    transposed = []
    for j in range(m):
        row = []
        for i in range(n):
            row.append(matrix[i][j])
        transposed.append(row)
    return {
        "n": m,
        "m": n,
        "matrix": transposed,
        "op": "transpose",
    }