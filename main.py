# main.py
import pygame
import sys
import json
from config import *
import db
from game import GameLogic

# Инициализация
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Snake: Database Edition")
font = pygame.font.SysFont("Arial", 24)
title_font = pygame.font.SysFont("Arial", 48, bold=True)
clock = pygame.time.Clock()

# Загрузка настроек
def load_settings():
    try:
        with open("settings.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"snake_color": [0, 255, 100], "grid_overlay": True, "sound": True}

def save_settings(s):
    with open("settings.json", "w") as f:
        json.dump(s, f)

settings = load_settings()

# Инициализация БД
try:
    db.init_db()
    db_connected = True
except Exception as e:
    print("Database error:", e)
    db_connected = False

def draw_text(text, font, color, x, y, center=False):
    surface = font.render(text, True, color)
    rect = surface.get_rect()
    if center: rect.center = (x, y)
    else: rect.topleft = (x, y)
    screen.blit(surface, rect)

def draw_button(text, y, mouse_pos):
    rect = pygame.Rect(SCREEN_WIDTH//2 - 100, y, 200, 50)
    color = COLORS["button_hover"] if rect.collidepoint(mouse_pos) else COLORS["button"]
    pygame.draw.rect(screen, color, rect, border_radius=10)
    draw_text(text, font, COLORS["text"], rect.centerx, rect.centery, center=True)
    return rect

def main():
    state = "MENU"
    username = ""
    game = None
    personal_best = 0
    top_10 = []

    while True:
        mouse_pos = pygame.mouse.get_pos()
        screen.fill(COLORS["bg"])

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            # --- ЭКРАН МЕНЮ ---
            if state == "MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE: username = username[:-1]
                    elif event.unicode.isalnum() and len(username) < 15: username += event.unicode
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_play.collidepoint(mouse_pos) and username:
                        if db_connected: personal_best = db.get_personal_best(username)
                        game = GameLogic(username, settings)
                        state = "GAME"
                    elif btn_lb.collidepoint(mouse_pos) and db_connected:
                        top_10 = db.get_top_10()
                        state = "LEADERBOARD"
                    elif btn_set.collidepoint(mouse_pos):
                        state = "SETTINGS"
                    elif btn_quit.collidepoint(mouse_pos):
                        pygame.quit(); sys.exit()

            # --- УПРАВЛЕНИЕ В ИГРЕ ---
            elif state == "GAME" and event.type == pygame.KEYDOWN:
                # Вверх (W или Стрелка вверх)
                if (event.key == pygame.K_w or event.key == pygame.K_UP) and game.dy == 0:
                    game.dx, game.dy = 0, -1
                # Вниз (S или Стрелка вниз)
                elif (event.key == pygame.K_s or event.key == pygame.K_DOWN) and game.dy == 0:
                    game.dx, game.dy = 0, 1
                # Влево (A или Стрелка влево)
                elif (event.key == pygame.K_a or event.key == pygame.K_LEFT) and game.dx == 0:
                    game.dx, game.dy = -1, 0
                # Вправо (D или Стрелка вправо)
                elif (event.key == pygame.K_d or event.key == pygame.K_RIGHT) and game.dx == 0:
                    game.dx, game.dy = 1, 0
            # --- ЭКРАН GAME OVER ---
            elif state == "GAMEOVER":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_retry.collidepoint(mouse_pos):
                        game.reset_game(); state = "GAME"
                    elif btn_menu.collidepoint(mouse_pos):
                        state = "MENU"
            
            # --- ЛИДЕРБОРД И НАСТРОЙКИ ---
            elif state in ["LEADERBOARD", "SETTINGS"]:
                if event.type == pygame.MOUSEBUTTONDOWN and btn_back.collidepoint(mouse_pos):
                    save_settings(settings)
                    state = "MENU"
                if state == "SETTINGS" and event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_grid.collidepoint(mouse_pos): settings["grid_overlay"] = not settings["grid_overlay"]
                    if btn_sound.collidepoint(mouse_pos): settings["sound"] = not settings["sound"]

        # --- ОТРИСОВКА СОСТОЯНИЙ ---
        if state == "MENU":
            draw_text("SNAKE DATABASE EDITION", title_font, COLORS["powerup_speed"], SCREEN_WIDTH//2, 100, center=True)
            draw_text("Enter Username:", font, COLORS["text"], SCREEN_WIDTH//2, 200, center=True)
            
            # Поле ввода
            input_rect = pygame.Rect(SCREEN_WIDTH//2 - 100, 230, 200, 40)
            pygame.draw.rect(screen, (20,20,20), input_rect)
            pygame.draw.rect(screen, COLORS["food_normal"], input_rect, 2)
            draw_text(username + ("|" if pygame.time.get_ticks() % 1000 < 500 else ""), font, COLORS["text"], input_rect.x + 10, input_rect.y + 5)

            btn_play = draw_button("Play", 300, mouse_pos)
            btn_lb = draw_button("Leaderboard", 370, mouse_pos)
            btn_set = draw_button("Settings", 440, mouse_pos)
            btn_quit = draw_button("Quit", 510, mouse_pos)

        elif state == "GAME":
            game.update()
            if game.state == "GAME_OVER":
                if db_connected: db.save_score(game.username, game.score, game.level)
                state = "GAMEOVER"

            # Отрисовка сетки
            if settings["grid_overlay"]:
                for x in range(0, SCREEN_WIDTH, CELL_SIZE):
                    pygame.draw.line(screen, COLORS["grid"], (x, 0), (x, SCREEN_HEIGHT))
                for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
                    pygame.draw.line(screen, COLORS["grid"], (0, y), (SCREEN_WIDTH, y))
            
            game.draw(screen)
            
            # HUD
            hud_text = f"User: {username} | Score: {game.score} | Level: {game.level} | Best: {max(game.score, personal_best)}"
            draw_text(hud_text, font, COLORS["text"], 10, 10)
            if game.shield_active:
                draw_text("SHIELD ACTIVE!", font, COLORS["powerup_shield"], 10, 40)
                
            pygame.display.update()
            clock.tick(game.current_speed)
            continue # Пропускаем стандартный update/tick внизу

        elif state == "GAMEOVER":
            draw_text("GAME OVER", title_font, COLORS["food_poison"], SCREEN_WIDTH//2, 150, center=True)
            draw_text(f"Final Score: {game.score} | Level: {game.level}", font, COLORS["text"], SCREEN_WIDTH//2, 250, center=True)
            btn_retry = draw_button("Retry", 350, mouse_pos)
            btn_menu = draw_button("Main Menu", 420, mouse_pos)

        elif state == "LEADERBOARD":
            draw_text("TOP 10 PLAYERS", title_font, COLORS["powerup_shield"], SCREEN_WIDTH//2, 50, center=True)
            y_offset = 120
            draw_text("Rank | Username | Score | Level | Date", font, COLORS["powerup_speed"], 50, y_offset)
            for i, row in enumerate(top_10):
                y_offset += 35
                draw_text(f"{i+1}. {row[0]} - Score: {row[1]} - Lvl: {row[2]} - {row[3]}", font, COLORS["text"], 50, y_offset)
            btn_back = draw_button("Back", 520, mouse_pos)

        elif state == "SETTINGS":
            draw_text("SETTINGS", title_font, COLORS["powerup_speed"], SCREEN_WIDTH//2, 100, center=True)
            btn_grid = draw_button(f"Grid: {'ON' if settings['grid_overlay'] else 'OFF'}", 200, mouse_pos)
            btn_sound = draw_button(f"Sound: {'ON' if settings['sound'] else 'OFF'}", 270, mouse_pos)
            btn_back = draw_button("Save & Back", 500, mouse_pos)

        pygame.display.update()
        clock.tick(60)

if __name__ == "__main__":
    main()