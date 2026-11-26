def render(payload):
    n = payload["n"]
    m = payload["m"]
    matrix = payload["matrix"]
    lines = []
    for row in matrix:
        parts = []
        for x in row:
            parts.append(f"{float(x):8.2f}")
        lines.append(" ".join(parts))
    rendered = "Матрица {}×{}:\n{}".format(n, m, "\n".join(lines))
    return {
        "n": n,
        "m": m,
        "matrix": matrix,
        "op": payload.get("op", "transpose"),
        "rendered": rendered,
    }