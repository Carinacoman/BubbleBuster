"""Render BubbleBuster with levels, special items, and animated actions."""

import pygame

from board import BLOCKER, BOMB, MIN_GROUP_SIZE, Board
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
    BOMB: (240, 120, 45),
    BLOCKER: (100, 109, 125),
}
BACKGROUND = (24, 28, 43)
GRID_COLOR = (45, 50, 70)
TEXT_COLOR = (235, 238, 245)
SUCCESS_COLOR = (102, 187, 106)
WARNING_COLOR = (255, 202, 40)


class GameGUI:
    """Manage rendering, campaign state, and special bubble actions."""

    def __init__(self, rows=8, columns=10):
        """Initialize Pygame, the game board, and level progress."""
        pygame.init()
        self.board = Board(rows, columns)
        self.width = columns * CELL_SIZE + 2 * BOARD_MARGIN
        self.height = rows * CELL_SIZE + 150
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("BubbleBuster")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 20)
        self.small_font = pygame.font.SysFont("arial", 17)
        self.running = True
        self.level_number = 1
        self.total_score = 0
        self.level_score = 0
        self.target_score = 0
        self.power_ups = 0
        self.color_mode = False
        self.popping_group = set()
        self.pop_start_time = 0
        self.load_level(1)

    def load_level(self, level_number):
        """Load a level and reset temporary gameplay state."""
        self.level_number = level_number
        self.board.grid = create_level(
            level_number, self.board.rows, self.board.columns
        )
        self.level_score = 0
        self.target_score = get_target_score(level_number)
        self.power_ups = 1
        self.color_mode = False
        self.popping_group.clear()
        self.pop_start_time = 0

    def get_status(self):
        """Return playing, completed, or out-of-moves status."""
        if self.popping_group:
            return "playing"
        if self.level_score >= self.target_score or self.board.is_empty():
            return (
                "campaign_complete" if self.level_number == MAX_LEVEL
                else "level_complete"
            )
        if (not self.board.has_valid_moves()
                and not (self.power_ups and self.board.has_normal_bubbles())):
            return "game_over"
        return "playing"

    def get_hovered_cell(self):
        """Return the board position underneath the cursor, if any."""
        x, y = pygame.mouse.get_pos()
        col = (x - BOARD_MARGIN) // CELL_SIZE
        row = (y - BOARD_MARGIN) // CELL_SIZE
        return (row, col) if self.board.is_inside(row, col) else None

    def handle_click(self):
        """Prepare a normal, bomb, or color-clearing pop animation."""
        if self.get_status() != "playing":
            return
        cell = self.get_hovered_cell()
        if cell is None:
            return
        row, col = cell
        mode = "color" if self.color_mode else "normal"
        cells = self.board.action_cells(row, col, mode)
        if not cells:
            return
        if self.color_mode:
            self.power_ups -= 1
            self.color_mode = False
        self.popping_group = cells
        self.pop_start_time = pygame.time.get_ticks()

    def update_pop_animation(self):
        """Finish the animation and settle the affected board cells."""
        if not self.popping_group:
            return
        elapsed = pygame.time.get_ticks() - self.pop_start_time
        if elapsed < POP_DURATION:
            return
        removed = self.board.remove_cells(self.popping_group)
        earned = removed * 10
        self.level_score += earned
        self.total_score += earned
        self.popping_group.clear()

    def restart_level(self):
        """Restart the level and discard the points earned within it."""
        self.total_score -= self.level_score
        self.load_level(self.level_number)

    def handle_key(self, key):
        """Handle restart, level progression, and color power-up keys."""
        if self.popping_group:
            return
        status = self.get_status()
        if key == pygame.K_r:
            self.restart_level()
        elif key == pygame.K_n and status == "level_complete":
            self.load_level(self.level_number + 1)
        elif key == pygame.K_g and status == "campaign_complete":
            self.total_score = 0
            self.load_level(1)
        elif key == pygame.K_c and status == "playing" and self.power_ups:
            self.color_mode = not self.color_mode
        elif key == pygame.K_ESCAPE:
            self.color_mode = False

    def draw_board(self):
        """Draw tiles and stable colored or special game elements."""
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
                center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
                if color == BLOCKER:
                    pygame.draw.rect(
                        self.screen, COLOR_MAP[color],
                        (x + 8, y + 8, CELL_SIZE - 17, CELL_SIZE - 17),
                        border_radius=6,
                    )
                else:
                    pygame.draw.circle(
                        self.screen, COLOR_MAP[color], center,
                        CELL_SIZE // 2 - 7,
                    )
                    if color == BOMB:
                        mark = self.small_font.render("B", True, TEXT_COLOR)
                        self.screen.blit(mark, mark.get_rect(center=center))

    def draw_hover(self):
        """Highlight the action area beneath the cursor."""
        if self.get_status() != "playing":
            return
        cell = self.get_hovered_cell()
        if cell is None:
            return
        cells = self.board.action_cells(
            *cell, "color" if self.color_mode else "normal"
        )
        for row, col in cells:
            x = BOARD_MARGIN + col * CELL_SIZE
            y = BOARD_MARGIN + row * CELL_SIZE
            pygame.draw.rect(
                self.screen, TEXT_COLOR,
                (x + 2, y + 2, CELL_SIZE - 6, CELL_SIZE - 6),
                width=2, border_radius=8,
            )

    def draw_pop_animation(self):
        """Draw shrinking bubbles and blockers in the active pop."""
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
        """Display scores, available power-ups, and keyboard hints."""
        header = (
            f"Level {self.level_number}/{MAX_LEVEL}  "
            f"Score: {self.total_score}  "
            f"Level: {self.level_score}/{self.target_score}"
        )
        self.screen.blit(
            self.font.render(header, True, TEXT_COLOR), (BOARD_MARGIN, 5)
        )
        power_text = (
            f"Color clear: {self.power_ups}  "
            f"{'SELECT COLOR' if self.color_mode else 'C: activate'}"
        )
        self.screen.blit(
            self.small_font.render(power_text, True, WARNING_COLOR),
            (BOARD_MARGIN, self.height - 98),
        )
        instructions = (
            f"Click {MIN_GROUP_SIZE}+ matching bubbles or orange B-bombs"
            " | R: retry"
        )
        self.screen.blit(
            self.small_font.render(instructions, True, TEXT_COLOR),
            (BOARD_MARGIN, self.height - 69),
        )
        status = self.get_status()
        if status == "level_complete":
            message, color = "LEVEL COMPLETE! N: next level", SUCCESS_COLOR
        elif status == "campaign_complete":
            message, color = "YOU WON! G: new campaign", SUCCESS_COLOR
        elif status == "game_over":
            message, color = "GAME OVER! R: retry", WARNING_COLOR
        else:
            message, color = "C + click a color clears all matching bubbles", TEXT_COLOR
        self.screen.blit(
            self.small_font.render(message, True, color),
            (BOARD_MARGIN, self.height - 39),
        )

    def run(self):
        """Process keyboard and mouse events while rendering frames."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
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
