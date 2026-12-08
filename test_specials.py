"""Test bombs, blockers, power-ups, and advanced gravity rules."""

from board import BLOCKER, BOMB, Board
from levels import create_level


def test_bomb_clears_neighbors_and_blocker():
    """Verify a bomb can destroy adjacent colored cells and blockers."""
    board = Board(3, 3)
    board.grid = [
        ["red", "blue", "green"],
        ["red", BOMB, BLOCKER],
        ["purple", "yellow", "green"],
    ]
    assert len(board.action_cells(1, 1)) == 9
    assert board.pop_group(1, 1) == 9
    assert board.is_empty()


def test_blocker_cannot_be_clicked():
    """Ensure clicking a blocker never removes it directly."""
    board = Board(1, 2)
    board.grid = [[BLOCKER, "red"]]
    assert board.action_cells(0, 0) == set()
    assert board.pop_group(0, 0) == 0


def test_color_power_up_ignores_blockers_and_bombs():
    """Verify color clearing targets only the chosen ordinary color."""
    board = Board(2, 3)
    board.grid = [
        ["red", "blue", BLOCKER],
        ["red", BOMB, "green"],
    ]
    cells = board.action_cells(0, 0, mode="color")
    assert cells == {(0, 0), (1, 0)}
    assert board.remove_cells(cells) == 2
    assert any(BLOCKER in row for row in board.grid)
    assert any(BOMB in row for row in board.grid)


def test_gravity_stops_at_blockers():
    """Keep blockers fixed and settle bubbles within each segment."""
    board = Board(5, 1)
    board.grid = [["red"], [None], [BLOCKER], ["blue"], [None]]
    board.apply_gravity()
    assert board.grid == [
        [None], ["red"], [BLOCKER], [None], ["blue"]
    ]


def test_specials_preserve_original_group_rules():
    """Ensure special objects do not join ordinary bubble groups."""
    board = Board(2, 3)
    board.grid = [["red", "red", BOMB], [BLOCKER, "red", "blue"]]
    assert board.find_group(0, 0) == {(0, 0), (0, 1), (1, 1)}
    assert board.can_pop(0, 0)
    assert not board.can_pop(0, 2)


def test_bomb_counts_as_available_move():
    """Ensure bomb clicks are possible without matching color groups."""
    board = Board(1, 3)
    board.grid = [["red", BOMB, "blue"]]
    assert board.has_valid_moves()


def test_special_levels_are_created():
    """Verify later campaign levels include a bomb and a blocker."""
    grid = create_level(4, seed=10)
    assert any(BOMB in row for row in grid)
    assert any(BLOCKER in row for row in grid)
