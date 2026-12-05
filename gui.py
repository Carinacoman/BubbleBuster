
"""Render BubbleBuster and handle interactive bubble popping."""

import pygame

from board import MIN_GROUP_SIZE, Board

CELL_SIZE = 55
BOARD_MARGIN = 30
FPS = 60
POP_DURATION = 250

COLOR_MAP = {
    "red": (239, 83, 80),
    "blue": (66, 165, 245),
    "green": (102, 187, 106),
    "yellow": (255, 202, 40),
    "purple": (171, 71, 188),
}

BACKGROUND = (24, 28, 43)
GRID_COLOR = (45, 50, 70)
TEXT_COLOR = (235, 238, 245)


class GameGUI:
    """Manage board rendering, mouse interaction, and animations."""

    def __init__(self, rows=8, columns=10):
        """Initialize the game window and board.

        Args:
            rows (int): Number of board rows.
            columns (int): Number of board columns.

        """
        pygame.init()

        self.board = Board(rows, columns)
        self.board.generate(fill_probability=1.0)

        self.width = columns * CELL_SIZE + 2 * BOARD_MARGIN
        self.height = rows * CELL_SIZE + 195

        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )
        pygame.display.set_caption("BubbleBuster")

        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 20)
        self.small_font = pygame.font.SysFont("arial", 16)

        self.running = True
        self.score = 0

        self.popping_group = set()
        self.pop_start_time = 0

    def get_hovered_cell(self):
        """Return the board cell under the mouse, or None."""
        mouse_x, mouse_y = pygame.mouse.get_pos()

        col = (mouse_x - BOARD_MARGIN) // CELL_SIZE
        row = (mouse_y - BOARD_MARGIN) // CELL_SIZE

        if self.board.is_inside(row, col):
            return row, col

        return None

    def handle_click(self):
        """Start the pop animation for a valid group."""
        if self.popping_group:
            return

        cell = self.get_hovered_cell()

        if cell is None:
            return

        row, col = cell

        if not self.board.can_pop(row, col):
            return

        self.popping_group = self.board.find_group(row, col)
        self.pop_start_time = pygame.time.get_ticks()

    def update_pop_animation(self):
        """Remove the selected group after its animation finishes."""
        if not self.popping_group:
            return

        elapsed = pygame.time.get_ticks() - self.pop_start_time

        if elapsed < POP_DURATION:
            return

        removed = len(self.popping_group)

        for row, col in self.popping_group:
            self.board.grid[row][col] = None

        self.score += removed * 10
        self.popping_group.clear()

    def draw_board(self):
        """Draw the board and all stable colored bubbles."""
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

                if color is None:
                    continue

                if (row, col) in self.popping_group:
                    continue

                center = (
                    x + CELL_SIZE // 2,
                    y + CELL_SIZE // 2,
                )

                pygame.draw.circle(
                    self.screen,
                    COLOR_MAP[color],
                    center,
                    CELL_SIZE // 2 - 7,
                )

    def draw_hover(self):
        """Highlight the connected bubbles under the mouse."""
        if self.popping_group:
            return

        cell = self.get_hovered_cell()

        if cell is None:
            return

        row, col = cell
        group = self.board.find_group(row, col)

        for group_row, group_col in group:
            x = BOARD_MARGIN + group_col * CELL_SIZE
            y = BOARD_MARGIN + group_row * CELL_SIZE

            pygame.draw.rect(
                self.screen,
                TEXT_COLOR,
                (x + 2, y + 2, CELL_SIZE - 6, CELL_SIZE - 6),
                width=2,
                border_radius=8,
            )

    def draw_pop_animation(self):
        """Draw shrinking bubbles during an active pop."""
        if not self.popping_group:
            return

        elapsed = pygame.time.get_ticks() - self.pop_start_time
        progress = min(elapsed / POP_DURATION, 1.0)

        radius = max(
            0,
            int((CELL_SIZE // 2 - 7) * (1 - progress)),
        )

        if radius == 0:
            return

        for row, col in self.popping_group:
            color = self.board.grid[row][col]

            if color is None:
                continue

            x = BOARD_MARGIN + col * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_MARGIN + row * CELL_SIZE + CELL_SIZE // 2

            pygame.draw.circle(
                self.screen,
                COLOR_MAP[color],
                (x, y),
                radius,
            )

    def draw_ui(self):
        """Display the current score and gameplay instructions."""
        score_text = self.font.render(
            f"Score: {self.score}",
            True,
            TEXT_COLOR,
        )

        self.screen.blit(
            score_text,
            (BOARD_MARGIN, 5),
        )

        instruction = (
            f"Click {MIN_GROUP_SIZE}+ matching bubbles to pop"
        )

        self.screen.blit(
            self.small_font.render(
                instruction,
                True,
                TEXT_COLOR,
            ),
            (BOARD_MARGIN, self.height - 70),
        )

        hint = "Gravity and levels will be added next."

        self.screen.blit(
            self.small_font.render(
                hint,
                True,
                TEXT_COLOR,
            ),
            (BOARD_MARGIN, self.height - 40),
        )

    def run(self):
        """Run the game loop and handle mouse events."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                ):
                    self.handle_click()

            self.update_pop_animation()

            self.screen.fill(BACKGROUND)
            self.draw_board()
            self.draw_hover()
            self.draw_pop_animation()
            self.draw_ui()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
