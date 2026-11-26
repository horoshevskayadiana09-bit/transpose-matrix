from modules.input_module import read_matrix, build_input_json
from modules.processing_module import transpose
from modules.output_module import render
from integration.json_bus import JsonBus
def run(source, use_stubs=False):
    bus = JsonBus()
    raw = read_matrix(source)
    input_payload = build_input_json(raw["n"], raw["m"], raw["matrix"])
    bus.send("input", input_payload)
    if use_stubs:
        from tests.stub_processing import stub_transpose
        result_payload = stub_transpose(input_payload)
    else:
        result_payload = transpose(bus.receive("input"))
    bus.send("result", result_payload)

    if use_stubs:
        from tests.stub_output import stub_render
        output_payload = stub_render(result_payload)
    else:
        output_payload = render(bus.receive("result"))
    bus.send("output", output_payload)

    print(output_payload["rendered"])
    return output_payload
if __name__ == "__main__":
    (run("tests/sample_matrix.json"))