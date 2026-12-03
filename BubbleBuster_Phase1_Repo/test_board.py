"""Test the BubbleBuster grid and first-phase popping conditions."""

import pytest

from board import Board


def test_dimensions():
    """Verify dimensions are reflected in the generated grid."""
    board = Board(3, 4)
    assert len(board.grid) == 3
    assert all(len(row) == 4 for row in board.grid)


def test_invalid_dimensions():
    """Reject nonpositive board sizes."""
    with pytest.raises(ValueError):
        Board(0, 4)


def test_full_generation():
    """Populate all cells when fill probability equals one."""
    board = Board(3, 3)
    board.generate(1.0)
    assert all(cell is not None for row in board.grid for cell in row)


def test_empty_generation():
    """Leave all cells empty when fill probability equals zero."""
    board = Board(3, 3)
    board.generate(0.0)
    assert all(cell is None for row in board.grid for cell in row)


def test_invalid_probability():
    """Reject probabilities beyond the valid range."""
    with pytest.raises(ValueError):
        Board().generate(1.5)


def test_connected_group():
    """Detect vertical and horizontal connections of the same color."""
    board = Board(3, 3)
    board.grid = [
        ["red", "red", "blue"],
        ["red", "blue", "blue"],
        ["green", "green", "red"],
    ]
    assert board.find_group(0, 0) == {(0, 0), (0, 1), (1, 0)}


def test_pop_threshold():
    """Accept groups of three and reject smaller groups."""
    board = Board(2, 3)
    board.grid = [
        ["red", "red", "blue"],
        ["red", "green", "blue"],
    ]
    assert board.can_pop(0, 0)
    assert not board.can_pop(0, 2)


def test_out_of_bounds_and_empty():
    """Return no group for empty or out-of-range positions."""
    board = Board(2, 2)
    assert board.find_group(0, 0) == set()
    assert board.find_group(-1, 0) == set()
    assert board.find_group(5, 5) == set()
