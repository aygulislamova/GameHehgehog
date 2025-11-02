import pygame
import random
import sys
import math
import os

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ДИКИЙ ЕЖИК!")

WHITE = (255, 255, 255)

def scale_image_to_fit(image, max_width, max_height):
    width, height = image.get_size()
    scale = min(max_width / width, max_height / height)
    new_size = (max(1, int(width * scale)), max(1, int(height * scale)))
    return pygame.transform.smoothscale(image, new_size)

def load_and_scale_bg(filename, dest_size):
    bg_orig = pygame.image.load(filename).convert()
    bg_scaled = pygame.transform.smoothscale(bg_orig, dest_size)
    return bg_scaled

# Загрузка разных фонов для меню и итогового окна
background_game = load_and_scale_bg("лес.png", (WIDTH, HEIGHT))
background_start_menu = load_and_scale_bg("меню.png", (WIDTH, HEIGHT))
background_end_menu = load_and_scale_bg("меню.png", (WIDTH, HEIGHT))

player_img = scale_image_to_fit(pygame.image.load("еж.png").convert_alpha(), 100, 100)
target_img = scale_image_to_fit(pygame.image.load("яблоко.png").convert_alpha(), 100, 100)

player_width, player_height = player_img.get_size()
target_width, target_height = target_img.get_size()

player_x = WIDTH // 2
player_y = HEIGHT // 2
player_speed = 5

target_x = random.randint(0, WIDTH - target_width)
target_y = random.randint(0, HEIGHT - target_height)
target_speed = 3
target_direction = random.uniform(0, 2 * math.pi)

direction_change_timer = 0
direction_change_interval = 60

score = 0
font = pygame.font.Font(None, 36)
clock = pygame.time.Clock()

GAME_DURATIONS = [30, 45, 60]
RECORDS_FILE = "records.txt"

def load_records():
    if not os.path.exists(RECORDS_FILE):
        return {30:0,45:0,60:0}
    with open(RECORDS_FILE, "r") as f:
        lines = f.readlines()
        records = {}
        for line in lines:
            parts = line.strip().split(":")
            if len(parts) == 2:
                key, value = parts
                records[int(key)] = int(value)
        for dur in GAME_DURATIONS:
            if dur not in records:
                records[dur] = 0
        return records

def save_records(records):
    with open(RECORDS_FILE, "w") as f:
        for dur in GAME_DURATIONS:
            f.write(f"{dur}:{records[dur]}\n")

records = load_records()

def draw_objects():
    screen.blit(background_game, (0, 0))
    screen.blit(player_img, (player_x, player_y))
    screen.blit(target_img, (target_x, target_y))
    score_text = font.render(f"Поймано: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))
    time_left = max(0, game_duration - (pygame.time.get_ticks() - start_time) // 1000)
    time_text = font.render(f"Время: {time_left}s", True, WHITE)
    screen.blit(time_text, (WIDTH - 150, 10))
    controls_text = font.render("Стрелки: движение | ESC: выход", True, WHITE)
    screen.blit(controls_text, (10, HEIGHT - 40))

def move_target_smart():
    global target_x, target_y, target_direction, direction_change_timer
    direction_change_timer += 1
    if direction_change_timer >= 120:
        choice = random.random()
        if choice < 0.6:
            dx = player_x - target_x
            dy = player_y - target_y
            target_direction = math.atan2(-dy, -dx)
        elif choice < 0.8:
            dx = player_x - target_x
            dy = player_y - target_y
            target_direction = math.atan2(dy, dx)
        else:
            target_direction = random.uniform(0, 2 * math.pi)
        direction_change_timer = 0
    target_x += math.cos(target_direction) * target_speed
    target_y += math.sin(target_direction) * target_speed
    if target_x < -target_width:
        target_x = WIDTH
    elif target_x > WIDTH:
        target_x = -target_width
    if target_y < -target_height:
        target_y = HEIGHT
    elif target_y > HEIGHT:
        target_y = -target_height

def check_collision():
    global target_x, target_y, score, target_direction
    player_rect = pygame.Rect(player_x, player_y, player_width, player_height)
    target_rect = pygame.Rect(target_x, target_y, target_width, target_height)
    if player_rect.colliderect(target_rect):
        score += 1
        target_x = random.randint(0, WIDTH - target_width)
        target_y = random.randint(0, HEIGHT - target_height)
        target_direction = random.uniform(0, 2 * math.pi)

MOVE_FUNCTION = move_target_smart

def show_game_over():
    if score > records[game_duration]:
        records[game_duration] = score
        save_records(records)

    showing = True
    while showing:
        screen.blit(background_end_menu, (0, 0))  # Фон для итогового окна!
        game_over_text = font.render("Игра окончена!", True, WHITE)
        screen.blit(game_over_text, (WIDTH//2 - 100, 100))
        score_text = font.render(f"Ваш счет: {score}", True, WHITE)
        screen.blit(score_text, (WIDTH//2 - 100, 150))
        y_offset = 200
        for dur in sorted(records):
            rec = records[dur]
            rec_text = font.render(f"Рекорд {dur} сек: {rec}", True, WHITE)
            screen.blit(rec_text, (WIDTH//2 - 100, y_offset))
            y_offset += 40
        exit_text = font.render("Нажмите ESC, чтобы выйти", True, WHITE)
        screen.blit(exit_text, (WIDTH//2 - 100, y_offset + 20))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                showing = False
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    showing = False

def select_game_duration():
    selecting = True
    selected_duration = None
    while selecting:
        screen.blit(background_start_menu, (0, 0))  # Фон для стартового меню!
        title_text = font.render("Выберите режим игры:", True, WHITE)
        screen.blit(title_text, (WIDTH//2 - 140, 100))
        option_texts = [
            font.render("1 - 30 секунд", True, WHITE),
            font.render("2 - 45 секунд", True, WHITE),
            font.render("3 - 60 секунд", True, WHITE),
            font.render("ESC - выход", True, WHITE),
        ]
        y = 160
        for text in option_texts:
            screen.blit(text, (WIDTH//2 - 100, y))
            y += 40
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                selecting = False
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    selecting = False
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_1:
                    selected_duration = 30
                    selecting = False
                elif event.key == pygame.K_2:
                    selected_duration = 45
                    selecting = False
                elif event.key == pygame.K_3:
                    selected_duration = 60
                    selecting = False
    return selected_duration

running = True
while running:
    game_duration = select_game_duration()
    if game_duration is None:
        break

    player_x, player_y = WIDTH // 2, HEIGHT // 2
    target_x = random.randint(0, WIDTH - target_width)
    target_y = random.randint(0, HEIGHT - target_height)
    target_speed = 3
    player_speed = 5
    score = 0
    direction_change_timer = 0
    target_direction = random.uniform(0, 2 * math.pi)
    start_time = pygame.time.get_ticks()

    in_game = True
    while in_game:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                in_game = False
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    in_game = False
                    running = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < WIDTH - player_width:
            player_x += player_speed
        if keys[pygame.K_UP] and player_y > 0:
            player_y -= player_speed
        if keys[pygame.K_DOWN] and player_y < HEIGHT - player_height:
            player_y += player_speed

        MOVE_FUNCTION()
        check_collision()

        elapsed_seconds = (pygame.time.get_ticks() - start_time) // 1000
        if elapsed_seconds >= game_duration:
            in_game = False

        draw_objects()
        pygame.display.flip()
        clock.tick(60)

    show_game_over()

pygame.quit()
sys.exit()

