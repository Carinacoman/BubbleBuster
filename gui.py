"""Render BubbleBuster and manage levels, scores and game input."""

import pygame

from board import MIN_GROUP_SIZE, Board
from levels import MAX_LEVEL, create_level, get_target_score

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
SUCCESS_COLOR = (102, 187, 106)
WARNING_COLOR = (255, 202, 40)


class GameGUI:
    """Manage the Pygame window and campaign state."""

    def __init__(self, rows=8, columns=10):
        """Initialize Pygame and start the first level.

        Args:
            rows (int): Number of board rows.
            columns (int): Number of board columns.

        """
        pygame.init()
        self.board = Board(rows, columns)
        self.width = columns * CELL_SIZE + 2 * BOARD_MARGIN
        self.height = rows * CELL_SIZE + 195
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("BubbleBuster")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 20)
        self.small_font = pygame.font.SysFont("arial", 16)
        self.running = True
        self.level_number = 1
        self.score = 0
        self.level_score = 0
        self.target_score = 0
        self.popping_group = set()
        self.pop_start_time = 0
        self.load_level(1)

    def load_level(self, level_number):
        """Load a level while preserving the campaign's total score.

        Args:
            level_number (int): Level number to load.

        """
        grid = create_level(
            level_number, self.board.rows, self.board.columns
        )
        target = get_target_score(level_number)
        self.level_number = level_number
        self.board.grid = grid
        self.level_score = 0
        self.target_score = target
        self.popping_group.clear()
        self.pop_start_time = 0

    def get_status(self):
        """Return the current phase of play or level progression."""
        if self.popping_group:
            return "playing"
        if self.level_score >= self.target_score or self.board.is_empty():
            if self.level_number == MAX_LEVEL:
                return "campaign_complete"
            return "level_complete"
        if not self.board.has_valid_moves():
            return "game_over"
        return "playing"

    def get_hovered_cell(self):
        """Return the board cell under the mouse, if valid."""
        mouse_x, mouse_y = pygame.mouse.get_pos()
        col = (mouse_x - BOARD_MARGIN) // CELL_SIZE
        row = (mouse_y - BOARD_MARGIN) // CELL_SIZE
        if self.board.is_inside(row, col):
            return row, col
        return None

    def handle_click(self):
        """Start a pop animation when play is active and group valid."""
        if self.get_status() != "playing":
            return
        cell = self.get_hovered_cell()
        if cell is None or not self.board.can_pop(*cell):
            return
        self.popping_group = self.board.find_group(*cell)
        self.pop_start_time = pygame.time.get_ticks()

    def update_pop_animation(self):
        """Remove an animated group and add points after settling."""
        if not self.popping_group:
            return
        elapsed = pygame.time.get_ticks() - self.pop_start_time
        if elapsed < POP_DURATION:
            return
        row, col = next(iter(self.popping_group))
        removed = self.board.pop_group(row, col)
        earned = removed * 10
        self.score += earned
        self.level_score += earned
        self.popping_group.clear()

    def restart_level(self):
        """Restart the current level and discard its earned points."""
        self.score -= self.level_score
        self.load_level(self.level_number)

    def handle_key(self, key):
        """Respond to level restart, continuation and new game keys.

        Args:
            key (int): Key code from a Pygame keyboard event.

        """
        if self.popping_group:
            return
        status = self.get_status()
        if key == pygame.K_r:
            self.restart_level()
        elif key == pygame.K_n and status == "level_complete":
            self.load_level(self.level_number + 1)
        elif key == pygame.K_g and status == "campaign_complete":
            self.score = 0
            self.load_level(1)

    def draw_board(self):
        """Draw background cells and bubbles not currently popping."""
        for row in range(self.board.rows):
            for col in range(self.board.columns):
                x = BOARD_MARGIN + col * CELL_SIZE
                y = BOARD_MARGIN + row * CELL_SIZE
                pygame.draw.rect(
                    self.screen, GRID_COLOR,
                    (x, y, CELL_SIZE - 2, CELL_SIZE - 2),
                    border_radius=8,
                )
                color = self.board.grid[row][col]
                if color is None or (row, col) in self.popping_group:
                    continue
                pygame.draw.circle(
                    self.screen, COLOR_MAP[color],
                    (x + CELL_SIZE // 2, y + CELL_SIZE // 2),
                    CELL_SIZE // 2 - 7,
                )

    def draw_hover(self):
        """Highlight the connected bubbles under the mouse."""
        if self.get_status() != "playing":
            return
        cell = self.get_hovered_cell()
        if cell is None:
            return
        for group_row, group_col in self.board.find_group(*cell):
            x = BOARD_MARGIN + group_col * CELL_SIZE
            y = BOARD_MARGIN + group_row * CELL_SIZE
            pygame.draw.rect(
                self.screen, TEXT_COLOR,
                (x + 2, y + 2, CELL_SIZE - 6, CELL_SIZE - 6),
                width=2, border_radius=8,
            )

    def draw_pop_animation(self):
        """Draw shrinking bubbles during an active pop."""
        if not self.popping_group:
            return
        elapsed = pygame.time.get_ticks() - self.pop_start_time
        progress = min(elapsed / POP_DURATION, 1.0)
        radius = max(0, int((CELL_SIZE // 2 - 7) * (1 - progress)))
        if radius == 0:
            return
        for row, col in self.popping_group:
            color = self.board.grid[row][col]
            if color is None:
                continue
            x = BOARD_MARGIN + col * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_MARGIN + row * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(self.screen, COLOR_MAP[color], (x, y), radius)

    def draw_ui(self):
        """Draw level targets, score, instructions and game status."""
        header = (
            f"Level {self.level_number}/{MAX_LEVEL}  "
            f"Score: {self.score}  "
            f"Level: {self.level_score}/{self.target_score}"
        )
        self.screen.blit(
            self.font.render(header, True, TEXT_COLOR),
            (BOARD_MARGIN, 5),
        )
        hint = f"Click {MIN_GROUP_SIZE}+ matching bubbles | R retry"
        self.screen.blit(
            self.small_font.render(hint, True, TEXT_COLOR),
            (BOARD_MARGIN, self.height - 70),
        )
        status = self.get_status()
        if status == "level_complete":
            message = "LEVEL COMPLETE! Press N for next level."
            color = SUCCESS_COLOR
        elif status == "campaign_complete":
            message = "YOU WON! Press G for a new campaign."
            color = SUCCESS_COLOR
        elif status == "game_over":
            message = "GAME OVER! Press R to retry."
            color = WARNING_COLOR
        else:
            message = "Reach the target score to advance."
            color = TEXT_COLOR
        self.screen.blit(
            self.small_font.render(message, True, color),
            (BOARD_MARGIN, self.height - 40),
        )

    def run(self):
        """Run the event loop until the player closes the window."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                ):
                    self.handle_click()
                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
            self.update_pop_animation()
            self.screen.fill(BACKGROUND)
            self.draw_board()
            self.draw_hover()
            self.draw_pop_animation()
            self.draw_ui()
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()
