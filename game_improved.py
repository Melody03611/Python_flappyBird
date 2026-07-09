"""
Flappy Fruit Bird - Final Project Version with 3 Levels

This version includes extra comments to explain the main logic for marking and review.

Features:
1. Click buttons to choose background, pipe colour, bird colour and difficulty.
2. The bird can collect fruit between pipe pairs.
3. The game has 3 finite levels instead of endless play.
4. The speed stays the same during the game, based on selected difficulty.
5. Each new level increases the number of pipe pairs and decreases the spacing between pipe pairs.
6. Best record is saved in high_score.txt as difficulty + level + score.

Controls:
Menu: click buttons to change settings.
Start: click the Start button, or press SPACE.
Playing: click the mouse, SPACE, or UP to make the bird fly.
Level Complete: click Next Level, or press SPACE.
Game Over / Game Won: click Back to Menu, or press SPACE.
ESC: quit
"""

# json is used to save and load the best score record.
import json

# random is used to create different pipe gaps and fruit positions each time.
import random

# pathlib makes file paths safer on Windows and Mac.
from pathlib import Path

# pygame is the main library used for the game window, images, sounds and collision.
import pygame
from pygame.locals import *

# =========================
# Constants
# =========================
# Game window size.
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600

# Frames per second. A fixed FPS makes the game speed more stable.
FPS = 30

# Physics settings.
# GRAVITY pulls the bird down every frame.
GRAVITY = 0.85

# JUMP_STRENGTH controls how high the bird moves after one click.
JUMP_STRENGTH = 9

GROUND_HEIGHT = 100
GROUND_WIDTH = SCREEN_WIDTH * 2

# Pipe image size after scaling.
PIPE_WIDTH = 80
PIPE_HEIGHT = 500

# Vertical distance between the top pipe and the bottom pipe.
# Smaller value = harder game. 60 is challenging but still playable.
PIPE_GAP = 60

# Keep pipe gaps inside the playable area.
# This prevents pipes from appearing too high in the score bar
# or too low inside the ground area.
TOP_SAFE_MARGIN = 90
BOTTOM_SAFE_MARGIN = 30

# Each level has a fixed number of pipe pairs.
# The speed does NOT change between levels.
# The challenge increases because there are more pipes and less horizontal spacing.
LEVEL_SETTINGS = [
    {"name": "Level 1", "pipe_pairs": 4, "spacing": 340},
    {"name": "Level 2", "pipe_pairs": 6, "spacing": 280},
    {"name": "Level 3", "pipe_pairs": 8, "spacing": 220},
]

# Required difficulty settings.
# The selected speed stays the same across all 3 levels.
DIFFICULTIES = {
    "Beginner": 4,
    "Intermediate": 8,
    "Advanced": 12,
}

# These lists store all customisation options shown in the menu.
# The program changes the index to switch between options.
BACKGROUNDS = ["day", "night"]
PIPE_COLOURS = ["green", "red"]
BIRD_COLOURS = ["blue", "red", "yellow"]

# Default requirements
DEFAULT_BACKGROUND_INDEX = 0      # day
DEFAULT_PIPE_COLOUR_INDEX = 0    # green
DEFAULT_BIRD_COLOUR_INDEX = 0    # blue
DEFAULT_DIFFICULTY_INDEX = 1     # Intermediate = 10

# Base paths.
# Using __file__ means the program can find assets correctly
# as long as it is run from the project folder.
BASE_DIR = Path(__file__).resolve().parent
SPRITE_DIR = BASE_DIR / "assets" / "sprites"
AUDIO_DIR = BASE_DIR / "assets" / "audio"
HIGH_SCORE_FILE = BASE_DIR / "high_score.txt"

# Common colours used for text and transparent panels.
WHITE = (255, 255, 255)
YELLOW = (255, 235, 80)
GREEN = (80, 230, 120)
BLACK_PANEL = (0, 0, 0, 150)


# =========================
# Helper functions
# =========================
def load_image(filename: str, alpha: bool = True) -> pygame.Surface:
    """Load an image from assets/sprites."""
    # All image files are expected to be inside assets/sprites.
    path = SPRITE_DIR / filename
    image = pygame.image.load(str(path))
    return image.convert_alpha() if alpha else image.convert()


def safe_load_sound(filename: str):
    """Load sound safely. Missing audio files will not crash the game."""
    # Audio files are optional. If they are missing, the game should still run.
    path = AUDIO_DIR / filename
    if not path.exists() or not pygame.mixer.get_init():
        return None
    try:
        return pygame.mixer.Sound(str(path))
    except pygame.error:
        return None


def default_best_record() -> dict:
    """Return the default best record."""
    return {"difficulty": "None", "level": "Level 0", "score": 0}


def load_high_score() -> dict:
    """Read the best record from high_score.txt.

    The new format is JSON, for example:
    {"difficulty": "Intermediate", "level": "Level 2", "score": 18}

    If an old high_score.txt only contains a number, this function still accepts it.
    """
    try:
        with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as file:
            raw_text = file.read().strip()

        if not raw_text:
            return default_best_record()

        try:
            record = json.loads(raw_text)
            if isinstance(record, dict):
                return {
                    "difficulty": str(record.get("difficulty", "Unknown")),
                    "level": str(record.get("level", "Level 0")),
                    "score": int(record.get("score", 0)),
                }
        except json.JSONDecodeError:
            # Backward compatibility: old file may only contain a number.
            return {"difficulty": "Unknown", "level": "Unknown", "score": int(raw_text)}

    except (FileNotFoundError, ValueError):
        return default_best_record()

    return default_best_record()


def save_high_score(record: dict) -> None:
    """Save the best record to high_score.txt."""
    with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as file:
        json.dump(record, file)


# =========================
# Sprite classes
# =========================
class Bird(pygame.sprite.Sprite):
    """The player-controlled bird."""

    def __init__(self, colour: str):
        super().__init__()
        # Store selected bird colour and load its animation frames.
        self.colour = colour
        self.images = self.load_images(colour)
        self.current_image = 0
        self.image = self.images[self.current_image]
        self.rect = self.image.get_rect()
        # Start the bird on the left side of the screen.
        self.rect.x = SCREEN_WIDTH // 6
        self.rect.y = SCREEN_HEIGHT // 2

        # A mask is used for more accurate collision detection than rectangle collision.
        self.mask = pygame.mask.from_surface(self.image)
        self.velocity = 0

    def load_images(self, colour: str):
        """Load the bird animation frames for the selected colour."""
        return [
            load_image(f"{colour}bird-upflap.png"),
            load_image(f"{colour}bird-midflap.png"),
            load_image(f"{colour}bird-downflap.png"),
        ]

    def update(self):
        """Apply animation and gravity."""
        # Cycle through the three wing images to create a flying animation.
        self.current_image = (self.current_image + 1) % len(self.images)
        self.image = self.images[self.current_image]
        self.mask = pygame.mask.from_surface(self.image)

        # Apply gravity, then move the bird vertically.
        self.velocity += GRAVITY
        self.rect.y += int(self.velocity)

    def bump(self):
        """Make the bird fly upward."""
        # Negative velocity moves the bird upward in pygame coordinates.
        self.velocity = -JUMP_STRENGTH

    def set_colour(self, colour: str):
        """Change bird colour immediately without changing its position."""
        old_center = self.rect.center
        # Store selected bird colour and load its animation frames.
        self.colour = colour
        self.images = self.load_images(colour)
        self.current_image = 0
        self.image = self.images[self.current_image]
        self.rect = self.image.get_rect(center=old_center)
        self.mask = pygame.mask.from_surface(self.image)


class Pipe(pygame.sprite.Sprite):
    """One pipe obstacle. Two pipes form one pipe pair."""

    def __init__(self, inverted: bool, xpos: int, ysize: int, colour: str, pair_id: int):
        super().__init__()
        # inverted=True means this pipe is the top pipe.
        # inverted=False means this pipe is the bottom pipe.
        self.inverted = inverted
        self.colour = colour

        # pair_id connects one top pipe and one bottom pipe as a pair.
        # It is also used to make sure each pair only gives score once.
        self.pair_id = pair_id
        self.image = self.build_image(colour)
        self.rect = self.image.get_rect()
        self.rect.x = xpos

        if inverted:
            # Top pipe: move most of the pipe image above the screen,
            # leaving only ysize pixels visible.
            self.rect.y = -(self.rect.height - ysize)
        else:
            # Bottom pipe: place it so that ysize pixels are visible above the ground.
            self.rect.y = SCREEN_HEIGHT - ysize

        self.mask = pygame.mask.from_surface(self.image)

    def build_image(self, colour: str):
        """Build a pipe image based on colour and direction."""
        # Load the selected colour pipe and scale it to the required size.
        image = load_image(f"pipe-{colour}.png")
        image = pygame.transform.scale(image, (PIPE_WIDTH, PIPE_HEIGHT))
        if self.inverted:
            image = pygame.transform.flip(image, False, True)
        return image

    def set_colour(self, colour: str):
        """Change pipe colour immediately without changing its position."""
        old_topleft = self.rect.topleft
        self.colour = colour
        self.image = self.build_image(colour)
        self.rect = self.image.get_rect(topleft=old_topleft)
        self.mask = pygame.mask.from_surface(self.image)

    def update(self, speed: int):
        self.rect.x -= speed


class Fruit(pygame.sprite.Sprite):
    """Collectable fruit. It is drawn by pygame, so no fruit image file is needed."""

    def __init__(self, xpos: int, ypos: int):
        super().__init__()
        # Create a transparent surface for drawing the fruit manually.
        self.image = pygame.Surface((28, 28), pygame.SRCALPHA)

        # Apple body
        pygame.draw.circle(self.image, (230, 45, 45), (14, 16), 10)
        pygame.draw.circle(self.image, (255, 155, 155), (10, 12), 3)
        # Leaf and stem
        pygame.draw.line(self.image, (95, 55, 25), (14, 8), (16, 2), 2)
        pygame.draw.ellipse(self.image, (45, 160, 70), (16, 3, 10, 6))

        self.rect = self.image.get_rect(center=(xpos, ypos))
        self.mask = pygame.mask.from_surface(self.image)

    def update(self, speed: int):
        self.rect.x -= speed


class Ground(pygame.sprite.Sprite):
    """Scrolling ground."""

    def __init__(self, xpos: int):
        super().__init__()
        self.image = load_image("base.png")
        self.image = pygame.transform.scale(self.image, (GROUND_WIDTH, GROUND_HEIGHT))
        self.rect = self.image.get_rect()
        self.rect.x = xpos
        self.rect.y = SCREEN_HEIGHT - GROUND_HEIGHT
        self.mask = pygame.mask.from_surface(self.image)

    def update(self, speed: int):
        self.rect.x -= speed


# =========================
# Main game class
# =========================
class FlappyBirdGame:
    """Main game controller."""

    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            # The game still works without audio.
            pass

        # Create the pygame window.
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Fruit Bird - 3 LEVELS")
        self.clock = pygame.time.Clock()

        self.font_tiny = pygame.font.Font(None, 20)
        self.font_small = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_big = pygame.font.Font(None, 46)

        # Default settings
        self.background_index = DEFAULT_BACKGROUND_INDEX
        self.pipe_colour_index = DEFAULT_PIPE_COLOUR_INDEX
        self.bird_colour_index = DEFAULT_BIRD_COLOUR_INDEX
        self.difficulty_index = DEFAULT_DIFFICULTY_INDEX

        # Main game state.
        # Possible states: menu, playing, level_complete, game_over, game_won.
        self.game_state = "menu"
        self.score = 0

        # Load saved best record at the start of the program.
        self.best_record = load_high_score()
        self.new_best = False

        # Level control variables.
        self.current_level_index = 0
        self.next_pair_id = 0

        # Store pipe pair ids that the player has already passed.
        # This prevents adding score multiple times for the same pair.
        self.scored_pairs = set()

        # Store the score at the start of each level for reference.
        self.level_start_score = 0

        self.background = None
        self.score_images = [load_image(f"{i}.png") for i in range(10)]

        self.wing_sound = safe_load_sound("wing.wav")
        self.hit_sound = safe_load_sound("hit.wav")
        self.point_sound = safe_load_sound("point.wav")

        self.bird = None
        # Sprite groups make updating, drawing and collision detection easier.
        self.bird_group = pygame.sprite.Group()
        self.pipe_group = pygame.sprite.Group()
        self.ground_group = pygame.sprite.Group()
        self.fruit_group = pygame.sprite.Group()

        # Debounce prevents one mouse click from toggling many times.
        self.last_setting_toggle_time = 0
        self.setting_cooldown_ms = 180

        self.menu_buttons = {}

        self.load_selected_background()
        self.restart_game(to_menu=True)

    # ---------- Selected values ----------
    @property
    def selected_background(self) -> str:
        return BACKGROUNDS[self.background_index]

    @property
    def selected_pipe_colour(self) -> str:
        return PIPE_COLOURS[self.pipe_colour_index]

    @property
    def selected_bird_colour(self) -> str:
        return BIRD_COLOURS[self.bird_colour_index]

    @property
    def selected_difficulty(self) -> str:
        return list(DIFFICULTIES.keys())[self.difficulty_index]

    @property
    def game_speed(self) -> int:
        return DIFFICULTIES[self.selected_difficulty]

    @property
    def current_level(self) -> dict:
        return LEVEL_SETTINGS[self.current_level_index]

    @property
    def current_level_name(self) -> str:
        return self.current_level["name"]

    @property
    def current_level_pipe_pairs(self) -> int:
        return self.current_level["pipe_pairs"]

    @property
    def current_level_spacing(self) -> int:
        return self.current_level["spacing"]

    def load_selected_background(self):
        # Load the selected background and resize it to the game window.
        self.background = load_image(f"background-{self.selected_background}.png")
        self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))

    # ---------- Setup ----------
    def restart_game(self, to_menu: bool):
        """Restart the whole game from Level 1."""
        self.score = 0
        self.new_best = False
        self.current_level_index = 0
        self.prepare_current_level()
        self.game_state = "menu" if to_menu else "playing"

    def prepare_current_level(self):
        """Create the bird, ground, pipes and fruits for the current level."""
        # Save score at the beginning of this level.
        self.level_start_score = self.score

        # Reset pipe ids and passed-pipe records for the new level.
        self.next_pair_id = 0
        self.scored_pairs = set()

        # Re-create the bird for the current level.
        self.bird = Bird(self.selected_bird_colour)
        self.bird_group = pygame.sprite.Group(self.bird)

        self.pipe_group = pygame.sprite.Group()
        self.ground_group = pygame.sprite.Group()
        self.fruit_group = pygame.sprite.Group()

        self.setup_ground()
        self.setup_pipes_and_fruits()

    def setup_ground(self):
        self.ground_group.add(Ground(0))
        self.ground_group.add(Ground(GROUND_WIDTH))

    def setup_pipes_and_fruits(self):
        """Create a finite number of pipe pairs and fruits for the current level."""
        # Pipes start outside the right edge of the screen,
        # so the player has time to get ready.
        start_x = SCREEN_WIDTH + 180

        # Store each pipe pair's gap centre for placing fruit later.
        pipe_gap_centres = []

        for i in range(self.current_level_pipe_pairs):
            # Horizontal position of each pipe pair.
            # Later levels use smaller spacing, so pipes become closer.
            xpos = start_x + i * self.current_level_spacing
            gap_centre_y = self.add_pipe_pair(xpos)
            pipe_gap_centres.append((xpos, gap_centre_y))

        # Add fruit between each two nearby pipe pairs.
        # The fruit y-position now follows the pipe gap position,
        # so fruit will not randomly appear inside the score bar or ground.
        for i in range(len(pipe_gap_centres) - 1):
            left_x, left_gap_y = pipe_gap_centres[i]
            right_x, right_gap_y = pipe_gap_centres[i + 1]
            fruit_x = (left_x + right_x) // 2
            fruit_y = (left_gap_y + right_gap_y) // 2
            fruit_y += random.randint(-30, 30)
            self.add_fruit(fruit_x, fruit_y)

    def add_pipe_pair(self, xpos: int) -> int:
        """Add one top pipe and one bottom pipe.

        The old version randomly selected the bottom pipe height first.
        That could create a top pipe opening inside the score panel,
        which looked strange during gameplay.

        This version selects the top of the gap directly inside a safe area:
        below the score panel and above the ground.
        """
        # Calculate the safe vertical area for the pipe gap.
        # The gap must stay below the top score panel and above the ground.
        playable_bottom = SCREEN_HEIGHT - GROUND_HEIGHT - BOTTOM_SAFE_MARGIN
        min_gap_top = TOP_SAFE_MARGIN
        max_gap_top = playable_bottom - PIPE_GAP

        # Randomly choose where the gap starts.
        # gap_bottom is calculated using the fixed PIPE_GAP.
        gap_top = random.randint(min_gap_top, max_gap_top)
        gap_bottom = gap_top + PIPE_GAP

        # For the inverted top pipe, ysize means the visible pipe height.
        top_visible_height = gap_top

        # For the bottom pipe, ysize is calculated from the bottom of the screen
        # because Pipe(False) places the pipe at SCREEN_HEIGHT - ysize.
        bottom_visible_height = SCREEN_HEIGHT - gap_bottom

        pair_id = self.next_pair_id
        self.next_pair_id += 1

        bottom = Pipe(False, xpos, bottom_visible_height, self.selected_pipe_colour, pair_id)
        top = Pipe(True, xpos, top_visible_height, self.selected_pipe_colour, pair_id)
        self.pipe_group.add(bottom, top)

        return gap_top + PIPE_GAP // 2

    def add_fruit(self, xpos: int, ypos: int):
        min_y = TOP_SAFE_MARGIN + 25
        max_y = SCREEN_HEIGHT - GROUND_HEIGHT - 45
        ypos = max(min_y, min(max_y, ypos))
        self.fruit_group.add(Fruit(xpos, ypos))

    # ---------- Setting changes ----------
    def can_toggle_setting(self) -> bool:
        now = pygame.time.get_ticks()
        if now - self.last_setting_toggle_time >= self.setting_cooldown_ms:
            self.last_setting_toggle_time = now
            return True
        return False

    def toggle_background(self):
        # Move to the next background option and loop back to the first option.
        self.background_index = (self.background_index + 1) % len(BACKGROUNDS)
        self.load_selected_background()

    def toggle_pipe_colour(self):
        self.pipe_colour_index = (self.pipe_colour_index + 1) % len(PIPE_COLOURS)
        for pipe in self.pipe_group:
            pipe.set_colour(self.selected_pipe_colour)

    def toggle_bird_colour(self):
        self.bird_colour_index = (self.bird_colour_index + 1) % len(BIRD_COLOURS)
        if self.bird is not None:
            self.bird.set_colour(self.selected_bird_colour)

    def toggle_difficulty(self):
        self.difficulty_index = (self.difficulty_index + 1) % len(DIFFICULTIES)

    # ---------- Events ----------
    def handle_events(self):
        # Process all pygame events in the queue.
        for event in pygame.event.get():
            if event.type == QUIT:
                self.quit_game()

            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                # Left mouse click is used for both menu buttons and bird flying.
                self.handle_mouse_click(event.pos)

            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.quit_game()

                if event.key in (K_SPACE, K_UP):
                    if self.game_state == "menu":
                        self.start_game()
                    elif self.game_state == "playing":
                        self.bird.bump()
                        self.play_sound(self.wing_sound)
                    elif self.game_state == "level_complete":
                        self.start_next_level()
                    elif self.game_state in ("game_over", "game_won"):
                        self.restart_game(to_menu=True)

    def start_game(self):
        """Start a new game from Level 1."""
        self.score = 0
        self.new_best = False
        self.current_level_index = 0
        self.prepare_current_level()
        self.bird.bump()
        self.play_sound(self.wing_sound)
        self.game_state = "playing"

    def start_next_level(self):
        """Move from the current level to the next level."""
        if self.current_level_index < len(LEVEL_SETTINGS) - 1:
            self.current_level_index += 1
            self.prepare_current_level()
            self.bird.bump()
            self.play_sound(self.wing_sound)
            self.game_state = "playing"
        else:
            self.game_state = "game_won"

    def handle_mouse_click(self, pos):
        """Use mouse clicks for menu settings and gameplay."""
        if self.game_state == "menu":
            if "start" in self.menu_buttons and self.menu_buttons["start"].collidepoint(pos):
                self.start_game()
            elif "background" in self.menu_buttons and self.menu_buttons["background"].collidepoint(pos):
                if self.can_toggle_setting():
                    self.toggle_background()
            elif "pipe" in self.menu_buttons and self.menu_buttons["pipe"].collidepoint(pos):
                if self.can_toggle_setting():
                    self.toggle_pipe_colour()
            elif "bird" in self.menu_buttons and self.menu_buttons["bird"].collidepoint(pos):
                if self.can_toggle_setting():
                    self.toggle_bird_colour()
            elif "difficulty" in self.menu_buttons and self.menu_buttons["difficulty"].collidepoint(pos):
                if self.can_toggle_setting():
                    self.toggle_difficulty()

        elif self.game_state == "playing":
            self.bird.bump()
            self.play_sound(self.wing_sound)

        elif self.game_state == "level_complete":
            if "next_level" in self.menu_buttons and self.menu_buttons["next_level"].collidepoint(pos):
                self.start_next_level()


        elif self.game_state in ("game_over", "game_won"):
            if "restart" in self.menu_buttons and self.menu_buttons["restart"].collidepoint(pos):
                self.restart_game(to_menu=True)

    @staticmethod
    def play_sound(sound):
        if sound is not None:
            sound.play()

    @staticmethod
    def quit_game():
        pygame.quit()
        raise SystemExit

    # ---------- Update ----------
    def update_game(self):
        # Only update movement and collision while the game is being played.
        if self.game_state != "playing":
            return

        # Update bird animation and gravity first.
        self.bird_group.update()

        # Move all scrolling objects from right to left.
        for pipe in self.pipe_group:
            pipe.update(self.game_speed)
        for ground in self.ground_group:
            ground.update(self.game_speed)
        for fruit in self.fruit_group:
            fruit.update(self.game_speed)

        # Then check game logic in a clear order.
        self.recycle_ground()
        self.remove_off_screen_fruits()
        self.check_collisions()
        self.check_fruit_collection()
        self.update_score()
        self.check_level_completion()

    def recycle_ground(self):
        grounds = sorted(self.ground_group, key=lambda g: g.rect.x)
        if grounds and grounds[0].rect.right <= 0:
            old_ground = grounds[0]
            self.ground_group.remove(old_ground)
            rightmost_x = max(g.rect.x for g in self.ground_group)
            self.ground_group.add(Ground(rightmost_x + GROUND_WIDTH))

    def remove_off_screen_fruits(self):
        """Remove fruits that have moved out of screen. Pipes are not recycled because levels are finite."""
        for fruit in list(self.fruit_group):
            if fruit.rect.right < 0:
                self.fruit_group.remove(fruit)

    def check_collisions(self):
        hit_pipe = pygame.sprite.groupcollide(
            self.bird_group, self.pipe_group, False, False, pygame.sprite.collide_mask
        )
        hit_ground = pygame.sprite.groupcollide(
            self.bird_group, self.ground_group, False, False, pygame.sprite.collide_mask
        )
        # The bird also loses if it flies above the top of the screen.
        hit_top = self.bird.rect.top <= 0

        if hit_pipe or hit_ground or hit_top:
            self.play_sound(self.hit_sound)
            self.end_game()

    def check_fruit_collection(self):
        # True means collected fruits are removed from the group.
        collected = pygame.sprite.spritecollide(self.bird, self.fruit_group, True, pygame.sprite.collide_mask)
        if collected:
            self.score += 5 * len(collected)
            self.play_sound(self.point_sound)

    def update_score(self):
        """Add 1 point when the bird passes a pipe pair."""
        for pipe in self.pipe_group:
            if pipe.inverted:
                continue
            if pipe.pair_id not in self.scored_pairs and pipe.rect.right < self.bird.rect.left:
                self.score += 1
                self.scored_pairs.add(pipe.pair_id)
                self.play_sound(self.point_sound)

    def check_level_completion(self):
        """End the current level after all pipe pairs have been passed."""
        if len(self.scored_pairs) >= self.current_level_pipe_pairs:
            self.update_high_score_if_needed()

            if self.current_level_index < len(LEVEL_SETTINGS) - 1:
                self.game_state = "level_complete"
            else:
                self.game_state = "game_won"

    def make_current_record(self) -> dict:
        """Create a record with difficulty, reached level and score."""
        return {
            "difficulty": self.selected_difficulty,
            "level": self.current_level_name,
            "score": self.score,
        }

    def format_best_record(self) -> str:
        """Return best record as readable text."""
        return (
            f"{self.best_record['difficulty']} | "
            f"{self.best_record['level']} | "
            f"Score {self.best_record['score']}"
        )

    def update_high_score_if_needed(self):
        # Only save when the current score is higher than the previous best.
        if self.score > self.best_record["score"]:
            self.best_record = self.make_current_record()
            self.new_best = True
            save_high_score(self.best_record)

    def end_game(self):
        """End the current run when the bird hits a pipe, ground, or top edge.

        There is no retry chance now. Each level gives the player only one chance.
        After failure, the game goes directly to the Game Over screen.
        """
        self.update_high_score_if_needed()
        self.game_state = "game_over"

    # ---------- Draw ----------
    def draw(self):
        # Draw order matters:
        # background first, then pipes/fruits, then ground and bird.
        self.screen.blit(self.background, (0, 0))
        self.pipe_group.draw(self.screen)
        self.fruit_group.draw(self.screen)
        self.ground_group.draw(self.screen)
        self.bird_group.draw(self.screen)

        if self.game_state == "menu":
            self.draw_menu()
        elif self.game_state == "playing":
            self.draw_settings_bar()
            self.draw_score_images()
        elif self.game_state == "level_complete":
            self.draw_settings_bar()
            self.draw_level_complete()
        elif self.game_state == "game_over":
            self.draw_settings_bar()
            self.draw_game_over()
        elif self.game_state == "game_won":
            self.draw_settings_bar()
            self.draw_game_won()

        pygame.display.update()

    def draw_text(self, text: str, font: pygame.font.Font, colour, center):
        text_surface = font.render(text, True, colour)
        text_rect = text_surface.get_rect(center=center)
        self.screen.blit(text_surface, text_rect)

    def draw_left_text(self, text: str, font: pygame.font.Font, colour, pos):
        text_surface = font.render(text, True, colour)
        self.screen.blit(text_surface, pos)

    def draw_settings_bar(self):
        # Transparent top panel for level, score, speed and best record.
        panel = pygame.Surface((SCREEN_WIDTH, 76), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 135))
        self.screen.blit(panel, (0, 0))

        line_one = f"{self.current_level_name} | Score: {self.score} | Speed: {self.game_speed}"
        line_two = f"Best: {self.format_best_record()}"
        line_three = (
            f"Pipes {self.current_level_pipe_pairs} | "
            f"Spacing {self.current_level_spacing}"
        )
        self.draw_left_text(line_one, self.font_small, WHITE, (10, 6))
        self.draw_left_text(line_two, self.font_tiny, YELLOW, (10, 32))
        self.draw_left_text(line_three, self.font_tiny, WHITE, (10, 54))

    def draw_button(self, key: str, text: str, rect: pygame.Rect):
        # Draw a simple rounded button.
        pygame.draw.rect(self.screen, (20, 20, 20), rect, border_radius=8)
        pygame.draw.rect(self.screen, WHITE, rect, width=2, border_radius=8)
        self.draw_text(text, self.font_small, WHITE, rect.center)
        self.menu_buttons[key] = rect

    def draw_menu(self):
        self.menu_buttons.clear()

        panel = pygame.Surface((360, 455), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 155))
        self.screen.blit(panel, (20, 75))

        self.draw_text("Flappy Fruit Bird", self.font_big, WHITE, (SCREEN_WIDTH // 2, 110))
        self.draw_text("3 Levels Challenge", self.font_medium, YELLOW, (SCREEN_WIDTH // 2, 150))
        self.draw_text("More pipes + smaller spacing each level", self.font_tiny, WHITE, (SCREEN_WIDTH // 2, 180))
        self.draw_text(f"Best: {self.format_best_record()}", self.font_tiny, YELLOW, (SCREEN_WIDTH // 2, 210))

        self.draw_button("start", "Start Game", pygame.Rect(55, 240, 290, 38))
        self.draw_button("background", f"Background: {self.selected_background.title()}", pygame.Rect(55, 295, 290, 34))
        self.draw_button("pipe", f"Pipe Colour: {self.selected_pipe_colour.title()}", pygame.Rect(55, 337, 290, 34))
        self.draw_button("bird", f"Bird Colour: {self.selected_bird_colour.title()}", pygame.Rect(55, 379, 290, 34))
        self.draw_button("difficulty", f"Difficulty: {self.selected_difficulty} ({self.game_speed})", pygame.Rect(55, 421, 290, 34))

        level_info = "L1: 4 pipes  L2: 6 pipes  L3: 8 pipes"
        self.draw_text(level_info, self.font_tiny, GREEN, (SCREEN_WIDTH // 2, 485))
        self.draw_text("Mouse click / SPACE / UP = fly", self.font_tiny, WHITE, (SCREEN_WIDTH // 2, 508))

    def draw_score_images(self):
        # Draw score with number image files instead of normal text.
        score_str = str(self.score)
        digit_width = 20
        total_width = len(score_str) * digit_width
        start_x = SCREEN_WIDTH // 2 - total_width // 2

        for index, char in enumerate(score_str):
            image = self.score_images[int(char)]
            rect = image.get_rect()
            rect.topleft = (start_x + index * digit_width, 75)
            self.screen.blit(image, rect)

    def draw_level_complete(self):
        self.menu_buttons.clear()

        panel = pygame.Surface((360, 250), pygame.SRCALPHA)
        panel.fill(BLACK_PANEL)
        self.screen.blit(panel, (20, 185))

        self.draw_text(f"{self.current_level_name} Complete!", self.font_big, YELLOW, (SCREEN_WIDTH // 2, 225))
        self.draw_text(f"Current Score: {self.score}", self.font_medium, WHITE, (SCREEN_WIDTH // 2, 270))

        next_level = LEVEL_SETTINGS[self.current_level_index + 1]
        next_text = f"Next: {next_level['pipe_pairs']} pipe pairs, spacing {next_level['spacing']}"
        self.draw_text(next_text, self.font_small, WHITE, (SCREEN_WIDTH // 2, 315))

        self.draw_button("next_level", "Next Level", pygame.Rect(75, 360, 250, 38))

    def draw_game_over(self):
        self.menu_buttons.clear()

        panel = pygame.Surface((360, 270), pygame.SRCALPHA)
        panel.fill(BLACK_PANEL)
        self.screen.blit(panel, (20, 190))

        try:
            gameover_image = load_image("gameover.png")
            gameover_rect = gameover_image.get_rect(center=(SCREEN_WIDTH // 2, 225))
            self.screen.blit(gameover_image, gameover_rect)
        except pygame.error:
            self.draw_text("GAME OVER", self.font_big, WHITE, (SCREEN_WIDTH // 2, 225))

        self.draw_text(f"Score: {self.score}", self.font_medium, WHITE, (SCREEN_WIDTH // 2, 290))
        self.draw_text(f"Best: {self.format_best_record()}", self.font_small, WHITE, (SCREEN_WIDTH // 2, 328))
        if self.new_best:
            self.draw_text("New Best Record!", self.font_small, YELLOW, (SCREEN_WIDTH // 2, 360))

        self.draw_button("restart", "Back to Menu", pygame.Rect(75, 390, 250, 38))

    def draw_game_won(self):
        self.menu_buttons.clear()

        panel = pygame.Surface((360, 290), pygame.SRCALPHA)
        panel.fill(BLACK_PANEL)
        self.screen.blit(panel, (20, 175))

        self.draw_text("YOU WIN!", self.font_big, YELLOW, (SCREEN_WIDTH // 2, 220))
        self.draw_text("All 3 levels completed", self.font_medium, WHITE, (SCREEN_WIDTH // 2, 265))
        self.draw_text(f"Final Score: {self.score}", self.font_medium, WHITE, (SCREEN_WIDTH // 2, 310))
        self.draw_text(f"Best: {self.format_best_record()}", self.font_small, WHITE, (SCREEN_WIDTH // 2, 345))

        if self.new_best:
            self.draw_text("New Best Record!", self.font_small, YELLOW, (SCREEN_WIDTH // 2, 375))

        self.draw_button("restart", "Back to Menu", pygame.Rect(75, 405, 250, 38))

    # ---------- Main loop ----------
    def run(self):
        # Main game loop.
        # Each loop handles input, updates logic, then draws the new frame.
        while True:
            self.clock.tick(FPS)
            self.handle_events()
            self.update_game()
            self.draw()


if __name__ == "__main__":
    FlappyBirdGame().run()
