"""Player preferences saved between sessions."""

import json
from contextlib import suppress
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path

from orbit_coins.services.storage import user_data_file

VOLUME_STEPS = 10


@dataclass(frozen=True)
class Settings:
    """Volumes run from 0 to VOLUME_STEPS."""

    music_volume: int = 6
    sound_volume: int = 8
    fullscreen: bool = False


def _settings_file() -> Path:
    return user_data_file("settings.json")


def load_settings() -> Settings:
    """Read saved preferences, falling back to defaults for anything missing."""
    try:
        saved = json.loads(_settings_file().read_text())
    except (OSError, ValueError):
        return Settings()
    if not isinstance(saved, dict):
        return Settings()
    defaults = Settings()
    values = {}
    for field in fields(Settings):
        default = getattr(defaults, field.name)
        value = saved.get(field.name, default)
        if isinstance(default, bool):
            values[field.name] = value if isinstance(value, bool) else default
        else:
            values[field.name] = _volume(value, default)
    return Settings(**values)


def _volume(value: object, default: int) -> int:
    try:
        return min(VOLUME_STEPS, max(0, int(value)))
    except (ValueError, TypeError):
        return default


def save_settings(settings: Settings) -> None:
    """Write preferences to disk, ignoring a read-only location."""
    with suppress(OSError):
        settings_file = _settings_file()
        settings_file.parent.mkdir(parents=True, exist_ok=True)
        settings_file.write_text(json.dumps(asdict(settings)))


class SettingsStore:
    """The current preferences, saved whenever they change."""

    def __init__(self) -> None:
        self.current = load_settings()

    def change(self, **changes: int | bool) -> Settings:
        """Apply and save new values."""
        self.current = replace(self.current, **changes)
        save_settings(self.current)
        return self.current


_STORE: SettingsStore | None = None


def settings_store() -> SettingsStore:
    """The shared preferences, loaded on first use."""
    global _STORE
    if _STORE is None:
        _STORE = SettingsStore()
    return _STORE
