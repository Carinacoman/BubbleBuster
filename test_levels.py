"""Test level layouts, goals, difficulty and valid starts."""

import pytest

from board import Board
from levels import MAX_LEVEL, create_level, get_target_score


def test_first_level_is_predefined():
    """Check that level one loads its predefined layout."""
    grid = create_level(1)
    assert len(grid) == 8
    assert all(len(row) == 10 for row in grid)
    assert grid[0][:4] == ["red", "red", "blue", "blue"]



def test_second_level_uses_four_colors():
    """Check that level 2 uses four colors and one bomb."""
    grid = create_level(2)

    colors = {
        cell
        for row in grid
        for cell in row
        if cell in {"red", "blue", "green", "yellow"}
    }

    assert colors == {"red", "blue", "green", "yellow"}
    assert sum(row.count("bomb") for row in grid) == 1



def test_random_level_is_reproducible():
    """Check that the same random seed yields the same level."""
    assert create_level(4, seed=42) == create_level(4, seed=42)


def test_random_level_has_valid_move():
    """Check that standard random levels start with a valid move."""
    board = Board(rows=8, columns=10)
    board.grid = create_level(5, seed=7)
    assert board.has_valid_moves()


def test_predefined_levels_have_valid_move():
    """Check that both predefined levels have valid moves."""
    board = Board(rows=8, columns=10)
    for number in (1, 2):
        board.grid = create_level(number)
        assert board.has_valid_moves()


def test_target_scores_increase():
    """Check increasing targets across the six campaign levels."""
    targets = [get_target_score(n) for n in range(1, MAX_LEVEL + 1)]
    assert targets == [100, 150, 200, 250, 300, 350]


def test_invalid_levels_are_rejected():
    """Check that level numbers outside the campaign are invalid."""
    with pytest.raises(ValueError):
        create_level(MAX_LEVEL + 1)
    with pytest.raises(ValueError):
        get_target_score(0)


def test_invalid_dimensions_are_rejected():
    """Check that grid dimensions must be positive."""
    with pytest.raises(ValueError):
        create_level(3, rows=0)
