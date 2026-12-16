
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
    "R": "red",
    "B": "blue",
    "G": "green",
    "Y": "yellow",
    "P": "purple",
    ".": None,
}

SPECIAL_ITEMS = {
    1: (0, 0),
    2: (1, 0),
    3: (1, 1),
    4: (1, 1),
    5: (1, 2),
    6: (0, 2),
}


def get_target_score(level_number):
    """Return the point target for the specified campaign level."""
    if not 1 <= level_number <= MAX_LEVEL:
        raise ValueError("Invalid level number.")
    return 100 + (level_number - 1) * 50


def create_level(level_number, rows=LEVEL_ROWS, columns=LEVEL_COLUMNS,
                 seed=None):
    """Create a level with the appropriate special items.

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

    rng = random.Random(seed)

    if (
        level_number in PREDEFINED_LEVELS
        and rows == LEVEL_ROWS
        and columns == LEVEL_COLUMNS
    ):
        grid = [
            [COLOR_CODES[code] for code in line]
            for line in PREDEFINED_LEVELS[level_number]
        ]
    else:
        count = min(len(COLORS), level_number + 2)
        palette = COLORS[:count]

        grid = [
            [rng.choice(palette) for _ in range(columns)]
            for _ in range(rows)
        ]

        # Ensure at least one valid group in random levels.
        if columns >= 3:
            grid[-1][0:3] = [palette[0]] * 3
        elif rows >= 3:
            for row in range(rows - 3, rows):
                grid[row][0] = palette[0]

    bomb_count, blocker_count = SPECIAL_ITEMS[level_number]

    # Protect a starting group and the first row in predefined levels.
    protected = set()

    if level_number >= 3 and columns >= 3:
        protected = {(rows - 1, col) for col in range(3)}

    if level_number in PREDEFINED_LEVELS:
        protected.update((0, col) for col in range(columns))

    available_positions = [
        (row, col)
        for row in range(rows)
        for col in range(columns)
        if (row, col) not in protected
    ]

    if level_number == 3:
        # Keep the bomb next to the blocker.
        available_set = set(available_positions)
        adjacent_pairs = []

        for row, col in available_positions:
            for dr, dc in ((1, 0), (0, 1)):
                neighbor = (row + dr, col + dc)

                if neighbor in available_set:
                    adjacent_pairs.append(((row, col), neighbor))

        if adjacent_pairs:
            bomb_position, blocker_position = rng.choice(adjacent_pairs)

            bomb_row, bomb_col = bomb_position
            blocker_row, blocker_col = blocker_position

            grid[bomb_row][bomb_col] = BOMB
            grid[blocker_row][blocker_col] = BLOCKER

    else:
        # Place special items in different random cells.
        rng.shuffle(available_positions)

        for _ in range(bomb_count):
            if available_positions:
                row, col = available_positions.pop()
                grid[row][col] = BOMB

        for _ in range(blocker_count):
            if available_positions:
                row, col = available_positions.pop()
                grid[row][col] = BLOCKER

    return grid
