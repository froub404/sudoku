"""
sudoku
fran
v: april 21 2026
"""
# Imports
import pygame, math, random
from sudoku_functions import *

# Initialize Pygame
pygame.init()

# Set up display
SCREEN_WIDTH = 720
SCREEN_HEIGHT = 720
CAPTION = "sudoku"
FPS = 60

screen = pygame.display.set_mode([SCREEN_WIDTH, SCREEN_HEIGHT])
pygame.display.set_caption(CAPTION)

# Colors
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (128, 128, 128)
PURPLE = (150, 0, 150)
ORANGE = (255, 125, 0)

# Fonts
FONT_XS = pygame.font.Font(None, 24)
FONT_RS = pygame.font.Font(None, 36)
FONT_SM = pygame.font.Font(None, 48)
FONT_MD = pygame.font.Font(None, 64)
FONT_LG = pygame.font.Font(None, 96)

# Globals
running = True
START = 0
MENU = 1
PLAYING = 2
WIN = 3
STAGE = START
DIFFICULTY = 'easy'
MOUSE = pygame.mouse

# Images
pen_cursor = pygame.image.load('cursors/pen.png').convert_alpha()
pen_cursor = pygame.transform.smoothscale(pen_cursor, (32, 32))
pencil_cursor = pygame.image.load('cursors/pencil.png').convert_alpha()
pencil_cursor = pygame.transform.smoothscale(pencil_cursor, (32, 32))

# Game Vars
mistakes = 0
wins = 0
timer = 0
buttons = {}
drawings = {}
answer_board, shown_board, guess_board = [], [], []
selected_cell = ''
pen = True
show_mistakes = True

# Game functions
def process_input():
    """user input"""
    global running, STAGE, pen, selected_cell, DIFFICULTY, show_mistakes
    pos = MOUSE.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if STAGE == START or STAGE == WIN:
                STAGE = MENU
            elif STAGE == PLAYING:
                if event.key == pygame.K_m:
                    show_mistakes = not show_mistakes
                if selected_cell != '':
                    row = int(selected_cell.split("_")[1])
                    col = int(selected_cell.split("_")[2])
                    order = len(shown_board[0])
                    if event.unicode.isdigit() and shown_board[row][col] == 0:
                        pressed_number = int(event.unicode)
                        input_guesses(row, col, pressed_number, pen)
                    elif event.key == pygame.K_BACKSPACE:
                        guess_board[row][col] = 0
                        drawings[selected_cell] = []
                    elif event.key == pygame.K_LEFT:
                        new_col = (int(selected_cell.split("_")[2]) - 1) % order
                        selected_cell = f'cell_{row}_{new_col}'
                    elif event.key == pygame.K_RIGHT:
                        new_col = (int(selected_cell.split("_")[2]) + 1) % order
                        selected_cell = f'cell_{row}_{new_col}'
                    elif event.key == pygame.K_UP:
                        new_row = (int(selected_cell.split("_")[1]) - 1) % order
                        selected_cell = f'cell_{new_row}_{col}'
                    elif event.key == pygame.K_DOWN:
                        new_row = (int(selected_cell.split("_")[1]) + 1) % order
                        selected_cell = f'cell_{new_row}_{col}'

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if STAGE == PLAYING:
                if event.button == 3:
                    pen = not pen
                if any('cell' in key and val.collidepoint(pos) for key, val in buttons.items()):
                    row = int([key.split('_')[1] for key, val in buttons.items() if val.collidepoint(pos) and 'cell' in key][0])
                    col = int([key.split('_')[2] for key, val in buttons.items() if val.collidepoint(pos) and 'cell' in key][0])
                    selected_cell = f'cell_{row}_{col}'
                elif buttons['new_game'].collidepoint(pos) and event.button == 1:
                    STAGE = MENU
            elif STAGE == MENU:
                try:
                    DIFFICULTY = \
                    [key.split("_")[0] for key, val in buttons.items() if val.collidepoint(pos) and 'diff' in key][0]
                    new_game()
                    STAGE = PLAYING
                except IndexError:
                    pass

def set_cursor():
    try:
        mx, my = MOUSE.get_pos()
        board_size = SCREEN_WIDTH * 0.9
        padding = (SCREEN_WIDTH - board_size) // 2
        if (padding < mx < SCREEN_WIDTH - padding) and (padding < my < SCREEN_HEIGHT - padding) and STAGE == PLAYING:
            img = pen_cursor if pen else pencil_cursor
            cursor = pygame.cursors.Cursor((0, 0), img)
            pygame.mouse.set_cursor(cursor)
        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    except pygame.error:
        pass

def update():
    """:/"""
    global timer, STAGE, wins, mistakes
    set_cursor()
    if STAGE == PLAYING:
        timer += 1 / FPS
        mistakes = check_mistakes(guess_board, answer_board)
        if check_win(guess_board, shown_board, answer_board):
            STAGE = WIN
            wins += 1

def show_start_button():
    start_txt = FONT_MD.render("sudoku :P", True, BLACK)
    screen.blit(start_txt, start_txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2)))

def show_win_screen():
    formatted_time = f"{int(timer // 60):02d}:{int(timer % 60):02d}"
    win_text = f"CONGRATULATIONS!\nYou finished on {DIFFICULTY.upper()} in {formatted_time}!\nPress anything to play again :^)"
    win_text = win_text.split("\n")

    y = SCREEN_WIDTH // 2 - 100
    for i, line in enumerate(win_text, start=1):
        txt = FONT_SM.render(line, True, BLACK)
        txt_rect = txt.get_rect(center=(SCREEN_WIDTH//2, y + 48*i))
        screen.blit(txt, txt_rect)

def display_stats():
    """displays timer, wins, & mistakes. and new game"""
    cy = (SCREEN_HEIGHT - (SCREEN_HEIGHT * 0.9)) // 4
    padding = 10
    x = 10

    win_txt = FONT_RS.render(f"Wins: {wins}", True, BLACK)
    screen.blit(win_txt, win_txt.get_rect(midleft=(x, cy)))
    x += win_txt.get_rect().width + padding

    if show_mistakes:
        mistakes_txt = FONT_RS.render(f"Mistakes: {mistakes}", True, BLACK)
        screen.blit(mistakes_txt, mistakes_txt.get_rect(midleft=(x, cy)))
        x += mistakes_txt.get_rect().width + padding

    formatted_time = f"{int(timer // 60):02d}:{int(timer % 60):02d}"
    timer_txt = FONT_RS.render(f"Time: {formatted_time}", True, BLACK)
    screen.blit(timer_txt, timer_txt.get_rect(center=(SCREEN_WIDTH // 2, cy)))
    x = SCREEN_WIDTH - padding

    new_game_txt = FONT_RS.render("New Game", True, WHITE, GREY)
    screen.blit(new_game_txt, new_game_txt.get_rect(midright=(x, cy)))
    if not 'new_game' in buttons.keys(): buttons['new_game'] = new_game_txt.get_rect(midright=(x, cy))

def input_guesses(row, col, guess, pen=True):
    if pen:
        guess_board[row][col] = guess
    else:
        cell = drawings[f'cell_{row}_{col}']
        if guess in cell:
            cell.remove(guess)
        else:
            cell.append(guess)

def draw_grid(board):
    board_size = SCREEN_WIDTH * 0.9
    box_size = board_size // len(board[0])
    padding = (SCREEN_WIDTH - board_size) // 2
    board_edge = padding + board_size

    for c in range(len(board[0]) + 1):
        thickness = 4 if c % 3 == 0 else 1
        x = padding + c * box_size
        pygame.draw.line(screen, BLACK, (x, padding), (x, board_edge), thickness)

    for r in range(len(board) + 1):
        thickness = 4 if r % 3 == 0 else 1
        y = padding + r * box_size
        pygame.draw.line(screen, BLACK, (padding, y), (board_edge, y), thickness)

def display_guesses(board):
    # draw confirmed guesses
    display_board(guess_board, color=RED)

    board_size = SCREEN_WIDTH * 0.9
    box_size = board_size // len(board[0])
    padding = (SCREEN_WIDTH - board_size) // 2

    # pencil marks
    for r, row in enumerate(board):
        for c, val in enumerate(row):
            x = padding + c * box_size
            y = padding + r * box_size
            cell = drawings.get(f'cell_{r}_{c}', [])

            if guess_board[r][c] == 0 and cell:
                mini_size = box_size // 3
                for guess in cell:
                    if guess != 0:
                        gr = (guess - 1) // 3
                        gc = (guess - 1) % 3
                        gx = x + gc * mini_size
                        gy = y + gr * mini_size
                        text = FONT_XS.render(str(guess), True, GREY)
                        screen.blit(text, text.get_rect(center=(gx + mini_size // 2, gy + mini_size // 2)))


def display_board(board, start_pos=(0, 0), dimensions=SCREEN_WIDTH * 0.9, color=BLACK):
    board_size = dimensions
    box_size = board_size // len(board[0])
    padding = (SCREEN_WIDTH - board_size) // 2

    for r, row in enumerate(board):
        for c, value in enumerate(row):

            x = start_pos[0] + c * box_size + padding
            y = start_pos[1] + r * box_size + padding

            if value:
                value_text = FONT_MD.render(str(value), True, color)
                centerx = x + box_size // 2
                centery = y + box_size // 2
                screen.blit(value_text, value_text.get_rect(center=(centerx, centery)))
                
            if f'cell_{r}_{c}' not in buttons.keys():
                buttons[f'cell_{r}_{c}'] = pygame.Rect(x, y, box_size, box_size)

            if selected_cell == f'cell_{r}_{c}':
                highlight_row = pygame.Surface((board_size, box_size), pygame.SRCALPHA)
                highlight_col = pygame.Surface((box_size, board_size), pygame.SRCALPHA)
                highlight_row.fill((128, 128, 128, 40)), highlight_col.fill((128, 128, 128, 40))

                screen.blit(highlight_row, (padding, y))
                screen.blit(highlight_col, (x, padding))

def draw_difficulty_screen():
    y = SCREEN_HEIGHT // 3

    title = FONT_MD.render("Choose Difficulty", True, BLACK)
    title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, y))
    screen.blit(title, title_rect)
    y += title_rect.height + 10

    easy_txt = FONT_MD.render("Easy", True, WHITE, GREEN)
    easy_rect = easy_txt.get_rect(center=(SCREEN_WIDTH // 2, y))
    screen.blit(easy_txt, easy_rect)
    if 'easy_diff' not in buttons: buttons['easy_diff'] = easy_rect
    y += easy_rect.height + 10

    medium_txt = FONT_MD.render("Medium", True, WHITE, ORANGE)
    medium_rect = medium_txt.get_rect(center=(SCREEN_WIDTH // 2, y))
    screen.blit(medium_txt, medium_rect)
    if 'medium_diff' not in buttons: buttons['medium_diff'] = medium_rect
    y += medium_rect.height + 10

    hard_txt = FONT_MD.render("Hard", True, WHITE, RED)
    hard_rect = hard_txt.get_rect(center=(SCREEN_WIDTH // 2, y))
    screen.blit(hard_txt, hard_rect)
    if 'hard_diff' not in buttons: buttons['hard_diff'] = hard_rect
    y += hard_rect.height + 10

    expert_txt = FONT_MD.render("Expert", True, WHITE, GREY)
    expert_rect = expert_txt.get_rect(center=(SCREEN_WIDTH // 2, y))
    screen.blit(expert_txt, expert_rect)
    if 'expert_diff' not in buttons: buttons['expert_diff'] = expert_rect

def choose_difficulty():
    return DIFFICULTY

def new_game():
    global answer_board, shown_board, guess_board, mistakes, timer, drawings, selected_cell, buttons

    order = 9
    answer_board = generate_valid_board(order)
    shown_board = randomize_reveals(answer_board, choose_difficulty())
    guess_board = [[0] * order for _ in range(order)]
    drawings = {f"cell_{i}_{col}": [] for i, row in enumerate(guess_board) for col, _ in enumerate(row)}
    selected_cell = ''
    buttons = {}
    mistakes = 0
    timer = 0

def render():
    """think this one is quite obvious"""
    screen.fill(WHITE)

    if STAGE == START:
        show_start_button()
    elif STAGE == MENU:
        draw_difficulty_screen()
    elif STAGE == PLAYING:
        display_stats()
        if shown_board:
            display_board(shown_board)
            draw_grid(shown_board)
        if guess_board: display_guesses(guess_board)
    elif STAGE == WIN:
        show_win_screen()

def main():
    """main loop"""
    clock = pygame.time.Clock()

    while running:
        process_input()
        update()
        render()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
