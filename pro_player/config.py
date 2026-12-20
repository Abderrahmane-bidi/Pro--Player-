"""Persistent user preferences for PRO PLAYER."""
from __future__ import annotations
import json
from pathlib import Path
CONFIG_DIR = Path.home() / ".pro_player"
CONFIG_FILE = CONFIG_DIR / "settings.json"
DEFAULTS = {"ram_mb": 2048, "cpu_cores": 2, "resolution": "1280x720", "gpu": "auto"}
def load_settings() -> dict:
    settings = DEFAULTS.copy()
    try:
        stored = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        if isinstance(stored, dict):
            settings.update({k: stored[k] for k in DEFAULTS if k in stored})
    except (OSError, ValueError, TypeError):
        pass
    return settings
def save_settings(settings: dict) -> None:
    safe = DEFAULTS.copy()
    safe.update({k: settings[k] for k in DEFAULTS if k in settings})
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(safe, indent=2), encoding="utf-8")
