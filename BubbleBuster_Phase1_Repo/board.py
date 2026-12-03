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
            print(" ".join(color[0].upper() if color else "." for color in row))
