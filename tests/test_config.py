import json

import pytest

from framework.config import resolve_config


@pytest.mark.parametrize(
    "key,value",
    [
        ("cases", []),
        ("cases", "bad\x00path"),
        ("predictions", " "),
        ("baseline", None),
        ("metric", {}),
        ("minimum", True),
        ("minimum", -0.1),
        ("minimum", 1.1),
        ("minimum", "0.5"),
        ("minimum", None),
    ],
)
def test_invalid_settings(tmp_path, key, value):
    config = tmp_path / "config.json"
    settings = {"cases": "cases.json", "predictions": "run.json", "metric": "custom"}
    settings[key] = value
    config.write_text(json.dumps(settings))
    with pytest.raises(ValueError, match=key.capitalize() if key == "minimum" else key):
        resolve_config(config, {}, {"custom"})
