"""Manage BubbleBuster board generation and advanced popping mechanics."""

import random
from collections import deque

COLORS = ("red", "blue", "green", "yellow", "purple")
MIN_GROUP_SIZE = 3
BOMB = "bomb"
BLOCKER = "blocker"


class Board:
    """Represent a rectangular grid of bubbles and immovable blockers."""

    def __init__(self, rows=10, columns=10):
        """Create an empty board with positive dimensions."""
        if rows <= 0 or columns <= 0:
            raise ValueError("Board dimensions must be positive.")
        self.rows = rows
        self.columns = columns
        self.grid = [[None] * columns for _ in range(rows)]

    def generate(self, fill_probability=0.8):
        """Populate cells with randomly selected normal bubbles."""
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
        """Return orthogonally adjacent cells inside the grid."""
        return [
            (row + dr, col + dc)
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if self.is_inside(row + dr, col + dc)
        ]

    def find_group(self, row, col):
        """Return connected cells of the same ordinary bubble color."""
        if not self.is_inside(row, col):
            return set()
        color = self.grid[row][col]
        if color not in COLORS:
            return set()
        visited = {(row, col)}
        queue = deque([(row, col)])
        while queue:
            current_row, current_col = queue.popleft()
            for position in self.get_neighbors(current_row, current_col):
                neighbor_row, neighbor_col = position
                if (
                    position not in visited
                    and self.grid[neighbor_row][neighbor_col] == color
                ):
                    visited.add(position)
                    queue.append(position)
        return visited

    def can_pop(self, row, col):
        """Return whether a normal connected group is removable."""
        return len(self.find_group(row, col)) >= MIN_GROUP_SIZE

    def action_cells(self, row, col, mode="normal"):
        """Return cells affected by normal, bomb, or color-clear actions.

        Args:
            row (int): Selected row.
            col (int): Selected column.
            mode (str): Either 'normal' or 'color'.

        Returns:
            set: Coordinates to remove, without modifying the board.

        """
        if not self.is_inside(row, col):
            return set()
        color = self.grid[row][col]
        if mode == "color":
            if color not in COLORS:
                return set()
            return {
                (r, c)
                for r in range(self.rows)
                for c in range(self.columns)
                if self.grid[r][c] == color
            }
        if mode != "normal":
            raise ValueError("Unknown action mode.")
        if color == BOMB:
            return {
                (r, c)
                for r in range(max(0, row - 1), min(self.rows, row + 2))
                for c in range(max(0, col - 1), min(self.columns, col + 2))
                if self.grid[r][c] is not None
            }
        group = self.find_group(row, col)
        return group if len(group) >= MIN_GROUP_SIZE else set()

    def remove_cells(self, cells):
        """Remove specified cells, settle bubbles, and return removed count.

        Args:
            cells (set): Valid positions selected by action_cells().

        Returns:
            int: Number of removed cells.

        """
        removed = 0
        for row, col in cells:
            if self.is_inside(row, col) and self.grid[row][col] is not None:
                self.grid[row][col] = None
                removed += 1
        if removed:
            self.resolve_board()
        return removed

    def pop_group(self, row, col):
        """Apply a normal group or bomb action and return removed count."""
        return self.remove_cells(self.action_cells(row, col))

    def apply_gravity(self):
        """Drop bubbles inside segments separated by fixed blockers."""
        for col in range(self.columns):
            bottom = self.rows - 1
            while bottom >= 0:
                if self.grid[bottom][col] == BLOCKER:
                    bottom -= 1
                    continue
                top = bottom
                while top >= 0 and self.grid[top][col] != BLOCKER:
                    top -= 1
                bubbles = [
                    self.grid[row][col]
                    for row in range(top + 1, bottom + 1)
                    if self.grid[row][col] is not None
                ]
                new_column = [None] * (bottom - top - len(bubbles)) + bubbles
                for row, value in zip(range(top + 1, bottom + 1), new_column):
                    self.grid[row][col] = value
                bottom = top - 1

    def shift_columns(self):
        """Move occupied columns left, preserving their vertical layout."""
        active = []
        for col in range(self.columns):
            values = [self.grid[row][col] for row in range(self.rows)]
            if any(value is not None for value in values):
                active.append(values)
        missing_columns = self.columns - len(active)
        active += [[None] * self.rows for _ in range(missing_columns)]
        for col, values in enumerate(active):
            for row, value in enumerate(values):
                self.grid[row][col] = value

    def resolve_board(self):
        """Apply vertical gravity followed by horizontal shifting."""
        self.apply_gravity()
        self.shift_columns()

    def has_valid_moves(self):
        """Return whether a poppable group or clickable bomb exists."""
        return any(
            self.grid[row][col] == BOMB or self.can_pop(row, col)
            for row in range(self.rows)
            for col in range(self.columns)
        )

    def has_normal_bubbles(self):
        """Return whether a color-clearing power-up could be used."""
        return any(color in COLORS for row in self.grid for color in row)

    def is_empty(self):
        """Return whether the entire board contains no pieces."""
        return all(value is None for row in self.grid for value in row)

    def print_board(self):
        """Print board contents using initials and empty dots."""
        for row in self.grid:
            cells = (value[0].upper() if value else "." for value in row)
            print(" ".join(cells))
