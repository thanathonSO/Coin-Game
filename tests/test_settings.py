import pytest

from orbit_coins.services import settings
from orbit_coins.services.settings import Settings, SettingsStore, load_settings


@pytest.fixture
def settings_file(monkeypatch, tmp_path):
    path = tmp_path / "settings.json"
    monkeypatch.setattr(settings, "_settings_file", lambda: path)
    return path


@pytest.mark.usefixtures("settings_file")
def test_missing_file_gives_defaults():
    assert load_settings() == Settings()


@pytest.mark.usefixtures("settings_file")
def test_changes_are_saved_and_read_back():
    store = SettingsStore()
    store.change(music_volume=3, fullscreen=True)

    assert load_settings() == Settings(music_volume=3, sound_volume=8, fullscreen=True)


def test_bad_values_fall_back_or_are_clamped(settings_file):
    settings_file.write_text(
        '{"music_volume": 99, "sound_volume": "loud", "fullscreen": 1}'
    )

    loaded = load_settings()

    assert loaded.music_volume == 10
    assert loaded.sound_volume == Settings().sound_volume
    assert loaded.fullscreen is False
