def stub_render(payload):
    return {
        "n": payload["n"],
        "m": payload["m"],
        "matrix": payload["matrix"],
        "op": payload.get("op", "transpose"),
        "rendered": "(stub output)",
        "stub": True,
    }