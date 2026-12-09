import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

def test_json_configs_valid():
    for p in (ROOT / "config").glob("*.json"):
        json.loads(p.read_text())

def test_theme_keys_exist_in_qml():
    theme = json.loads((ROOT / "config/theme.json").read_text())
    qml = (ROOT / "modules/core/Theme.qml").read_text()
    for k in list(theme["colors"]) + list(theme["sizes"]):
        assert f"property" in qml and f" {k}:" in qml, k
