
"""Display the BubbleBuster board using Pygame."""

import pygame

from board import Board

CELL_SIZE = 55
BOARD_MARGIN = 30
FPS = 60

BACKGROUND = (24, 28, 43)
GRID_COLOR = (45, 50, 70)

COLOR_MAP = {
    "red": (239, 83, 80),
    "blue": (66, 165, 245),
    "green": (102, 187, 106),
    "yellow": (255, 202, 40),
    "purple": (171, 71, 188),
}


class GameGUI:
    """Display a board of colored bubbles in a Pygame window."""

    def __init__(self, rows=8, columns=10):
        """Initialize the board and graphical window.

        Args:
            rows (int): Number of board rows.
            columns (int): Number of board columns.

        """
        pygame.init()

        self.board = Board(rows, columns)
        self.board.generate(fill_probability=1.0)

        self.width = columns * CELL_SIZE + 2 * BOARD_MARGIN
        self.height = rows * CELL_SIZE + 2 * BOARD_MARGIN

        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )
        pygame.display.set_caption("BubbleBuster")

        self.clock = pygame.time.Clock()
        self.running = True

    def draw_board(self):
        """Draw the grid and its colored bubbles."""
        for row in range(self.board.rows):
            for col in range(self.board.columns):
                x = BOARD_MARGIN + col * CELL_SIZE
                y = BOARD_MARGIN + row * CELL_SIZE

                pygame.draw.rect(
                    self.screen,
                    GRID_COLOR,
                    (x, y, CELL_SIZE - 2, CELL_SIZE - 2),
                    border_radius=8,
                )

                color = self.board.grid[row][col]

                if color is not None:
                    pygame.draw.circle(
                        self.screen,
                        COLOR_MAP[color],
                        (
                            x + CELL_SIZE // 2,
                            y + CELL_SIZE // 2,
                        ),
                        CELL_SIZE // 2 - 7,
                    )

    def run(self):
        """Run the window until the player closes it."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.screen.fill(BACKGROUND)
            self.draw_board()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
