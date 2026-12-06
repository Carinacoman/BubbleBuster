"""Test gravity, column shifting, and board end conditions."""

from board import Board


def test_gravity_preserves_vertical_order():
    """Move bubbles down without reversing their order."""
    board = Board(4, 2)
    board.grid = [
        ["red", None],
        [None, "blue"],
        ["green", None],
        [None, "yellow"],
    ]
    board.apply_gravity()
    assert board.grid == [
        [None, None],
        [None, None],
        ["red", "blue"],
        ["green", "yellow"],
    ]


def test_shift_removes_empty_columns():
    """Pack nonempty columns to the left without reordering them."""
    board = Board(2, 4)
    board.grid = [
        ["red", None, "blue", None],
        ["green", None, "yellow", None],
    ]
    board.shift_columns()
    assert board.grid == [
        ["red", "blue", None, None],
        ["green", "yellow", None, None],
    ]


def test_pop_settles_board():
    """Remove a three-bubble group and apply gravity and shift."""
    board = Board(3, 3)
    board.grid = [
        ["red", "red", "blue"],
        ["red", "blue", "blue"],
        ["green", "green", "red"],
    ]
    assert board.pop_group(0, 0) == 3
    assert board.grid == [
        [None, None, "blue"],
        [None, "blue", "blue"],
        ["green", "green", "red"],
    ]


def test_invalid_pop_does_not_change_board():
    """Keep the board unchanged when a group is too small."""
    board = Board(2, 2)
    board.grid = [["red", "blue"], ["green", "yellow"]]
    before = [row.copy() for row in board.grid]
    assert board.pop_group(0, 0) == 0
    assert board.grid == before


def test_no_valid_moves():
    """Detect the loss state when no group reaches the threshold."""
    board = Board(2, 3)
    board.grid = [
        ["red", "blue", "green"],
        ["yellow", "purple", "red"],
    ]
    assert not board.has_valid_moves()
    assert not board.is_empty()


def test_board_cleared():
    """Recognize an empty board after popping the final group."""
    board = Board(2, 2)
    board.grid = [["red", "red"], ["red", None]]
    assert board.pop_group(0, 0) == 3
    assert board.is_empty()


def test_new_groups_form_after_falling():
    """Recognize newly adjacent bubbles after board settling."""
    board = Board(4, 2)
    board.grid = [
        ["blue", "red"],
        [None, "blue"],
        ["blue", None],
        ["green", "blue"],
    ]
    board.resolve_board()
    assert board.grid == [
        [None, None],
        ["blue", "red"],
        ["blue", "blue"],
        ["green", "blue"],
    ]
    assert board.can_pop(1, 0)
