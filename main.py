"""Start the BubbleBuster graphical game."""

from gui import GameGUI


def main():
    """Create and run the default BubbleBuster campaign."""
    GameGUI(rows=8, columns=10).run()


if __name__ == "__main__":
    main()
