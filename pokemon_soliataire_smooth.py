import json
import math
import os
import random
import pygame


pygame.init()

try:
    pygame.mixer.init()
    AUDIO_ENABLED = True
except pygame.error:
    AUDIO_ENABLED = False
    print("Audio device unavailable; sounds and music are disabled.")


# Window setup
DEFAULT_WIDTH = 1080
DEFAULT_HEIGHT = 720
GAME_SIZE = (DEFAULT_WIDTH, DEFAULT_HEIGHT)

screen = pygame.display.set_mode(GAME_SIZE)
pygame.display.set_caption("Pokemon Solitaire")
canvas = pygame.Surface(GAME_SIZE)
clock = pygame.time.Clock()
fullscreen = False


def set_display_mode(use_fullscreen):
    if use_fullscreen:
        return pygame.display.set_mode(GAME_SIZE, pygame.FULLSCREEN | pygame.SCALED)
    return pygame.display.set_mode(GAME_SIZE)


def toggle_fullscreen():
    global fullscreen, screen
    fullscreen = not fullscreen
    screen = set_display_mode(fullscreen)


def get_canvas_area():
    screen_width, screen_height = screen.get_size()
    scale = min(screen_width / DEFAULT_WIDTH, screen_height / DEFAULT_HEIGHT)
    scaled_width = int(DEFAULT_WIDTH * scale)
    scaled_height = int(DEFAULT_HEIGHT * scale)
    offset_x = (screen_width - scaled_width) // 2
    offset_y = (screen_height - scaled_height) // 2
    return pygame.Rect(offset_x, offset_y, scaled_width, scaled_height)


def get_canvas_mouse_pos():
    mouse_x, mouse_y = pygame.mouse.get_pos()
    canvas_area = get_canvas_area()
    if canvas_area.width == 0 or canvas_area.height == 0:
        return (0, 0)
    canvas_x = int((mouse_x - canvas_area.x) * DEFAULT_WIDTH / canvas_area.width)
    canvas_y = int((mouse_y - canvas_area.y) * DEFAULT_HEIGHT / canvas_area.height)
    return (canvas_x, canvas_y)


def show_canvas():
    canvas_area = get_canvas_area()
    screen.fill((0, 0, 0))
    if canvas_area.size == GAME_SIZE:
        screen.blit(canvas, canvas_area)
    else:
        scaled_canvas = pygame.transform.smoothscale(canvas, canvas_area.size)
        screen.blit(scaled_canvas, canvas_area)
    pygame.display.flip()


def load_optional_image(file_name):
    if not file_name:
        return None
    try:
        return pygame.image.load(file_name).convert_alpha()
    except (pygame.error, FileNotFoundError):
        print(f"Could not load image: {file_name}")
        return None


def load_optional_sound(file_name):
    if not AUDIO_ENABLED or not file_name:
        return None
    try:
        return pygame.mixer.Sound(file_name)
    except (pygame.error, FileNotFoundError):
        print(f"Could not load sound: {file_name}")
        return None


def play_sound(sound):
    if sound:
        sound.play()


def play_music(file_name, volume=0.6):
    global current_music_file, current_music_volume
    if not AUDIO_ENABLED or not file_name:
        return
    try:
        current_music_file = file_name
        current_music_volume = volume
        pygame.mixer.music.load(file_name)
        pygame.mixer.music.set_volume(0 if music_muted else volume)
        pygame.mixer.music.play(-1)
    except (pygame.error, FileNotFoundError):
        print(f"Could not load music: {file_name}")


def toggle_music_mute():
    global music_muted
    music_muted = not music_muted
    if AUDIO_ENABLED:
        pygame.mixer.music.set_volume(0 if music_muted else current_music_volume)


# Optional assets. Keep these beside this .py file if you want them to load.
BACKGROUND_IMAGE_FILE = "677087650_2118142448762088_29353832831421438_n-resized.jpg"
COVER_IMAGE_FILE = "703353295_1700546544312916_1206339057744231365_n-resized.jpg"
START_BUTTON_IMAGE_FILE = "Copilot_20260519_155039.png"
CARD_BACK_IMAGE_FILE = "ArceusBackDeck.jpg"

START_SCREEN_MUSIC_FILE = "start music.mp3"
PLAYING_MUSIC_FILE = "BGM2.0.mp3"
BUTTON_CLICK_SOUND_FILE = "Click SFX.mp3"
CARD_CLICK_SOUND_FILE = "card click.mp3"
CARD_PLACE_SOUND_FILE = "place card.mp3"
DRAW_FLIP_SOUND_FILE = "draw card easy.mp3"
VICTORY_SOUND_FILE = "Victory SFX.mp3"

bg = load_optional_image(BACKGROUND_IMAGE_FILE)
cover_image = load_optional_image(COVER_IMAGE_FILE)
start_button_image = load_optional_image(START_BUTTON_IMAGE_FILE)
card_back_image = load_optional_image(CARD_BACK_IMAGE_FILE)

button_click_sound = load_optional_sound(BUTTON_CLICK_SOUND_FILE)
card_click_sound = load_optional_sound(CARD_CLICK_SOUND_FILE)
card_place_sound = load_optional_sound(CARD_PLACE_SOUND_FILE)
draw_flip_sound = load_optional_sound(DRAW_FLIP_SOUND_FILE)
victory_sound = load_optional_sound(VICTORY_SOUND_FILE)

music_muted = False
current_music_file = None
current_music_volume = 0.6


# Colors
MENU = (70, 105, 120)
OPTION1 = (96, 133, 145)
OPTION2 = (121, 157, 162)
RED = (166, 183, 79)
BLUE = (114, 143, 143)
GREEN = (82, 122, 108)
ORANGE = (154, 165, 148)
WHITE = (255, 255, 255)
BLACK = (22, 25, 25)
CARD_FACE = (247, 244, 235)
CARD_BORDER = (255, 255, 255)
BOX_COLOR = (209, 198, 177)
SHADOW = (0, 0, 0, 70)
FOUNDATION_TINT = (238, 230, 210)


# Fonts
font = pygame.font.Font(None, 30)
small_font = pygame.font.Font(None, 24)
info_font = pygame.font.Font(None, 20)
card_font = pygame.font.SysFont("timesnewroman", 27, bold=True)
card_small_font = pygame.font.SysFont("timesnewroman", 19, bold=True)
BUTTON_FONT = pygame.font.SysFont("timesnewroman", 28)
OPTION_FONT = pygame.font.SysFont("timesnewroman", 20)
STATS_FONT = pygame.font.SysFont("timesnewroman", 23)


# Board geometry
CARD_W = 95
CARD_H = 140
TOP_Y = 25
TABLEAU_Y = 200
FACE_DOWN_OFFSET = 18
FACE_UP_OFFSET = 28
STOCK_POS = (170, TOP_Y)
WASTE_POS = (300, TOP_Y)
WASTE_SPREAD = 32
FOUNDATION_POSITIONS = [(620, TOP_Y), (720, TOP_Y), (820, TOP_Y), (920, TOP_Y)]
TABLEAU_XS = [320, 420, 520, 620, 720, 820, 920]


# Animation and physics tuning
DRAW_ANIMATION_DURATION = 520
MOVE_ANIMATION_DURATION = 380
SHUFFLE_ANIMATION_DURATION = 850
SHAKE_ANIMATION_DURATION = 360
SHAKE_DISTANCE = 9
VICTORY_SHUFFLE_ANIMATION_DURATION = 2200
DRAG_STIFFNESS = 55
DRAG_DAMPING = 13


RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
SUITS = ["♠", "♥", "♦", "♣"]
SUIT_SYMBOLS = {suit: suit for suit in SUITS}
RED_SUITS = {"♥", "♦"}
STATS_FILE = "solitaire_stats.json"
DIFFICULTIES = {
    "easy": {"label": "Easy", "draw_count": 1},
    "hard": {"label": "Hard", "draw_count": 3},
}


def blank_stats_bucket():
    return {
        "wins": 0,
        "wins_without_undo": 0,
        "total_score": 0,
        "best_score": None,
        "total_time": 0,
        "best_time": None,
        "most_time": None,
    }


def load_stats():
    loaded_stats = {key: blank_stats_bucket() for key in DIFFICULTIES}
    if not os.path.exists(STATS_FILE):
        return loaded_stats
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as stats_file:
            saved_stats = json.load(stats_file)
    except (OSError, json.JSONDecodeError):
        return loaded_stats

    for key in DIFFICULTIES:
        if isinstance(saved_stats.get(key), dict):
            loaded_stats[key].update(saved_stats[key])
    return loaded_stats


def save_stats(loaded_stats):
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as stats_file:
            json.dump(loaded_stats, stats_file, indent=2)
    except OSError:
        pass


stats = load_stats()


class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.face_up = False

    @property
    def color(self):
        return "red" if self.suit in RED_SUITS else "black"

    @property
    def label(self):
        return f"{RANKS[self.rank - 1]}{SUIT_SYMBOLS[self.suit]}"


class SolitaireGame:
    def __init__(self):
        self.difficulty = "easy"
        self.draw_count = DIFFICULTIES[self.difficulty]["draw_count"]
        self.reset()

    def reset(self):
        deck = [Card(suit, rank) for suit in SUITS for rank in range(1, 14)]
        random.shuffle(deck)

        self.tableau = [[] for _ in range(7)]
        for column in range(7):
            for _ in range(column + 1):
                self.tableau[column].append(deck.pop())
            self.tableau[column][-1].face_up = True

        self.stock = deck
        self.waste = []
        self.foundations = [[] for _ in range(4)]
        self.score = 0
        self.moves = 0
        self.start_ticks = pygame.time.get_ticks()
        self.winning_elapsed = None
        self.undo_stack = []
        self.message = ""
        self.message_until = 0
        self.victory_played = False
        self.auto_completed = False
        self.undo_used = False
        self.draw_animation = None
        self.shuffle_animation = None
        self.shake_animation = None
        self.victory_shuffle_animation = None

    def set_difficulty(self, difficulty):
        if difficulty not in DIFFICULTIES:
            return
        self.difficulty = difficulty
        self.draw_count = DIFFICULTIES[difficulty]["draw_count"]
        self.reset()
        self.show_message(f"{DIFFICULTIES[difficulty]['label']} draw {self.draw_count}", 1800)

    def snapshot(self):
        def clone_stack(stack):
            return [(card.suit, card.rank, card.face_up) for card in stack]

        return {
            "stock": clone_stack(self.stock),
            "waste": clone_stack(self.waste),
            "tableau": [clone_stack(column) for column in self.tableau],
            "foundations": [clone_stack(stack) for stack in self.foundations],
            "score": self.score,
            "moves": self.moves,
            "start_ticks": self.start_ticks,
            "winning_elapsed": self.winning_elapsed,
            "victory_played": self.victory_played,
            "auto_completed": self.auto_completed,
            "undo_used": self.undo_used,
        }

    def restore(self, state):
        def rebuild(stack):
            cards = []
            for suit, rank, face_up in stack:
                card = Card(suit, rank)
                card.face_up = face_up
                cards.append(card)
            return cards

        self.stock = rebuild(state["stock"])
        self.waste = rebuild(state["waste"])
        self.tableau = [rebuild(column) for column in state["tableau"]]
        self.foundations = [rebuild(stack) for stack in state["foundations"]]
        self.score = state["score"]
        self.moves = state["moves"]
        self.start_ticks = state["start_ticks"]
        self.winning_elapsed = state.get("winning_elapsed")
        self.victory_played = state["victory_played"]
        self.auto_completed = state.get("auto_completed", False)
        self.undo_used = state.get("undo_used", False)
        self.draw_animation = None
        self.shuffle_animation = None
        self.shake_animation = None
        self.victory_shuffle_animation = None

    def remember(self):
        self.undo_stack.append(self.snapshot())
        if len(self.undo_stack) > 100:
            self.undo_stack.pop(0)

    def undo(self):
        if not self.undo_stack:
            self.show_message("Nothing to undo")
            return False
        self.restore(self.undo_stack.pop())
        self.undo_used = True
        self.show_message("Undo")
        return True

    def show_message(self, text, duration=1600):
        self.message = text
        self.message_until = pygame.time.get_ticks() + duration

    def start_victory_shuffle_animation(self):
        entries = []
        for foundation_index, foundation in enumerate(self.foundations):
            start_rect = pygame.Rect(FOUNDATION_POSITIONS[foundation_index], (CARD_W, CARD_H))
            for card_index, card in enumerate(foundation):
                target_x = 245 + ((card_index * 73 + foundation_index * 41) % 690)
                target_y = 175 + ((card_index * 37 + foundation_index * 83) % 380)
                entries.append(
                    {
                        "card": card,
                        "start_rect": start_rect.copy(),
                        "target_rect": pygame.Rect(target_x, target_y, CARD_W, CARD_H),
                        "delay": (card_index + foundation_index * 3) * 18,
                        "phase": random.uniform(0, math.tau),
                    }
                )

        random.shuffle(entries)
        self.victory_shuffle_animation = {
            "start_ticks": pygame.time.get_ticks(),
            "entries": entries,
        }

    def draw_stock(self):
        if self.stock:
            self.remember()
            drawn_cards = []
            for _ in range(min(self.draw_count, len(self.stock))):
                card = self.stock.pop()
                card.face_up = True
                self.waste.append(card)
                drawn_cards.append(card)

            self.moves += 1
            self.draw_animation = {
                "cards": drawn_cards,
                "draw_count": self.draw_count,
                "start_ticks": pygame.time.get_ticks(),
            }
            play_sound(card_click_sound)
            play_sound(draw_flip_sound)
        elif self.waste:
            self.remember()
            recycled_cards = self.waste[::-1]
            self.waste = []
            for card in recycled_cards:
                card.face_up = False
            self.stock = recycled_cards
            self.moves += 1
            self.score = max(0, self.score - 20)
            self.draw_animation = None
            play_sound(card_click_sound)

    def shuffle_stock(self):
        available_cards = self.stock + self.waste
        if len(available_cards) < 2:
            self.show_message("Not enough cards to shuffle")
            return False

        self.remember()
        for card in available_cards:
            card.face_up = False

        random.shuffle(available_cards)
        self.stock = available_cards
        self.waste = []
        self.moves += 1
        self.score = max(0, self.score - 10)
        self.draw_animation = None
        self.shuffle_animation = {
            "start_ticks": pygame.time.get_ticks(),
            "card_count": min(8, len(self.stock)),
        }
        self.show_message("Stock shuffled")
        play_sound(card_click_sound)
        return True

    def can_place_on_foundation(self, card, foundation_index):
        foundation = self.foundations[foundation_index]
        if not foundation:
            return card.rank == 1
        return card.suit == foundation[-1].suit and card.rank == foundation[-1].rank + 1

    def can_place_on_tableau(self, card, column_index):
        column = self.tableau[column_index]
        if not column:
            return card.rank == 13
        target = column[-1]
        return target.face_up and card.color != target.color and card.rank == target.rank - 1

    def remove_from_source(self, source):
        source_type, index, start_index = source
        if source_type == "waste":
            return [self.waste.pop()]
        if source_type == "foundation":
            return [self.foundations[index].pop()]
        cards = self.tableau[index][start_index:]
        self.tableau[index] = self.tableau[index][:start_index]
        return cards

    def reveal_after_move(self, source):
        if source[0] != "tableau":
            return
        column = self.tableau[source[1]]
        if column and not column[-1].face_up:
            column[-1].face_up = True
            self.score += 5

    def move_to_foundation(self, source, foundation_index):
        cards = self.peek_source_cards(source)
        if len(cards) != 1 or not self.can_place_on_foundation(cards[0], foundation_index):
            self.show_message("Only A to K by suit")
            return False

        self.remember()
        moved = self.remove_from_source(source)
        self.foundations[foundation_index].extend(moved)
        self.reveal_after_move(source)
        self.moves += 1
        self.score += 10
        play_sound(card_place_sound)
        self.check_victory()
        return True

    def move_to_tableau(self, source, column_index):
        cards = self.peek_source_cards(source)
        if not cards or not self.can_place_on_tableau(cards[0], column_index):
            self.show_message("Build down by alternating color")
            return False

        self.remember()
        moved = self.remove_from_source(source)
        self.tableau[column_index].extend(moved)
        self.reveal_after_move(source)
        self.moves += 1
        play_sound(card_place_sound)
        return True

    def peek_source_cards(self, source):
        source_type, index, start_index = source
        if source_type == "waste":
            return self.waste[-1:] if self.waste else []
        if source_type == "foundation":
            return self.foundations[index][-1:] if self.foundations[index] else []
        return self.tableau[index][start_index:]

    def auto_move_to_foundation(self, source):
        cards = self.peek_source_cards(source)
        if len(cards) != 1:
            return False
        for foundation_index in range(4):
            if self.can_place_on_foundation(cards[0], foundation_index):
                return self.move_to_foundation(source, foundation_index)
        return False

    def find_hint(self):
        sources = []
        if self.waste:
            sources.append(("waste", None, None))
        for column_index, column in enumerate(self.tableau):
            for card_index, card in enumerate(column):
                if card.face_up:
                    sources.append(("tableau", column_index, card_index))
                    break

        for source in sources:
            cards = self.peek_source_cards(source)
            if len(cards) == 1:
                for foundation_index in range(4):
                    if self.can_place_on_foundation(cards[0], foundation_index):
                        source_name = "waste" if source[0] == "waste" else f"column {source[1] + 1}"
                        return f"Move {cards[0].label} from {source_name} to a foundation"

        for source in sources:
            cards = self.peek_source_cards(source)
            if not cards:
                continue
            for column_index in range(7):
                if source[0] == "tableau" and source[1] == column_index:
                    continue
                if self.can_place_on_tableau(cards[0], column_index):
                    source_name = "waste" if source[0] == "waste" else f"column {source[1] + 1}"
                    return f"Move {cards[0].label} from {source_name} to column {column_index + 1}"

        if self.stock:
            return "Draw from the stock"
        if self.waste:
            return "Recycle the waste pile into the stock"
        return "No obvious moves"

    def all_tableau_cards_visible(self):
        return all(card.face_up for column in self.tableau for card in column)

    def auto_complete_if_ready(self):
        if self.auto_completed or self.victory_played or not self.all_tableau_cards_visible():
            return False

        movable = True
        while movable:
            movable = False
            sources = []
            if self.waste:
                sources.append(("waste", None, None))
            for column_index, column in enumerate(self.tableau):
                if column:
                    sources.append(("tableau", column_index, len(column) - 1))

            for source in sources:
                cards = self.peek_source_cards(source)
                if len(cards) != 1:
                    continue
                for foundation_index in range(4):
                    if self.can_place_on_foundation(cards[0], foundation_index):
                        self.move_to_foundation(source, foundation_index)
                        movable = True
                        break
                if movable:
                    break

        self.auto_completed = all(len(foundation) == 13 for foundation in self.foundations)
        return self.auto_completed

    def check_victory(self):
        won = all(len(foundation) == 13 for foundation in self.foundations)
        if won and not self.victory_played:
            self.victory_played = True
            self.winning_elapsed = self.elapsed_seconds()
            self.record_win()
            self.show_message("Victory!", 4000)
            self.start_victory_shuffle_animation()
            play_sound(victory_sound)
        return won

    def record_win(self):
        bucket = stats[self.difficulty]
        elapsed = self.elapsed_seconds()
        bucket["wins"] += 1
        if not self.undo_used:
            bucket["wins_without_undo"] += 1
        bucket["total_score"] += self.score
        bucket["best_score"] = self.score if bucket["best_score"] is None else max(bucket["best_score"], self.score)
        bucket["total_time"] += elapsed
        bucket["best_time"] = elapsed if bucket["best_time"] is None else min(bucket["best_time"], elapsed)
        bucket["most_time"] = elapsed if bucket["most_time"] is None else max(bucket["most_time"], elapsed)
        save_stats(stats)

    def elapsed_seconds(self):
        if self.winning_elapsed is not None:
            return self.winning_elapsed
        return max(0, (pygame.time.get_ticks() - self.start_ticks) // 1000)


def ease_in_out(progress):
    progress = max(0, min(1, progress))
    return progress * progress * (3 - (2 * progress))


def ease_out_cubic(progress):
    progress = max(0, min(1, progress))
    return 1 - pow(1 - progress, 3)


def spring_follow(position, target, velocity, dt):
    dx = target[0] - position[0]
    dy = target[1] - position[1]

    velocity[0] += dx * DRAG_STIFFNESS * dt
    velocity[1] += dy * DRAG_STIFFNESS * dt

    damping = max(0, 1 - DRAG_DAMPING * dt)
    velocity[0] *= damping
    velocity[1] *= damping

    position[0] += velocity[0] * dt
    position[1] += velocity[1] * dt

    return position, velocity


def interpolate_rect(start_rect, end_rect, progress):
    eased = ease_in_out(progress)
    x = start_rect.x + (end_rect.x - start_rect.x) * eased
    y = start_rect.y + (end_rect.y - start_rect.y) * eased
    return pygame.Rect(round(x), round(y), CARD_W, CARD_H)


def interpolate_rect_with_arc(start_rect, end_rect, progress):
    progress = max(0, min(1, progress))
    eased = ease_out_cubic(progress)
    x = start_rect.x + (end_rect.x - start_rect.x) * eased
    y = start_rect.y + (end_rect.y - start_rect.y) * eased

    arc_lift = 18 * (1 - abs((progress * 2) - 1))
    y -= arc_lift
    return pygame.Rect(round(x), round(y), CARD_W, CARD_H)


def draw_button(text, color, pos):
    return draw_button_custom(text, color, pos, 150, 40)


def draw_button_custom(text, color, pos, width, height, button_font=BUTTON_FONT):
    rect = pygame.Rect(pos, (width, height))
    pygame.draw.rect(canvas, color, rect, border_radius=10)
    label = button_font.render(text, True, WHITE)
    canvas.blit(label, label.get_rect(center=rect.center))
    return rect


def draw_mute_button():
    label = "Music" if music_muted else "Mute"
    color = ORANGE if music_muted else MENU
    return draw_button_custom(label, color, (1018, TOP_Y), 52, 35, OPTION_FONT)


def draw_start_button(start_button_rect, animation_progress):
    scale = 1.0 - (0.08 * animation_progress)
    animated_width = int(start_button_rect.width * scale)
    animated_height = int(start_button_rect.height * scale)
    animated_rect = pygame.Rect(0, 0, animated_width, animated_height)
    animated_rect.center = start_button_rect.center

    if start_button_image:
        start_button_scaled = pygame.transform.smoothscale(start_button_image, animated_rect.size)
        canvas.blit(start_button_scaled, animated_rect)
    else:
        shadow_rect = animated_rect.copy()
        shadow_rect.y += 6
        pygame.draw.rect(canvas, (45, 70, 75), shadow_rect, border_radius=15)
        pygame.draw.rect(canvas, BLUE, animated_rect, border_radius=15)
        pygame.draw.rect(canvas, (170, 210, 210), animated_rect, width=3, border_radius=15)
        start_text = BUTTON_FONT.render("Start", True, WHITE)
        canvas.blit(start_text, start_text.get_rect(center=animated_rect.center))


def draw_card_back(rect):
    pygame.draw.rect(canvas, BOX_COLOR, rect, border_radius=15)
    if card_back_image:
        scaled = pygame.transform.smoothscale(card_back_image, (rect.w - 10, rect.h - 10))
        canvas.blit(scaled, scaled.get_rect(center=rect.center))
    else:
        pygame.draw.rect(canvas, MENU, rect.inflate(-10, -10), border_radius=12)
    pygame.draw.rect(canvas, CARD_BORDER, rect, width=3, border_radius=15)


def draw_placeholder(rect, text="", tint=BOX_COLOR):
    pygame.draw.rect(canvas, tint, rect, border_radius=15)
    pygame.draw.rect(canvas, WHITE, rect, width=3, border_radius=15)
    if text:
        label = small_font.render(text, True, (100, 105, 95))
        canvas.blit(label, label.get_rect(center=rect.center))


def draw_card(card, rect, selected=False):
    shadow = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(shadow, SHADOW, shadow.get_rect(), border_radius=15)
    canvas.blit(shadow, (rect.x + 3, rect.y + 4))

    pygame.draw.rect(canvas, CARD_FACE, rect, border_radius=15)
    border_color = (255, 232, 120) if selected else CARD_BORDER
    pygame.draw.rect(canvas, border_color, rect, width=3, border_radius=15)

    text_color = (184, 38, 38) if card.color == "red" else BLACK
    label = card_font.render(card.label, True, text_color)
    canvas.blit(label, (rect.x + 9, rect.y + 8))

    center_symbol = pygame.font.SysFont("timesnewroman", 48, bold=True).render(
        SUIT_SYMBOLS[card.suit], True, text_color
    )
    canvas.blit(center_symbol, center_symbol.get_rect(center=rect.center))

    bottom = card_small_font.render(card.label, True, text_color)
    rotated = pygame.transform.rotate(bottom, 180)
    canvas.blit(rotated, (rect.right - rotated.get_width() - 9, rect.bottom - rotated.get_height() - 8))


def draw_flip_animation_card(card, start_rect, end_rect, progress):
    travel_progress = min(1, progress * 1.25)
    center_rect = interpolate_rect(start_rect, end_rect, travel_progress)
    flip_progress = max(0, min(1, progress))

    if flip_progress < 0.5:
        face_width = max(5, int(CARD_W * (1 - flip_progress * 2)))
        face_rect = pygame.Rect(0, 0, face_width, CARD_H)
        face_rect.center = center_rect.center
        if face_width < 30:
            pygame.draw.rect(canvas, BOX_COLOR, face_rect, border_radius=8)
            pygame.draw.rect(canvas, CARD_BORDER, face_rect, width=2, border_radius=8)
        else:
            draw_card_back(face_rect)
    else:
        face_width = max(5, int(CARD_W * ((flip_progress - 0.5) * 2)))
        face_rect = pygame.Rect(0, 0, face_width, CARD_H)
        face_rect.center = center_rect.center
        if face_width < 30:
            pygame.draw.rect(canvas, CARD_FACE, face_rect, border_radius=8)
            pygame.draw.rect(canvas, CARD_BORDER, face_rect, width=2, border_radius=8)
        else:
            draw_card(card, face_rect)


def draw_draw_animation(game):
    animation = game.draw_animation
    if not animation:
        return

    elapsed = pygame.time.get_ticks() - animation["start_ticks"]
    progress = elapsed / DRAW_ANIMATION_DURATION
    if progress >= 1:
        game.draw_animation = None
        return

    source_rect = pygame.Rect(STOCK_POS, (CARD_W, CARD_H))
    drawn_cards = animation["cards"]
    if animation["draw_count"] == 1:
        target_rect = pygame.Rect(WASTE_POS, (CARD_W, CARD_H))
        draw_flip_animation_card(drawn_cards[-1], source_rect, target_rect, progress)
        return

    for index, card in enumerate(drawn_cards):
        target_rect = pygame.Rect(WASTE_POS[0] + index * WASTE_SPREAD, WASTE_POS[1], CARD_W, CARD_H)
        card_progress = max(0, min(1, (progress - index * 0.12) / 0.76))
        moving_rect = interpolate_rect_with_arc(source_rect, target_rect, card_progress)
        if card_progress < 0.55:
            draw_card_back(moving_rect)
        else:
            draw_card(card, moving_rect)


def draw_shuffle_animation(game):
    animation = game.shuffle_animation
    if not animation:
        return

    elapsed = pygame.time.get_ticks() - animation["start_ticks"]
    progress = elapsed / SHUFFLE_ANIMATION_DURATION
    if progress >= 1:
        game.shuffle_animation = None
        return

    stock_rect = pygame.Rect(STOCK_POS, (CARD_W, CARD_H))
    pulse = 1 - abs(progress * 2 - 1)

    for index in range(animation["card_count"]):
        side = -1 if index % 2 == 0 else 1
        offset_x = int(side * pulse * (18 + index * 4))
        offset_y = int((index - animation["card_count"] / 2) * pulse * 4)
        rect = pygame.Rect(stock_rect.x + offset_x, stock_rect.y + offset_y, CARD_W, CARD_H)
        draw_card_back(rect)


def start_shake_animation(game, cards, rects):
    if not cards or not rects:
        return

    game.shake_animation = {
        "start_ticks": pygame.time.get_ticks(),
        "cards": cards[:],
        "rects": [rect.copy() for rect in rects],
    }


def draw_shake_animation(game):
    animation = game.shake_animation
    if not animation:
        return

    elapsed = pygame.time.get_ticks() - animation["start_ticks"]
    progress = elapsed / SHAKE_ANIMATION_DURATION
    if progress >= 1:
        game.shake_animation = None
        return

    fade = 1 - progress
    offset_x = round(math.sin(progress * math.tau * 4) * SHAKE_DISTANCE * fade)
    for card, base_rect in zip(animation["cards"], animation["rects"]):
        rect = base_rect.move(offset_x, 0)
        if card is None:
            draw_card_back(rect)
        else:
            draw_card(card, rect, True)


def draw_victory_shuffle_animation(game):
    animation = game.victory_shuffle_animation
    if not animation:
        return

    elapsed = pygame.time.get_ticks() - animation["start_ticks"]
    if elapsed >= VICTORY_SHUFFLE_ANIMATION_DURATION:
        game.victory_shuffle_animation = None
        return

    for entry in animation["entries"]:
        card_elapsed = elapsed - entry["delay"]
        if card_elapsed < 0:
            continue

        progress = min(1, card_elapsed / (VICTORY_SHUFFLE_ANIMATION_DURATION * 0.72))
        rect = interpolate_rect_with_arc(entry["start_rect"], entry["target_rect"], progress)
        wobble = math.sin((progress * math.tau * 2) + entry["phase"])
        rect.x += round(wobble * 10 * (1 - progress))
        rect.y += round(math.cos((progress * math.tau * 2) + entry["phase"]) * 6 * (1 - progress))



def get_waste_rects(game):
    visible_count = min(game.draw_count, len(game.waste))
    start_index = len(game.waste) - visible_count
    return [
        (pygame.Rect(WASTE_POS[0] + display_index * WASTE_SPREAD, WASTE_POS[1], CARD_W, CARD_H), card_index)
        for display_index, card_index in enumerate(range(start_index, len(game.waste)))
    ]


def build_card_rects(game):
    rects = {"stock": pygame.Rect(STOCK_POS, (CARD_W, CARD_H)), "waste": [], "foundations": {}, "tableau": []}
    rects["waste"] = get_waste_rects(game)

    for index in range(4):
        rects["foundations"][index] = pygame.Rect(FOUNDATION_POSITIONS[index], (CARD_W, CARD_H))

    for column_index, column in enumerate(game.tableau):
        column_rects = []
        y = TABLEAU_Y
        for card_index, card in enumerate(column):
            rect = pygame.Rect(TABLEAU_XS[column_index], y, CARD_W, CARD_H)
            column_rects.append((rect, card_index))
            y += FACE_UP_OFFSET if card.face_up else FACE_DOWN_OFFSET
        if not column:
            column_rects.append((pygame.Rect(TABLEAU_XS[column_index], TABLEAU_Y, CARD_W, CARD_H), None))
        rects["tableau"].append(column_rects)

    return rects


def should_hide_source_card(game, hidden_source, source_type, source_index, card_index):
    if not hidden_source or hidden_source[0] != source_type:
        return False
    if source_type == "waste":
        return card_index == len(game.waste) - 1
    if source_type == "foundation":
        return hidden_source[1] == source_index and card_index == len(game.foundations[source_index]) - 1
    return hidden_source[1] == source_index and card_index >= hidden_source[2]


def draw_game_board(game, selected_source, hidden_source=None):
    if bg:
        canvas.blit(pygame.transform.smoothscale(bg, GAME_SIZE), (0, 0))
    else:
        canvas.fill((34, 84, 69))

    rects = build_card_rects(game)

    stock_rect = rects["stock"]
    if game.stock:
        draw_card_back(stock_rect)
        stock_count = small_font.render(str(len(game.stock)), True, WHITE)
        canvas.blit(stock_count, stock_count.get_rect(center=(stock_rect.centerx, stock_rect.bottom - 18)))
    else:
        draw_placeholder(stock_rect, "Recycle")
    draw_shuffle_animation(game)

    for slot_index in range(game.draw_count):
        waste_rect = pygame.Rect(WASTE_POS[0] + slot_index * WASTE_SPREAD, WASTE_POS[1], CARD_W, CARD_H)
        draw_placeholder(waste_rect)

    for rect, card_index in rects["waste"]:
        if should_hide_source_card(game, hidden_source, "waste", None, card_index):
            continue
        draw_card(
            game.waste[card_index],
            rect,
            selected_source == ("waste", None, None) and card_index == len(game.waste) - 1,
        )
    draw_draw_animation(game)

    difficulty_text = small_font.render(
        f"{DIFFICULTIES[game.difficulty]['label']} draw {game.draw_count}",
        True,
        WHITE,
    )
    canvas.blit(difficulty_text, difficulty_text.get_rect(center=(235, TOP_Y + CARD_H + 22)))

    for foundation_index in range(4):
        rect = rects["foundations"][foundation_index]
        draw_placeholder(rect, "A", FOUNDATION_TINT)
        if game.foundations[foundation_index]:
            card_index = len(game.foundations[foundation_index]) - 1
            if should_hide_source_card(game, hidden_source, "foundation", foundation_index, card_index):
                continue
            draw_card(
                game.foundations[foundation_index][-1],
                rect,
                selected_source == ("foundation", foundation_index, None),
            )

    for column_index, column in enumerate(game.tableau):
        if not column:
            empty_rect = rects["tableau"][column_index][0][0]
            draw_placeholder(empty_rect, "K")
            continue

        for rect, card_index in rects["tableau"][column_index]:
            card = column[card_index]
            selected = (
                selected_source
                and selected_source[0] == "tableau"
                and selected_source[1] == column_index
                and card_index >= selected_source[2]
            )
            if should_hide_source_card(game, hidden_source, "tableau", column_index, card_index):
                continue
            if card.face_up:
                draw_card(card, rect, selected)
            else:
                draw_card_back(rect)

    draw_shake_animation(game)
    draw_victory_shuffle_animation(game)

    if game.message and pygame.time.get_ticks() < game.message_until:
        message = font.render(game.message, True, WHITE)
        bg_rect = message.get_rect(center=(DEFAULT_WIDTH // 2, 678)).inflate(30, 12)
        pygame.draw.rect(canvas, (45, 65, 70), bg_rect, border_radius=8)
        canvas.blit(message, message.get_rect(center=bg_rect.center))

    return rects


def draw_status_box(game):
    box_rect = pygame.Rect(20, 565, 160, 145)
    pygame.draw.rect(canvas, BOX_COLOR, box_rect, border_radius=16)
    pygame.draw.rect(canvas, WHITE, box_rect, width=2, border_radius=16)

    elapsed = game.elapsed_seconds()
    minutes = elapsed // 60
    seconds = elapsed % 60

    rows = [
        f"Score {game.score}",
        f"Time {minutes:02}:{seconds:02}",
        f"Moves {game.moves}",
    ]
    for index, row in enumerate(rows):
        label = small_font.render(row, True, WHITE)
        canvas.blit(label, label.get_rect(center=(box_rect.centerx, box_rect.y + 36 + index * 35)))


def source_from_click(game, rects, mouse_pos):
    if rects["stock"].collidepoint(mouse_pos):
        return ("stock", None, None)

    if rects["waste"] and rects["waste"][-1][0].collidepoint(mouse_pos):
        return ("waste", None, None)

    for foundation_index, rect in rects["foundations"].items():
        if rect.collidepoint(mouse_pos) and game.foundations[foundation_index]:
            return ("foundation", foundation_index, None)

    for column_index in range(6, -1, -1):
        column = game.tableau[column_index]
        column_rects = rects["tableau"][column_index]
        for rect, card_index in reversed(column_rects):
            if card_index is not None and rect.collidepoint(mouse_pos) and column[card_index].face_up:
                return ("tableau", column_index, card_index)

    return None


def destination_from_click(rects, mouse_pos):
    for foundation_index, rect in rects["foundations"].items():
        if rect.collidepoint(mouse_pos):
            return ("foundation", foundation_index)

    for column_index, column_rects in enumerate(rects["tableau"]):
        bottom_rect = column_rects[-1][0]
        target_rect = bottom_rect if column_rects[-1][1] is None else bottom_rect.inflate(0, FACE_UP_OFFSET)
        if target_rect.collidepoint(mouse_pos):
            return ("tableau", column_index)

    return None


def get_source_card_rects(game, rects, source):
    source_type, index, start_index = source
    if source_type == "waste":
        return [rects["waste"][-1][0]]
    if source_type == "foundation":
        return [rects["foundations"][index]]
    return [rect for rect, card_index in rects["tableau"][index] if card_index is not None and card_index >= start_index]


def get_destination_card_rects(game, rects, destination, cards):
    destination_type, index = destination
    if destination_type == "foundation":
        return [rects["foundations"][index]]

    y = TABLEAU_Y
    for card in game.tableau[index]:
        y += FACE_UP_OFFSET if card.face_up else FACE_DOWN_OFFSET
    return [
        pygame.Rect(TABLEAU_XS[index], y + card_index * FACE_UP_OFFSET, CARD_W, CARD_H)
        for card_index in range(len(cards))
    ]


def get_no_move_shake_cards(game, rects):
    cards = []
    card_rects = []

    if game.waste and rects["waste"]:
        cards.append(game.waste[-1])
        card_rects.append(rects["waste"][-1][0])

    for column_index, column in enumerate(game.tableau):
        if not column:
            continue
        for rect, card_index in reversed(rects["tableau"][column_index]):
            if card_index is not None and column[card_index].face_up:
                cards.append(column[card_index])
                card_rects.append(rect)
                break

    return cards, card_rects


def get_blocked_card_shake(game, rects, mouse_pos):
    for column_index in range(6, -1, -1):
        column = game.tableau[column_index]
        for rect, card_index in reversed(rects["tableau"][column_index]):
            if card_index is not None and rect.collidepoint(mouse_pos) and not column[card_index].face_up:
                return [None], [rect]

    if rects["stock"].collidepoint(mouse_pos) and not game.stock and not game.waste:
        return [None], [rects["stock"]]

    return [], []


def start_drag(game, rects, mouse_pos):
    source = source_from_click(game, rects, mouse_pos)
    if not source or source[0] == "stock":
        return None

    cards = game.peek_source_cards(source)
    if not cards:
        return None

    origin_rects = get_source_card_rects(game, rects, source)
    play_sound(card_click_sound)
    return {
        "source": source,
        "cards": cards[:],
        "origin_rects": origin_rects,
        "offset": (mouse_pos[0] - origin_rects[0].x, mouse_pos[1] - origin_rects[0].y),
        "start_pos": mouse_pos,
        "moved": False,
        "position": [float(origin_rects[0].x), float(origin_rects[0].y)],
        "target": [float(origin_rects[0].x), float(origin_rects[0].y)],
        "velocity": [0.0, 0.0],
        "current": origin_rects[0].copy(),
    }


def update_drag(dragging_cards, mouse_pos, dt):
    if not dragging_cards:
        return

    offset_x, offset_y = dragging_cards["offset"]
    dragging_cards["target"] = [
        float(mouse_pos[0] - offset_x),
        float(mouse_pos[1] - offset_y),
    ]

    dragging_cards["position"], dragging_cards["velocity"] = spring_follow(
        dragging_cards["position"],
        dragging_cards["target"],
        dragging_cards["velocity"],
        dt,
    )

    dragging_cards["current"] = pygame.Rect(
        round(dragging_cards["position"][0]),
        round(dragging_cards["position"][1]),
        CARD_W,
        CARD_H,
    )

    start_x, start_y = dragging_cards["start_pos"]
    if abs(mouse_pos[0] - start_x) > 5 or abs(mouse_pos[1] - start_y) > 5:
        dragging_cards["moved"] = True


def drop_drag(game, rects, dragging_cards, mouse_pos):
    if not dragging_cards:
        return None

    destination = destination_from_click(rects, mouse_pos)
    source = dragging_cards["source"]
    cards = dragging_cards["cards"]
    valid_move = False

    if destination:
        destination_type, destination_index = destination
        if destination_type == "foundation":
            valid_move = len(cards) == 1 and game.can_place_on_foundation(cards[0], destination_index)
        elif destination_type == "tableau":
            valid_move = game.can_place_on_tableau(cards[0], destination_index)

    first_rect = dragging_cards["current"]
    from_rects = [
        pygame.Rect(first_rect.x, first_rect.y + index * FACE_UP_OFFSET, CARD_W, CARD_H)
        for index in range(len(cards))
    ]
    to_rects = get_destination_card_rects(game, rects, destination, cards) if valid_move else dragging_cards["origin_rects"]

    if not valid_move:
        game.show_message("Invalid move")
        start_shake_animation(game, cards, dragging_cards["origin_rects"])
        return None

    return {
        "source": source,
        "destination": destination,
        "cards": cards,
        "from_rects": from_rects,
        "to_rects": to_rects,
        "start_ticks": pygame.time.get_ticks(),
        "valid": valid_move,
    }


def build_move_animation(game, rects, source, destination, from_rects):
    cards = game.peek_source_cards(source)
    if not cards or not destination:
        return None

    destination_type, destination_index = destination
    if destination_type == "foundation":
        valid_move = len(cards) == 1 and game.can_place_on_foundation(cards[0], destination_index)
        if not valid_move:
            game.show_message("Only A to K by suit")
    else:
        valid_move = game.can_place_on_tableau(cards[0], destination_index)
        if not valid_move:
            game.show_message("Build down by alternating color")

    if not valid_move:
        start_shake_animation(game, cards, from_rects)
        return None

    return {
        "source": source,
        "destination": destination,
        "cards": cards[:],
        "from_rects": from_rects,
        "to_rects": get_destination_card_rects(game, rects, destination, cards),
        "start_ticks": pygame.time.get_ticks(),
        "valid": True,
    }


def handle_card_click(game, rects, selected_source, mouse_pos):
    clicked_source = source_from_click(game, rects, mouse_pos)

    if clicked_source and clicked_source[0] == "stock":
        game.draw_stock()
        return None

    clicked_destination = destination_from_click(rects, mouse_pos)
    if selected_source:
        if clicked_destination:
            destination_type, destination_index = clicked_destination
            if destination_type == "foundation":
                if game.move_to_foundation(selected_source, destination_index):
                    return None
                start_shake_animation(game, game.peek_source_cards(selected_source), get_source_card_rects(game, rects, selected_source))
            elif destination_type == "tableau":
                if game.move_to_tableau(selected_source, destination_index):
                    return None
                start_shake_animation(game, game.peek_source_cards(selected_source), get_source_card_rects(game, rects, selected_source))

        if clicked_source == selected_source:
            if not game.auto_move_to_foundation(selected_source):
                start_shake_animation(game, game.peek_source_cards(selected_source), get_source_card_rects(game, rects, selected_source))
            return None

    if clicked_source:
        play_sound(card_click_sound)
        return clicked_source

    return selected_source


def draw_dragging_cards(dragging_cards):
    if not dragging_cards:
        return
    base_rect = dragging_cards["current"]
    for index, card in enumerate(dragging_cards["cards"]):
        rect = pygame.Rect(base_rect.x, base_rect.y + index * FACE_UP_OFFSET, CARD_W, CARD_H)
        draw_card(card, rect, True)


def draw_move_animation(game, move_animation):
    if not move_animation:
        return None

    elapsed = pygame.time.get_ticks() - move_animation["start_ticks"]
    progress = elapsed / MOVE_ANIMATION_DURATION

    if progress >= 1:
        if move_animation["valid"]:
            destination_type, destination_index = move_animation["destination"]
            if destination_type == "foundation":
                game.move_to_foundation(move_animation["source"], destination_index)
            else:
                game.move_to_tableau(move_animation["source"], destination_index)
        return None

    for card, from_rect, to_rect in zip(move_animation["cards"], move_animation["from_rects"], move_animation["to_rects"]):
        moving_rect = interpolate_rect_with_arc(from_rect, to_rect, progress)
        draw_card(card, moving_rect, True)

    return move_animation


def format_stat_time(seconds):
    if seconds is None:
        return "--:--"
    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes:02}:{remaining_seconds:02}"


def draw_statistics():
    overlay = pygame.Surface(GAME_SIZE, pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 115))
    canvas.blit(overlay, (0, 0))

    panel = pygame.Rect(260, 100, 560, 470)
    pygame.draw.rect(canvas, (44, 65, 70), panel, border_radius=12)
    pygame.draw.rect(canvas, WHITE, panel, width=2, border_radius=12)

    title = BUTTON_FONT.render("Statistics", True, WHITE)
    canvas.blit(title, (panel.x + 26, panel.y + 20))

    y = panel.y + 75
    for difficulty in ("easy", "hard"):
        bucket = stats[difficulty]
        label = STATS_FONT.render(
            f"{DIFFICULTIES[difficulty]['label']} draw {DIFFICULTIES[difficulty]['draw_count']}",
            True,
            (255, 232, 120),
        )
        canvas.blit(label, (panel.x + 30, y))
        y += 34

        rows = [
            ("Wins", str(bucket["wins"])),
            ("Wins without undo", str(bucket["wins_without_undo"])),
            ("Best score", str(bucket["best_score"]) if bucket["best_score"] is not None else "--"),
            ("Best time", format_stat_time(bucket["best_time"])),
        ]
        for name, value in rows:
            name_text = small_font.render(name, True, (225, 235, 235))
            value_text = small_font.render(value, True, WHITE)
            canvas.blit(name_text, (panel.x + 46, y))
            canvas.blit(value_text, value_text.get_rect(topright=(panel.right - 46, y)))
            y += 28
        y += 24

    close_text = info_font.render("Press Esc or click outside to close.", True, (220, 230, 230))
    canvas.blit(close_text, (panel.x + 26, panel.bottom - 34))


def draw_instructions():
    overlay = pygame.Surface(GAME_SIZE, pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 115))
    canvas.blit(overlay, (0, 0))

    panel = pygame.Rect(230, 95, 620, 450)
    pygame.draw.rect(canvas, (44, 65, 70), panel, border_radius=12)
    pygame.draw.rect(canvas, WHITE, panel, width=2, border_radius=12)

    title = BUTTON_FONT.render("Klondike Solitaire Rules", True, WHITE)
    canvas.blit(title, (panel.x + 26, panel.y + 24))

    lines = [
        "Build tableau cards downward by rank and alternating color.",
        "Only Kings can move into empty tableau columns.",
        "Foundations start with Aces and build upward by suit.",
        "Drag cards with the mouse. The cards use spring motion while moving.",
        "Click a selected card again to auto-send it to foundation when valid.",
        "F11 toggles fullscreen. Esc closes panels.",
    ]

    y = panel.y + 82
    for line in lines:
        text = small_font.render(line, True, WHITE)
        canvas.blit(text, (panel.x + 34, y))
        y += 42


def draw_win_dialog(game):
    overlay = pygame.Surface(GAME_SIZE, pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 125))
    canvas.blit(overlay, (0, 0))

    panel = pygame.Rect(365, 220, 350, 230)
    pygame.draw.rect(canvas, (44, 65, 70), panel, border_radius=12)
    pygame.draw.rect(canvas, WHITE, panel, width=2, border_radius=12)

    title = BUTTON_FONT.render("You Won!", True, WHITE)
    canvas.blit(title, title.get_rect(center=(panel.centerx, panel.y + 50)))

    elapsed = game.elapsed_seconds()
    result = small_font.render(f"Time {elapsed // 60:02}:{elapsed % 60:02}   Score {game.score}", True, WHITE)
    canvas.blit(result, result.get_rect(center=(panel.centerx, panel.y + 92)))

    new_game_btn = draw_button_custom("New Game", RED, (panel.x + 42, panel.y + 145), 125, 42, OPTION_FONT)
    quit_btn = draw_button_custom("Quit", ORANGE, (panel.x + 185, panel.y + 145), 125, 42, OPTION_FONT)
    return new_game_btn, quit_btn


def main():
    game = SolitaireGame()
    menu_open = False
    difficulty_menu_open = False
    options_open = False
    instructions_open = False
    stats_open = False
    game_started = False
    start_animation_active = False
    start_animation_start = 0
    selected_source = None
    dragging_cards = None
    move_animation = None
    start_animation_duration = 650
    running = True

    play_music(START_SCREEN_MUSIC_FILE, 0.6)

    while running:
        dt = min(clock.tick(60) / 1000, 1 / 30)
        mouse_pos = get_canvas_mouse_pos()
        update_drag(dragging_cards, mouse_pos, dt)

        if not game_started:
            if cover_image:
                canvas.blit(pygame.transform.smoothscale(cover_image, GAME_SIZE), (0, 0))
            else:
                canvas.fill((30, 45, 50))
                title_text = BUTTON_FONT.render("Pokemon Solitaire", True, WHITE)
                canvas.blit(title_text, title_text.get_rect(center=(DEFAULT_WIDTH // 2, 260)))

            start_button_rect = pygame.Rect(0, 0, 200, 200)
            start_button_rect.midbottom = (DEFAULT_WIDTH // 2, 695)

            animation_progress = 0
            if start_animation_active:
                elapsed = pygame.time.get_ticks() - start_animation_start
                animation_progress = min(elapsed / start_animation_duration, 1)
                if animation_progress >= 1:
                    start_animation_active = False
                    game_started = True
                    play_music(PLAYING_MUSIC_FILE, 0.7)
                    continue

            eased_progress = ease_in_out(animation_progress)
            draw_start_button(start_button_rect, eased_progress)
            mute_btn = draw_mute_button()

            if start_animation_active:
                fade = pygame.Surface(GAME_SIZE, pygame.SRCALPHA)
                fade.fill((0, 0, 0, int(255 * eased_progress)))
                canvas.blit(fade, (0, 0))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F11:
                        toggle_fullscreen()
                    elif event.key == pygame.K_ESCAPE and fullscreen:
                        toggle_fullscreen()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if mute_btn.collidepoint(mouse_pos):
                        play_sound(button_click_sound)
                        toggle_music_mute()
                    elif start_button_rect.collidepoint(mouse_pos) and not start_animation_active:
                        play_sound(button_click_sound)
                        start_animation_active = True
                        start_animation_start = pygame.time.get_ticks()

            show_canvas()
            continue

        if game.auto_complete_if_ready():
            selected_source = None

        hidden_source = None
        if dragging_cards:
            hidden_source = dragging_cards["source"]
        elif move_animation:
            hidden_source = move_animation["source"]

        rects = draw_game_board(game, selected_source, hidden_source)
        move_animation = draw_move_animation(game, move_animation)
        draw_dragging_cards(dragging_cards)

        menu_btn = draw_button_custom("Menu", MENU, (25, 25), 110, 35)
        mute_btn = draw_mute_button()

        if menu_open:
            stats_btn = draw_button_custom("Stats", OPTION1, (25, 70), 110, 35)
            difficulty_btn = draw_button_custom("Difficulty", OPTION2, (25, 115), 110, 35, OPTION_FONT)
            if difficulty_menu_open:
                easy_btn = draw_button_custom("Easy", BLUE, (25, 160), 110, 35, OPTION_FONT)
                hard_btn = draw_button_custom("Hard", ORANGE, (25, 205), 110, 35, OPTION_FONT)
                fullscreen_y = 250
            else:
                easy_btn = None
                hard_btn = None
                fullscreen_y = 160
            fullscreen_text = "Windowed" if fullscreen else "Fullscreen"
            fullscreen_btn = draw_button_custom(fullscreen_text, MENU, (25, fullscreen_y), 110, 35, OPTION_FONT)
        else:
            stats_btn = None
            difficulty_btn = None
            easy_btn = None
            hard_btn = None
            fullscreen_btn = None

        shuffle_btn = draw_button("Shuffle", MENU, (25, 385))
        new_game_btn = draw_button("New Game", RED, (25, 430))
        options_btn = draw_button("Options", BLUE, (25, 475))

        if options_open:
            continue_btn = draw_button_custom("Continue", OPTION1, (190, 440), 135, 35, OPTION_FONT)
            restart_btn = draw_button_custom("Restart", OPTION2, (190, 480), 135, 35, OPTION_FONT)
            instructions_btn = draw_button_custom("Instructions", GREEN, (190, 520), 135, 35, OPTION_FONT)
            quit_btn = draw_button_custom("Quit", ORANGE, (190, 560), 135, 35, OPTION_FONT)
        else:
            continue_btn = None
            restart_btn = None
            instructions_btn = None
            quit_btn = None

        draw_status_box(game)
        hint_btn = draw_button("Hint", GREEN, (25, 530))
        undo_btn = draw_button("Undo", ORANGE, (25, 660))

        if instructions_open:
            draw_instructions()
        if stats_open:
            draw_statistics()
        if game.victory_played:
            win_new_game_btn, win_quit_btn = draw_win_dialog(game)
        else:
            win_new_game_btn = None
            win_quit_btn = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    toggle_fullscreen()
                elif event.key == pygame.K_d:
                    game.draw_stock()
                    selected_source = None
                    dragging_cards = None
                    move_animation = None
                elif event.key == pygame.K_ESCAPE:
                    if fullscreen:
                        toggle_fullscreen()
                    else:
                        instructions_open = False
                        stats_open = False
                        selected_source = None
                        dragging_cards = None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game.victory_played:
                    if win_new_game_btn and win_new_game_btn.collidepoint(mouse_pos):
                        play_sound(button_click_sound)
                        game.reset()
                        selected_source = None
                        dragging_cards = None
                        move_animation = None
                    elif win_quit_btn and win_quit_btn.collidepoint(mouse_pos):
                        play_sound(button_click_sound)
                        running = False
                    continue

                menu_related_click = (
                    menu_btn.collidepoint(mouse_pos)
                    or (menu_open and stats_btn and stats_btn.collidepoint(mouse_pos))
                    or (menu_open and difficulty_btn and difficulty_btn.collidepoint(mouse_pos))
                    or (menu_open and easy_btn and easy_btn.collidepoint(mouse_pos))
                    or (menu_open and hard_btn and hard_btn.collidepoint(mouse_pos))
                    or (menu_open and fullscreen_btn and fullscreen_btn.collidepoint(mouse_pos))
                    or mute_btn.collidepoint(mouse_pos)
                )
                options_related_click = (
                    options_btn.collidepoint(mouse_pos)
                    or (options_open and continue_btn and continue_btn.collidepoint(mouse_pos))
                    or (options_open and restart_btn and restart_btn.collidepoint(mouse_pos))
                    or (options_open and instructions_btn and instructions_btn.collidepoint(mouse_pos))
                    or (options_open and quit_btn and quit_btn.collidepoint(mouse_pos))
                )

                if mute_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    toggle_music_mute()
                elif menu_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    menu_open = not menu_open
                    if not menu_open:
                        difficulty_menu_open = False
                elif menu_open and stats_btn and stats_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    stats_open = not stats_open
                    instructions_open = False
                    menu_open = False
                    difficulty_menu_open = False
                    selected_source = None
                elif menu_open and difficulty_btn and difficulty_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    difficulty_menu_open = not difficulty_menu_open
                elif menu_open and easy_btn and easy_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    game.set_difficulty("easy")
                    stats_open = False
                    instructions_open = False
                    menu_open = False
                    difficulty_menu_open = False
                    selected_source = None
                elif menu_open and hard_btn and hard_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    game.set_difficulty("hard")
                    stats_open = False
                    instructions_open = False
                    menu_open = False
                    difficulty_menu_open = False
                    selected_source = None
                elif menu_open and fullscreen_btn and fullscreen_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    toggle_fullscreen()
                elif shuffle_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    game.shuffle_stock()
                    selected_source = None
                    dragging_cards = None
                    move_animation = None
                elif new_game_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    game.reset()
                    instructions_open = False
                    stats_open = False
                    selected_source = None
                    dragging_cards = None
                    move_animation = None
                elif options_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    options_open = not options_open
                elif options_open and continue_btn and continue_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    options_open = False
                    instructions_open = False
                    stats_open = False
                elif options_open and restart_btn and restart_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    game.reset()
                    instructions_open = False
                    stats_open = False
                    selected_source = None
                    dragging_cards = None
                    move_animation = None
                elif options_open and instructions_btn and instructions_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    instructions_open = not instructions_open
                    stats_open = False
                elif options_open and quit_btn and quit_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    running = False
                elif hint_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    hint = game.find_hint()
                    game.show_message(hint)
                    if hint == "No obvious moves":
                        shake_cards, shake_rects = get_no_move_shake_cards(game, rects)
                        start_shake_animation(game, shake_cards, shake_rects)
                elif undo_btn.collidepoint(mouse_pos):
                    play_sound(button_click_sound)
                    if game.undo():
                        selected_source = None
                        dragging_cards = None
                        move_animation = None
                elif instructions_open:
                    instructions_open = False
                elif stats_open:
                    stats_open = False
                else:
                    if not move_animation:
                        if rects["stock"].collidepoint(mouse_pos):
                            game.draw_stock()
                            selected_source = None
                            dragging_cards = None
                        else:
                            clicked_source = source_from_click(game, rects, mouse_pos)
                            if clicked_source and clicked_source[0] != "stock":
                                dragging_cards = start_drag(game, rects, mouse_pos)
                            elif selected_source and destination_from_click(rects, mouse_pos):
                                destination = destination_from_click(rects, mouse_pos)
                                from_rects = get_source_card_rects(game, rects, selected_source)
                                move_animation = build_move_animation(game, rects, selected_source, destination, from_rects)
                                selected_source = None
                            else:
                                previous_source = selected_source
                                selected_source = handle_card_click(game, rects, selected_source, mouse_pos)
                                if selected_source == previous_source and not clicked_source:
                                    shake_cards, shake_rects = get_blocked_card_shake(game, rects, mouse_pos)
                                    start_shake_animation(game, shake_cards, shake_rects)

                if not menu_related_click:
                    menu_open = False
                    difficulty_menu_open = False
                if not options_related_click:
                    options_open = False
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if dragging_cards:
                    if dragging_cards["moved"]:
                        move_animation = drop_drag(game, rects, dragging_cards, mouse_pos)
                        selected_source = None
                    else:
                        click_pos = dragging_cards["start_pos"]
                        click_destination = destination_from_click(rects, click_pos)
                        if selected_source and click_destination:
                            from_rects = get_source_card_rects(game, rects, selected_source)
                            move_animation = build_move_animation(game, rects, selected_source, click_destination, from_rects)
                            selected_source = None
                        else:
                            selected_source = handle_card_click(game, rects, selected_source, click_pos)
                    dragging_cards = None

        show_canvas()

    pygame.quit()


if __name__ == "__main__":
    main()
