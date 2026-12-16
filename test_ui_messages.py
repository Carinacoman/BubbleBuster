"""Check BubbleBuster completion messages and move hints."""


from board import Board
from gui import GameGUI
from levels import MAX_LEVEL, get_target_score


def make_game(level=1, power_ups=0, score=0):
    """Build a minimal GUI state without opening a Pygame window."""
    game = GameGUI.__new__(GameGUI)
    game.board = Board(2, 3)
    game.level_number = level
    game.level_score = score
    game.target_score = get_target_score(level)
    game.power_ups = power_ups
    game.color_mode = False
    game.popping_group = set()
    game.show_settings = False
    return game


def test_level_complete_prompt():
    """Intermediate levels should offer the next-level shortcut."""
    game = make_game(score=100)
    assert game.get_status() == "level_complete"
    assert game.get_end_screen_lines() == (
        "LEVEL COMPLETE!", "Press N to continue"
    )


def test_final_level_prompt():
    """The last level should offer a new game, not another level."""
    game = make_game(level=MAX_LEVEL, score=350)
    assert game.get_status() == "campaign_complete"
    assert game.get_end_screen_lines() == (
        "YOU WON!", "Press G to start a new game"
    )


def test_color_clear_hint_when_no_groups():
    """A remaining color-clear power-up prevents premature game over."""
    game = make_game(power_ups=1)
    game.board.grid = [
        ["red", "blue", "green"],
        ["yellow", "purple", "red"],
    ]
    assert game.get_status() == "playing"
    assert game.get_move_hint() == (
        "No groups left! Press C to use Color Clear."
    )
    game.color_mode = True
    assert "Click a colored bubble" in game.get_move_hint()


def test_game_over_after_color_clear_used():
    """Without moves or a power-up, the game should offer a retry."""
    game = make_game(power_ups=0)
    game.board.grid = [
        ["red", "blue", "green"],
        ["yellow", "purple", "red"],
    ]
    assert game.get_status() == "game_over"
    assert game.get_end_screen_lines() == (
        "GAME OVER!", "Press R to retry"
    )


def test_bomb_prevents_game_over():
    """A clickable bomb counts as an available move."""
    game = make_game(power_ups=0)
    game.board.grid = [
        ["red", "blue", "green"],
        ["yellow", "purple", "bomb"],
    ]
    assert game.get_status() == "playing"
    assert game.get_end_screen_lines() is None


def test_level_load_clears_old_notice():
    """A newly loaded level should not retain the old transition notice."""
    game = make_game()
    game.board = Board(8, 10)
    game.popping_group = set()
    game.undo_history = []
    game.redo_history = []
    game.pending_snapshot = None
    game.notice = "Next level loaded."
    game.load_level(MAX_LEVEL)
    assert game.notice == "Level 6 ready."


def test_active_actions_are_described_without_unavailable_bombs():
    """Show available actions without suggesting missing bombs."""
    game = make_game(power_ups=1)
    game.level_number = 3

    game.board.grid = [
        ["red", "red", "red"],
        ["blue", "green", "yellow"],
    ]

    hint = game.get_move_hint()

    assert "matching bubbles" in hint
    assert "C: Color Clear" in hint
    assert "bomb" not in hint.lower()


def test_bomb_only_hint_does_not_claim_normal_groups_are_available():
    """When only a bomb is clickable, suggest the bomb instead of groups."""
    game = make_game(power_ups=0)
    game.board.grid = [
        ["red", "blue", "green"],
        ["yellow", "purple", "bomb"],
    ]
    assert game.get_move_hint() == "Click bomb"


def test_used_color_clear_is_not_advertised():
    """Once the power-up is spent, do not recommend pressing C."""
    game = make_game(power_ups=0)
    game.board.grid = [
        ["red", "red", "red"],
        ["blue", "green", "yellow"],
    ]
    assert "Color Clear" not in game.get_move_hint()


def test_no_stale_next_level_notification_in_key_handling():
    """Advancing should use the current-level notice, not an old one."""
    import pygame

    game = make_game(score=100)
    game.board = Board(8, 10)
    game.total_score = 100
    game.popping_group = set()
    game.undo_history = []
    game.redo_history = []
    game.pending_snapshot = None
    game.show_settings = False
    game.notice = "Old notice"
    game.handle_key(pygame.K_n)
    assert game.level_number == 2
    assert game.notice == "Level 2 ready."
