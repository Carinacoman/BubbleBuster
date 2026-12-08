"""Create predefined and progressively harder BubbleBuster levels."""

import random

from board import BLOCKER, BOMB, COLORS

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
    "R": "red", "B": "blue", "G": "green",
    "Y": "yellow", "P": "purple", ".": None,
}


def get_target_score(level_number):
    """Return the point target for the specified campaign level."""
    if not 1 <= level_number <= MAX_LEVEL:
        raise ValueError("Invalid level number.")
    return 100 + (level_number - 1) * 50


def create_level(level_number, rows=LEVEL_ROWS, columns=LEVEL_COLUMNS,
                 seed=None):
    """Create a level including special items on selected stages.

    Args:
        level_number (int): Campaign level from 1 to MAX_LEVEL.
        rows (int): Board height.
        columns (int): Board width.
        seed (int | None): Random seed for reproducibility.

    Returns:
        list: A two-dimensional grid of bubble types.

    """
    if not 1 <= level_number <= MAX_LEVEL:
        raise ValueError("Invalid level number.")
    if rows <= 0 or columns <= 0:
        raise ValueError("Board dimensions must be positive.")

    if (level_number in PREDEFINED_LEVELS
            and rows == LEVEL_ROWS and columns == LEVEL_COLUMNS):
        grid = [
            [COLOR_CODES[code] for code in line]
            for line in PREDEFINED_LEVELS[level_number]
        ]
    else:
        rng = random.Random(seed)
        count = min(len(COLORS), 3 + level_number - 1)
        palette = COLORS[:count]
        grid = [
            [rng.choice(palette) for _ in range(columns)]
            for _ in range(rows)
        ]
        if columns >= 3:
            grid[-1][0:3] = [palette[0]] * 3
        elif rows >= 3:
            for row in range(rows - 3, rows):
                grid[row][0] = palette[0]

    # Introduce a bomb early without altering the predefined first row.
    if level_number == 1 and rows >= 2 and columns >= 2:
        grid[-1][-1] = BOMB
    elif level_number >= 3 and rows >= 3 and columns >= 4:
        grid[0][-1] = BOMB
        grid[1][-2] = BLOCKER
        if level_number >= 5:
            grid[2][-2] = BLOCKER

    return grid
