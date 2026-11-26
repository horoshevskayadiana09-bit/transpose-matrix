def stub_transpose(payload):
    return {
        "n": payload["n"],
        "m": payload["m"],
        "matrix": payload["matrix"],
        "op": "transpose",
        "stub": True,
    }