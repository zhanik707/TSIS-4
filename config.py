# config.py
# Константы для сетки и экрана
CELL_SIZE = 20
GRID_WIDTH = 40
GRID_HEIGHT = 30
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT
FPS = 10  # Базовая скорость игры

# Цвета (RGB)
COLORS = {
    "bg": (30, 30, 30),
    "grid": (50, 50, 50),
    "text": (255, 255, 255),
    "button": (70, 130, 180),
    "button_hover": (100, 150, 200),
    "food_normal": (0, 255, 0),
    "food_poison": (139, 0, 0),    # Темно-красный
    "powerup_speed": (0, 255, 255),  # Голубой
    "powerup_slow": (255, 165, 0),   # Оранжевый
    "powerup_shield": (255, 215, 0), # Золотой
    "obstacle": (105, 105, 105)
}

# Настройки подключения к PostgreSQL (замени на свои)
DB_CONFIG = {
    "dbname": "snake_game",
    "user": "postgres",
    "password": "123", # Твой пароль
    "host": "localhost",
    "port": "5432"
}