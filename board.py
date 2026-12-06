"""Implement the BubbleBuster grid and basic group detection rules."""

import random
from collections import deque

COLORS = ("red", "blue", "green", "yellow", "purple")
MIN_GROUP_SIZE = 3


class Board:
    """Store a rectangular bubble grid and identify connected colors."""

    def __init__(self, rows=8, columns=10):
        """Create an empty board of the requested size.

        Args:
            rows (int): Number of rows.
            columns (int): Number of columns.

        Raises:
            ValueError: If either dimension is not positive.

        """
        if rows <= 0 or columns <= 0:
            raise ValueError("Board dimensions must be positive.")
        self.rows = rows
        self.columns = columns
        self.grid = [[None] * columns for _ in range(rows)]

    def generate(self, fill_probability=0.8):
        """Fill cells randomly with a chosen color.

        Args:
            fill_probability (float): Chance to fill each cell.

        Raises:
            ValueError: If probability is not in the interval [0, 1].

        """
        if not 0 <= fill_probability <= 1:
            raise ValueError("Invalid fill probability.")
        for row in range(self.rows):
            for col in range(self.columns):
                self.grid[row][col] = (
                    random.choice(COLORS)
                    if random.random() < fill_probability
                    else None
                )

    def is_inside(self, row, col):
        """Return whether the position belongs to the board."""
        return 0 <= row < self.rows and 0 <= col < self.columns

    def get_neighbors(self, row, col):
        """Return the four orthogonal neighbors inside the grid."""
        offsets = ((-1, 0), (1, 0), (0, -1), (0, 1))
        return [
            (row + dr, col + dc)
            for dr, dc in offsets
            if self.is_inside(row + dr, col + dc)
        ]

    def find_group(self, row, col):
        """Find all connected cells with the selected bubble color.

        Args:
            row (int): Selected row.
            col (int): Selected column.

        Returns:
            set: Connected positions, or an empty set for empty cells.

        """
        if not self.is_inside(row, col):
            return set()
        color = self.grid[row][col]
        if color is None:
            return set()

        found = {(row, col)}
        queue = deque([(row, col)])
        while queue:
            current_row, current_col = queue.popleft()
            for nr, nc in self.get_neighbors(current_row, current_col):
                if (nr, nc) not in found and self.grid[nr][nc] == color:
                    found.add((nr, nc))
                    queue.append((nr, nc))
        return found

    def can_pop(self, row, col):
        """Return whether the selected group meets the pop threshold."""
        return len(self.find_group(row, col)) >= MIN_GROUP_SIZE

    def print_board(self):
        """Print the grid using initials for colors and dots for gaps."""
        for row in self.grid:
            labels = (color[0].upper() if color else "." for color in row)
            print(" ".join(labels))

    def apply_gravity(self):
        """Move remaining bubbles downward, preserving their relative order."""
        for col in range(self.columns):
            bubbles = [
                self.grid[row][col]
                for row in range(self.rows)
                if self.grid[row][col] is not None
            ]
            new_column = [None] * (self.rows - len(bubbles)) + bubbles
            for row, color in enumerate(new_column):
                self.grid[row][col] = color

    def shift_columns(self):
        """Move nonempty columns left without changing their order."""
        columns = [
            [self.grid[row][col] for row in range(self.rows)]
            for col in range(self.columns)
        ]
        active = [
            column for column in columns
            if any(value is not None for value in column)
        ]
        missing = self.columns - len(active)
        active += [[None] * self.rows for _ in range(missing)]
        for col, column in enumerate(active):
            for row, color in enumerate(column):
                self.grid[row][col] = color

    def resolve_board(self):
        """Apply vertical gravity followed by horizontal column shifting."""
        self.apply_gravity()
        self.shift_columns()

    def pop_group(self, row, col):
        """Remove a valid group, settle the grid and return removed count.

        Args:
            row (int): Selected row.
            col (int): Selected column.

        Returns:
            int: Removed bubble count or zero for an invalid selection.

        """
        group = self.find_group(row, col)
        if len(group) < MIN_GROUP_SIZE:
            return 0
        for group_row, group_col in group:
            self.grid[group_row][group_col] = None
        self.resolve_board()
        return len(group)

    def has_valid_moves(self):
        """Return whether any remaining color group can be popped."""
        return any(
            self.can_pop(row, col)
            for row in range(self.rows)
            for col in range(self.columns)
        )

    def is_empty(self):
        """Return whether every board cell is empty."""
        return all(cell is None for row in self.grid for cell in row)
