"""Create predefined and progressively harder BubbleBuster levels."""

import random

from board import COLORS

MAX_LEVEL = 6
LEVEL_ROWS = 8
LEVEL_COLUMNS = 10

PREDEFINED_LEVELS = {
    1: (
        "RRBBGGRRBB",
        "RRBBGGRRBB",
        "GGRRBBGGRR",
        "GGRRBBGGRR",
        "BBGGRRBBGG",
        "BBGGRRBBGG",
        "RRGGBBRRGG",
        "RRGGBBRRGG",
    ),
    2: (
        "RBGYRBGYRB",
        "RBGYRBGYRB",
        "GGYYBBRRGG",
        "GGYYBBRRGG",
        "BBRRGGYYBB",
        "BBRRGGYYBB",
        "YYGGBBRRYY",
        "YYGGBBRRYY",
    ),
}

COLOR_CODES = {
    "R": "red",
    "B": "blue",
    "G": "green",
    "Y": "yellow",
    "P": "purple",
    ".": None,
}


def get_target_score(level_number):
    """Return the points required to complete the selected level."""
    if not 1 <= level_number <= MAX_LEVEL:
        raise ValueError("Invalid level number.")
    return 100 + (level_number - 1) * 50


def create_level(level_number, rows=LEVEL_ROWS, columns=LEVEL_COLUMNS,
                 seed=None):
    """Create a rectangular board for the requested campaign level.

    Args:
        level_number (int): Level number from 1 to MAX_LEVEL.
        rows (int): Number of board rows.
        columns (int): Number of board columns.
        seed (int | None): Random seed for reproducible layouts.

    Returns:
        list: A new two-dimensional grid of bubble colors.

    """
    if not 1 <= level_number <= MAX_LEVEL:
        raise ValueError("Invalid level number.")
    if rows <= 0 or columns <= 0:
        raise ValueError("Board dimensions must be positive.")

    if (level_number in PREDEFINED_LEVELS
            and rows == LEVEL_ROWS and columns == LEVEL_COLUMNS):
        return [
            [COLOR_CODES[code] for code in line]
            for line in PREDEFINED_LEVELS[level_number]
        ]

    rng = random.Random(seed)
    palette = COLORS[:min(len(COLORS), level_number + 2)]
    grid = [
        [rng.choice(palette) for _ in range(columns)]
        for _ in range(rows)
    ]

    if columns >= 3:
        grid[-1][:3] = [palette[0]] * 3
    elif rows >= 3:
        for row in range(rows - 3, rows):
            grid[row][0] = palette[0]

    return grid
