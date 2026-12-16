"""Render BubbleBuster with save/load, undo/redo, and settings."""

import pygame

from board import BLOCKER, BOMB, MIN_GROUP_SIZE, Board
from levels import MAX_LEVEL, create_level, get_target_score
from storage import (
    load_session,
    load_settings,
    save_session,
    save_settings,
    validate_snapshot,
)

CELL_SIZE = 55
BOARD_MARGIN = 30
FPS = 60
POP_DURATION = 250
HISTORY_LIMIT = 30

COLOR_MAP = {
    "red": (239, 83, 80),
    "blue": (66, 165, 245),
    "green": (102, 187, 106),
    "yellow": (255, 202, 40),
    "purple": (171, 71, 188),
    BOMB: (240, 120, 45),
    BLOCKER: (100, 109, 125),
}
DARK_THEME = {
    "background": (24, 28, 43),
    "grid": (45, 50, 70),
    "text": (235, 238, 245),
}
LIGHT_THEME = {
    "background": (229, 235, 245),
    "grid": (192, 204, 221),
    "text": (35, 44, 64),
}
SUCCESS_COLOR = (75, 182, 105)
WARNING_COLOR = (241, 150, 43)


class GameGUI:
    """Manage gameplay, drawing, persistence, history, and options."""

    def __init__(self, rows=8, columns=10):
        """Initialize Pygame and start a fresh campaign.

        Args:
            rows (int): Board height.
            columns (int): Board width.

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
        self.total_score = 0
        self.level_score = 0
        self.target_score = 0
        self.power_ups = 0
        self.color_mode = False
        self.popping_group = set()
        self.pop_start_time = 0
        self.pending_snapshot = None
        self.undo_history = []
        self.redo_history = []
        self.statistics = {
            "moves": 0,
            "bubbles_removed": 0,
            "bombs_used": 0,
            "power_ups_used": 0,
        }
        self.settings = load_settings()
        self.show_settings = False
        self.notice = "Welcome! S: save | L: load | Z: undo | Y: redo"
        self.load_level(1)

    def load_level(self, level_number):
        """Load a level while keeping campaign statistics.

        Args:
            level_number (int): Campaign level to load.

        """
        self.level_number = level_number
        self.board.grid = create_level(
            level_number, self.board.rows, self.board.columns
        )
        self.level_score = 0
        self.target_score = get_target_score(level_number)
        self.power_ups = 1 if level_number >= 3 else 0
        self.color_mode = False
        self.popping_group.clear()
        self.pending_snapshot = None
        self.undo_history.clear()
        self.redo_history.clear()
        self.pop_start_time = 0
        self.notice = f"Level {level_number} ready."

    def capture_snapshot(self):
        """Return a detached snapshot of all reversible game data."""
        return validate_snapshot({
            "grid": self.board.grid,
            "level_number": self.level_number,
            "level_score": self.level_score,
            "total_score": self.total_score,
            "power_ups": self.power_ups,
            "statistics": self.statistics,
        })

    def restore_snapshot(self, snapshot):
        """Restore the board and counters from a validated snapshot.

        Args:
            snapshot (dict): Snapshot to restore.

        """
        state = validate_snapshot(snapshot)
        if (len(state["grid"]) != self.board.rows
                or len(state["grid"][0]) != self.board.columns):
            raise ValueError("Board dimensions are incompatible.")
        self.board.grid = state["grid"]
        self.level_number = state["level_number"]
        self.target_score = get_target_score(self.level_number)
        self.level_score = state["level_score"]
        self.total_score = state["total_score"]
        self.power_ups = state["power_ups"]
        self.statistics = state["statistics"]
        self.color_mode = False
        self.popping_group.clear()
        self.pending_snapshot = None

    def undo_move(self):
        """Undo the latest completed action within the current level."""
        if self.popping_group or not self.undo_history:
            self.notice = "Nothing to undo."
            return
        self.redo_history.append(self.capture_snapshot())
        self.restore_snapshot(self.undo_history.pop())
        self.notice = "Move undone."

    def redo_move(self):
        """Reapply the last undone action within the current level."""
        if self.popping_group or not self.redo_history:
            self.notice = "Nothing to redo."
            return
        self.undo_history.append(self.capture_snapshot())
        self.restore_snapshot(self.redo_history.pop())
        self.notice = "Move restored."

    def save_game(self):
        """Save the current board, move history, and statistics."""
        if self.popping_group:
            self.notice = "Finish the animation before saving."
            return
        try:
            save_session(
                self.capture_snapshot(), self.undo_history, self.redo_history
            )
            self.notice = "Game saved to savegame.json."
        except (OSError, ValueError) as error:
            self.notice = f"Save failed: {error}"

    def load_game(self):
        """Load a previously saved game, preserving state on failure."""
        if self.popping_group:
            self.notice = "Finish the animation before loading."
            return
        try:
            state, undo, redo = load_session(
                expected_shape=(self.board.rows, self.board.columns)
            )
            self.restore_snapshot(state)
            self.undo_history = undo
            self.redo_history = redo
            self.notice = "Saved game loaded."
        except (OSError, ValueError) as error:
            self.notice = f"Load failed: {error}"

    def persist_settings(self):
        """Save current settings, reporting any file write failure."""
        try:
            save_settings(self.settings)
            self.notice = "Settings saved."
        except (OSError, ValueError) as error:
            self.notice = f"Settings save failed: {error}"

    def get_status(self):
        """Return the active, complete, or out-of-moves state."""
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

    def get_move_hint(self):
        """Show only actions that the player can currently perform."""
        if self.get_status() != "playing":
            return ""
        if self.color_mode:
            return "Color Clear active! Click a colored bubble (Esc: cancel)."
        if not self.board.has_valid_moves():
            if self.power_ups and self.board.has_normal_bubbles():
                return "No groups left! Press C to use Color Clear."
            return ""

        has_groups = any(
            self.board.can_pop(row, col)
            for row in range(self.board.rows)
            for col in range(self.board.columns)
        )
        actions = []
        if has_groups:
            actions.append(f"Click {MIN_GROUP_SIZE}+ matching bubbles")
        if any(BOMB in row for row in self.board.grid):
            actions.append("Click bomb")
        if (
                self.level_number >= 3
                and self.power_ups
                and self.board.has_normal_bubbles()
        ):
            actions.append("C: Color Clear")
        return " | ".join(actions)

    def get_end_screen_lines(self):
        """Return the title and instruction for a finished game state."""
        status = self.get_status()
        if status == "level_complete":
            return "LEVEL COMPLETE!", "Press N to continue"
        if status == "campaign_complete":
            return "YOU WON!", "Press G to start a new game"
        if status == "game_over":
            return "GAME OVER!", "Press R to retry"
        return None

    def get_hovered_cell(self):
        """Return the current hovered board cell, or None."""
        x, y = pygame.mouse.get_pos()
        col = (x - BOARD_MARGIN) // CELL_SIZE
        row = (y - BOARD_MARGIN) // CELL_SIZE
        return (row, col) if self.board.is_inside(row, col) else None

    def handle_click(self):
        """Start a valid pop, remembering the previous board state."""
        if self.show_settings or self.get_status() != "playing":
            return
        cell = self.get_hovered_cell()
        if cell is None:
            return
        row, col = cell
        mode = "color" if self.color_mode else "normal"
        cells = self.board.action_cells(row, col, mode)
        if not cells:
            return
        self.pending_snapshot = self.capture_snapshot()
        self.notice = ""
        if self.color_mode:
            self.power_ups -= 1
            self.color_mode = False
            self.pending_power_used = True
        else:
            self.pending_power_used = False
        self.pending_bomb_used = (
            self.board.grid[row][col] == BOMB and mode == "normal"
        )
        self.popping_group = cells
        self.pop_start_time = pygame.time.get_ticks()
        if not self.settings["animations"]:
            self.finish_pop()

    def finish_pop(self):
        """Apply the queued pop and record its score and move history."""
        if not self.popping_group:
            return
        removed = self.board.remove_cells(self.popping_group)
        self.level_score += removed * 10
        self.total_score += removed * 10
        self.statistics["moves"] += 1
        self.statistics["bubbles_removed"] += removed
        self.statistics["bombs_used"] += int(self.pending_bomb_used)
        self.statistics["power_ups_used"] += int(self.pending_power_used)
        if self.pending_snapshot is not None:
            self.undo_history.append(self.pending_snapshot)
            self.undo_history = self.undo_history[-HISTORY_LIMIT:]
            self.redo_history.clear()
        self.pending_snapshot = None
        self.popping_group.clear()
        self.notice = ""

    def update_pop_animation(self):
        """Finish the pop once its visual animation is complete."""
        if not self.popping_group:
            return
        if pygame.time.get_ticks() - self.pop_start_time >= POP_DURATION:
            self.finish_pop()

    def restart_level(self):
        """Reset the level and subtract its points from total score."""
        self.total_score -= self.level_score
        self.load_level(self.level_number)
        self.notice = "Level restarted."

    def handle_key(self, key):
        """Process campaign controls, history, and settings shortcuts.

        Args:
            key (int): Pygame key constant.

        """
        if self.popping_group:
            return
        if key == pygame.K_m:
            self.show_settings = not self.show_settings
            return
        if self.show_settings:
            if key == pygame.K_a:
                self.settings["animations"] = not self.settings["animations"]
                self.persist_settings()
            elif key == pygame.K_h:
                self.settings["hover_highlight"] = (
                    not self.settings["hover_highlight"]
                )
                self.persist_settings()
            elif key == pygame.K_t:
                self.settings["theme"] = (
                    "light" if self.settings["theme"] == "dark" else "dark"
                )
                self.persist_settings()
            return
        if key == pygame.K_s:
            self.save_game()
        elif key == pygame.K_l:
            self.load_game()
        elif key == pygame.K_z:
            self.undo_move()
        elif key == pygame.K_y:
            self.redo_move()
        elif key == pygame.K_r:
            self.restart_level()
        elif key == pygame.K_n and self.get_status() == "level_complete":
            self.load_level(self.level_number + 1)
        elif key == pygame.K_g and self.get_status() == "campaign_complete":
            self.total_score = 0
            self.statistics = {key: 0 for key in self.statistics}
            self.load_level(1)
        elif (
            key == pygame.K_c
            and self.level_number >= 3
            and self.get_status() == "playing"
            and self.power_ups
            and self.board.has_normal_bubbles()
        ):
            self.color_mode = not self.color_mode
            self.notice = ""
        elif key == pygame.K_ESCAPE:
                self.color_mode = False

    def draw_board(self):
        """Draw background tiles and all stable game objects."""
        theme = self.get_theme()
        for row in range(self.board.rows):
            for col in range(self.board.columns):
                x = BOARD_MARGIN + col * CELL_SIZE
                y = BOARD_MARGIN + row * CELL_SIZE
                pygame.draw.rect(
                    self.screen, theme["grid"],
                    (x, y, CELL_SIZE - 2, CELL_SIZE - 2), border_radius=8
                )
                color = self.board.grid[row][col]
                if color is None or (row, col) in self.popping_group:
                    continue
                center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
                if color == BLOCKER:
                    pygame.draw.rect(
                        self.screen, COLOR_MAP[color],
                        (x + 8, y + 8, CELL_SIZE - 17, CELL_SIZE - 17),
                        border_radius=6
                    )
                else:
                    pygame.draw.circle(
                        self.screen, COLOR_MAP[color], center,
                        CELL_SIZE // 2 - 7
                    )
                    if color == BOMB:
                        mark = self.small_font.render(
                            "B", True, (255, 255, 255)
                        )
                        self.screen.blit(mark, mark.get_rect(center=center))

    def get_theme(self):
        """Return the currently selected drawing color palette."""
        return LIGHT_THEME if self.settings["theme"] == "light" else DARK_THEME

    def draw_hover(self):
        """Outline affected cells when hover highlighting is enabled."""
        if (self.show_settings or not self.settings["hover_highlight"]
                or self.get_status() != "playing"):
            return
        cell = self.get_hovered_cell()
        if cell is None:
            return
        mode = "color" if self.color_mode else "normal"
        for row, col in self.board.action_cells(*cell, mode):
            x = BOARD_MARGIN + col * CELL_SIZE
            y = BOARD_MARGIN + row * CELL_SIZE
            pygame.draw.rect(
                self.screen, self.get_theme()["text"],
                (x + 2, y + 2, CELL_SIZE - 6, CELL_SIZE - 6),
                width=2, border_radius=8
            )

    def draw_pop_animation(self):
        """Draw shrinking cells while a move is being animated."""
        if not self.popping_group:
            return
        elapsed = pygame.time.get_ticks() - self.pop_start_time
        progress = min(elapsed / POP_DURATION, 1.0)
        radius = max(0, int((CELL_SIZE // 2 - 7) * (1 - progress)))
        for row, col in self.popping_group:
            color = self.board.grid[row][col]
            if color is None or radius == 0:
                continue
            x = BOARD_MARGIN + col * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_MARGIN + row * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(self.screen, COLOR_MAP[color], (x, y), radius)

    def draw_text(self, message, x, y, color=None):
        """Render a single line of interface text.

        Args:
            message (str): Text to display.
            x (int): Horizontal text position.
            y (int): Vertical text position.
            color (tuple | None): Optional foreground color.

        """
        actual_color = color if color is not None else self.get_theme()["text"]
        self.screen.blit(
            self.small_font.render(message, True, actual_color), (x, y)
        )

    def draw_end_screen(self):
        """Show a prominent completion or game-over banner over the board."""
        if self.show_settings:
            return
        lines = self.get_end_screen_lines()
        if lines is None:
            return
        title, instruction = lines
        status = self.get_status()
        panel_width = min(self.width - 44, 500)
        panel_height = 142
        left = (self.width - panel_width) // 2
        top = BOARD_MARGIN + (self.board.rows * CELL_SIZE - panel_height) // 2
        panel = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel.fill((18, 22, 36, 242))
        self.screen.blit(panel, (left, top))
        pygame.draw.rect(
            self.screen, SUCCESS_COLOR if status != "game_over"
            else WARNING_COLOR,
            (left, top, panel_width, panel_height), width=3,
            border_radius=12,
        )
        title_font = pygame.font.SysFont("arial", 36, bold=True)
        title_surface = title_font.render(
            title, True,
            WARNING_COLOR if status == "game_over" else SUCCESS_COLOR,
        )
        instruction_surface = self.font.render(
            instruction, True, (245, 245, 250)
        )
        center_x = self.width // 2
        self.screen.blit(
            title_surface,
            title_surface.get_rect(center=(center_x, top + 52)),
        )
        self.screen.blit(
            instruction_surface,
            instruction_surface.get_rect(center=(center_x, top + 104)),
        )

    def draw_ui(self):
        """Render status, statistics, notices, and keyboard shortcuts."""
        header = (
            f"Level {self.level_number}/{MAX_LEVEL}  "
            f"Score: {self.total_score}  "
            f"Level: {self.level_score}/{self.target_score}"
        )
        self.screen.blit(
            self.font.render(header, True, self.get_theme()["text"]),
            (BOARD_MARGIN, 5)
        )
        top = self.height - 155
        stats = self.statistics
        self.draw_text(
            f"Moves: {stats['moves']}   Removed: {stats['bubbles_removed']}   "
            f"Bombs: {stats['bombs_used']}   "
            f"Power-ups: {stats['power_ups_used']}",
            BOARD_MARGIN, top
        )
        if self.level_number >= 3:
            color_clear_text = f"Color Clear: {self.power_ups}"

            if self.color_mode:
                color_clear_text += " | SELECT COLOR (Esc: cancel)"
            elif (
                    self.get_status() == "playing"
                    and self.power_ups
                    and self.board.has_normal_bubbles()
            ):
                color_clear_text += " | C: activate"
            else:
                color_clear_text += " | unavailable"

            self.draw_text(
                color_clear_text,
                BOARD_MARGIN,
                top + 23,
                WARNING_COLOR if self.power_ups else self.get_theme()["text"],
            )
        self.draw_text(
            "S save | L load | Z undo | Y redo | R retry | M options",
            BOARD_MARGIN, top + 47
        )
        message = self.get_move_hint()
        if not message:
            lines = self.get_end_screen_lines()
            message = lines[1] if lines is not None else ""
        self.draw_text(message, BOARD_MARGIN, top + 72)
        if self.get_status() == "playing":
            self.draw_text(self.notice, BOARD_MARGIN, top + 98)
        if self.show_settings:
            self.draw_settings_panel()

    def draw_settings_panel(self):
        """Draw an overlay showing configurable game preferences."""
        area = pygame.Rect(BOARD_MARGIN + 35, 110, self.width - 130, 270)
        pygame.draw.rect(self.screen, self.get_theme()["grid"], area,
                         border_radius=14)
        lines = [
            "OPTIONS (M to close)",
            "A - Animations: "
            + ("ON" if self.settings["animations"] else "OFF"),
            "H - Hover outline: "
            + ("ON" if self.settings["hover_highlight"] else "OFF"),
            f"T - Theme: {self.settings['theme'].upper()}",
            "Preferences saved automatically",
        ]
        for index, line in enumerate(lines):
            self.draw_text(line, area.x + 20, area.y + 24 + index * 44)

    def run(self):
        """Run the main event loop and draw all frames until closing."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif (event.type == pygame.MOUSEBUTTONDOWN
                      and event.button == 1):
                    self.handle_click()
                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
            self.update_pop_animation()
            self.screen.fill(self.get_theme()["background"])
            self.draw_board()
            self.draw_hover()
            self.draw_pop_animation()
            self.draw_end_screen()
            self.draw_ui()
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()
