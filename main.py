
"""Launch the BubbleBuster graphical application."""

from gui import GameGUI


def main():
    """Create and display the BubbleBuster game window."""
    game = GameGUI(rows=8, columns=10)
    game.run()


if __name__ == "__main__":
    main()
