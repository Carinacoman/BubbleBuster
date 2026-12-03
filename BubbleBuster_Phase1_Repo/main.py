"""Run a console demonstration of BubbleBuster Phase 1."""

from board import Board


def main():
    """Generate a board and show the group selected at the origin."""
    board = Board(rows=8, columns=10)
    board.generate(fill_probability=1.0)
    board.print_board()
    print("Group at (0, 0):", len(board.find_group(0, 0)))
    print("Can pop:", board.can_pop(0, 0))


if __name__ == "__main__":
    main()
