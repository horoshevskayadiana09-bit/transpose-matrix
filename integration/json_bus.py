import json
import os
class JsonBus:
    def __init__(self, workdir="integration/.bus"):
        self.workdir = workdir
        os.makedirs(self.workdir, exist_ok=True)
    def send(self, topic, payload):
        path = os.path.join(self.workdir, topic + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return path
    def receive(self, topic):
        path = os.path.join(self.workdir, topic + ".json")
        if not os.path.exists(path):
            raise FileNotFoundError("Нет сообщения в топике " + topic)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)