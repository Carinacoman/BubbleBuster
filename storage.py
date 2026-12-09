"""Validate and persist BubbleBuster sessions and player settings."""

import json
from pathlib import Path

from board import BLOCKER, BOMB, COLORS
from levels import MAX_LEVEL

SAVE_PATH = Path(__file__).with_name("savegame.json")
SETTINGS_PATH = Path(__file__).with_name("settings.json")
ALLOWED_CELLS = set(COLORS) | {BOMB, BLOCKER, None}
DEFAULT_SETTINGS = {
    "animations": True,
    "hover_highlight": True,
    "theme": "dark",
}
STAT_KEYS = ("moves", "bubbles_removed", "bombs_used", "power_ups_used")


def validate_snapshot(snapshot):
    """Return a validated copy of a game snapshot.

    Args:
        snapshot (dict): Candidate game state from memory or JSON.

    Returns:
        dict: A validated snapshot safe to load in the game.

    Raises:
        ValueError: If the snapshot has invalid or inconsistent data.

    """
    if not isinstance(snapshot, dict):
        raise ValueError("Invalid save state.")
    grid = snapshot.get("grid")
    if (not isinstance(grid, list) or not grid
            or not isinstance(grid[0], list) or not grid[0]):
        raise ValueError("Invalid board.")
    columns = len(grid[0])
    if any(not isinstance(row, list) or len(row) != columns for row in grid):
        raise ValueError("Board is not rectangular.")
    if any(cell not in ALLOWED_CELLS for row in grid for cell in row):
        raise ValueError("Unknown bubble type.")

    level = snapshot.get("level_number")
    if type(level) is not int or not 1 <= level <= MAX_LEVEL:
        raise ValueError("Invalid level.")
    for key in ("total_score", "level_score", "power_ups"):
        value = snapshot.get(key)
        if type(value) is not int or value < 0:
            raise ValueError(f"Invalid {key}.")
    if snapshot["power_ups"] > 1:
        raise ValueError("Too many power-ups.")
    if snapshot["total_score"] < snapshot["level_score"]:
        raise ValueError("Level score exceeds total score.")
    statistics = snapshot.get("statistics")
    if not isinstance(statistics, dict):
        raise ValueError("Invalid statistics.")
    if any(type(statistics.get(key)) is not int or statistics[key] < 0
           for key in STAT_KEYS):
        raise ValueError("Invalid statistic values.")
    return {
        "grid": [row.copy() for row in grid],
        "level_number": level,
        "level_score": snapshot["level_score"],
        "total_score": snapshot["total_score"],
        "power_ups": snapshot["power_ups"],
        "statistics": {key: statistics[key] for key in STAT_KEYS},
    }


def save_session(snapshot, undo_history, redo_history, path=SAVE_PATH):
    """Write a validated session to a JSON file atomically.

    Args:
        snapshot (dict): Current game state.
        undo_history (list): Prior game states.
        redo_history (list): Undone game states.
        path (Path | str): Destination JSON file.

    """
    payload = {
        "version": 1,
        "current": validate_snapshot(snapshot),
        "undo": [validate_snapshot(item) for item in undo_history],
        "redo": [validate_snapshot(item) for item in redo_history],
    }
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        temporary.write_text(
            json.dumps(payload, indent=2), encoding="utf-8"
        )
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def load_session(path=SAVE_PATH, expected_shape=None):
    """Read and validate a previously saved session.

    Args:
        path (Path | str): JSON file to read.
        expected_shape (tuple | None): Expected (rows, columns).

    Returns:
        tuple: Current snapshot, undo history, and redo history.

    Raises:
        ValueError: If saved data is malformed or incompatible.
        OSError: If the save file cannot be accessed.

    """
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeError) as error:
        raise ValueError("Save file is not valid JSON.") from error
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Unsupported save format.")
    undo = data.get("undo")
    redo = data.get("redo")
    if not isinstance(undo, list) or not isinstance(redo, list):
        raise ValueError("Invalid move history.")
    if len(undo) > 30 or len(redo) > 30:
        raise ValueError("Move history is too long.")
    snapshots = [validate_snapshot(data.get("current"))]
    snapshots += [validate_snapshot(item) for item in undo + redo]
    shape = expected_shape or (
        len(snapshots[0]["grid"]), len(snapshots[0]["grid"][0])
    )
    if any((len(item["grid"]), len(item["grid"][0])) != shape
           for item in snapshots):
        raise ValueError("Saved board dimensions do not match this game.")
    return snapshots[0], snapshots[1:1 + len(undo)], snapshots[1 + len(undo):]


def load_settings(path=SETTINGS_PATH):
    """Return saved preferences or defaults when settings are invalid.

    Args:
        path (Path | str): Optional settings JSON file.

    Returns:
        dict: Validated appearance and animation preferences.

    """
    try:
        values = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError):
        return DEFAULT_SETTINGS.copy()
    if not isinstance(values, dict):
        return DEFAULT_SETTINGS.copy()
    result = DEFAULT_SETTINGS.copy()
    for key in ("animations", "hover_highlight"):
        if type(values.get(key)) is bool:
            result[key] = values[key]
    if values.get("theme") in ("dark", "light"):
        result["theme"] = values["theme"]
    return result


def save_settings(settings, path=SETTINGS_PATH):
    """Persist validated appearance and animation preferences.

    Args:
        settings (dict): Current preference values.
        path (Path | str): Destination JSON file.

    """
    validated = {
        "animations": settings["animations"],
        "hover_highlight": settings["hover_highlight"],
        "theme": settings["theme"],
    }
    if (type(validated["animations"]) is not bool
            or type(validated["hover_highlight"]) is not bool
            or validated["theme"] not in ("dark", "light")):
        raise ValueError("Invalid settings.")
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(validated, indent=2), encoding="utf-8")
