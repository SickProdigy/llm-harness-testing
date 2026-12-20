import json
from pathlib import Path


def load_settings(path):
    if path is None:
        return {}
    return json.loads(Path(path).read_text())
