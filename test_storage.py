"""Test persistence, session validation, and preference handling."""

import json

import pytest

from board import BLOCKER, BOMB
from storage import (
    DEFAULT_SETTINGS,
    load_session,
    load_settings,
    save_session,
    save_settings,
    validate_snapshot,
)


def example_state():
    """Return a representative valid state including special objects."""
    return {
        "grid": [["red", BOMB], [BLOCKER, None]],
        "level_number": 3,
        "level_score": 40,
        "total_score": 160,
        "power_ups": 1,
        "statistics": {
            "moves": 4,
            "bubbles_removed": 12,
            "bombs_used": 1,
            "power_ups_used": 0,
        },
    }


def test_save_and_load_round_trip(tmp_path):
    """Keep the board, score, statistics, and histories intact."""
    state = example_state()
    previous = example_state()
    previous["level_score"] = 20
    previous["total_score"] = 140
    path = tmp_path / "savegame.json"
    save_session(state, [previous], [state], path)
    current, undo, redo = load_session(path, expected_shape=(2, 2))
    assert current == state
    assert undo == [previous]
    assert redo == [state]


def test_snapshot_is_a_deep_copy():
    """Changing the original data must not mutate a snapshot."""
    state = example_state()
    copy = validate_snapshot(state)
    state["grid"][0][0] = "blue"
    state["statistics"]["moves"] = 50
    assert copy["grid"][0][0] == "red"
    assert copy["statistics"]["moves"] == 4


def test_reject_invalid_board():
    """Reject unknown bubbles and inconsistent board dimensions."""
    state = example_state()
    state["grid"][0][0] = "unknown"
    with pytest.raises(ValueError):
        validate_snapshot(state)
    state = example_state()
    state["grid"][1].append("green")
    with pytest.raises(ValueError):
        validate_snapshot(state)


def test_reject_invalid_state_values():
    """Reject scores, counters, and levels outside valid ranges."""
    state = example_state()
    state["level_number"] = 99
    with pytest.raises(ValueError):
        validate_snapshot(state)
    state = example_state()
    state["power_ups"] = -1
    with pytest.raises(ValueError):
        validate_snapshot(state)


def test_load_bad_json(tmp_path):
    """Report unreadable save contents without crashing the game."""
    path = tmp_path / "savegame.json"
    path.write_text("{broken", encoding="utf-8")
    with pytest.raises(ValueError):
        load_session(path)


def test_reject_wrong_board_size(tmp_path):
    """Reject saves created for a different board shape."""
    path = tmp_path / "savegame.json"
    save_session(example_state(), [], [], path)
    with pytest.raises(ValueError):
        load_session(path, expected_shape=(8, 10))


def test_reject_bad_history(tmp_path):
    """Reject move-history values that are not snapshot lists."""
    path = tmp_path / "savegame.json"
    path.write_text(
        json.dumps(
            {
                "version": 1,
                "current": example_state(),
                "undo": "invalid",
                "redo": [],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        load_session(path)


def test_settings_round_trip(tmp_path):
    """Save player options and restore them on the next launch."""
    path = tmp_path / "settings.json"
    settings = {
        "animations": False,
        "hover_highlight": False,
        "theme": "light",
    }
    save_settings(settings, path)
    assert load_settings(path) == settings


def test_invalid_settings_use_defaults(tmp_path):
    """Fall back to safe defaults for corrupted settings files."""
    path = tmp_path / "settings.json"
    path.write_text("not JSON", encoding="utf-8")
    assert load_settings(path) == DEFAULT_SETTINGS
