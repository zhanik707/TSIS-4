# game.py
import pygame
import random
from config import *

class GameLogic:
    def __init__(self, username, settings):
        self.username = username
        self.settings = settings
        self.reset_game()
        
    def reset_game(self):
        self.snake = [(GRID_WIDTH//2, GRID_HEIGHT//2)]
        self.dx, self.dy = 1, 0
        self.score = 0
        self.level = 1
        self.food_eaten = 0
        self.state = "PLAYING" # PLAYING или GAME_OVER
        
        # Элементы на карте
        self.foods = {} # {(x, y): "type"} (normal, poison)
        self.powerup = None # {"pos": (x,y), "type": "speed/slow/shield", "spawn_time": ms}
        self.obstacles = set() # Множество координат (x, y)
        
        # Активные эффекты
        self.current_speed = FPS
        self.effect_end_time = 0
        self.shield_active = False
        
        self.spawn_food("normal")
        
    def spawn_food(self, f_type):
        while True:
            pos = (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
            if pos not in self.snake and pos not in self.obstacles and pos not in self.foods:
                self.foods[pos] = f_type
                break

    def spawn_powerup(self):
        if self.powerup is not None:
            return
        types = ["speed", "slow", "shield"]
        while True:
            pos = (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
            # Не спавним на змейке, препятствиях или еде
            if pos not in self.snake and pos not in self.obstacles and pos not in self.foods:
                self.powerup = {"pos": pos, "type": random.choice(types), "spawn_time": pygame.time.get_ticks()}
                break

    def generate_obstacles(self):
        self.obstacles.clear()
        if self.level >= 3:
            num_blocks = self.level * 2 # Чем выше уровень, тем больше препятствий
            head_x, head_y = self.snake[0]
            
            for _ in range(num_blocks):
                while True:
                    pos = (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
                    # Защита от спавна в радиусе 3 клеток от головы змеи (чтобы не запереть)
                    dist = abs(pos[0] - head_x) + abs(pos[1] - head_y)
                    if pos not in self.snake and pos not in self.foods and dist > 3:
                        self.obstacles.add(pos)
                        break

    def change_direction(self, dx, dy):
        # Запрет на движение в противоположную сторону
        if (dx, dy) != (-self.dx, -self.dy):
            self.dx, self.dy = dx, dy

    def update(self):
        if self.state == "GAME_OVER":
            return

        current_time = pygame.time.get_ticks()

        # Проверка истечения времени эффектов (5 сек = 5000 мс)
        if current_time > self.effect_end_time:
            self.current_speed = FPS + (self.level - 1) * 2 # Возврат к скорости уровня

        # Проверка исчезновения несобранного power-up (8 сек = 8000 мс)
        if self.powerup and current_time - self.powerup["spawn_time"] > 8000:
            self.powerup = None

        # Движение змеи
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.dx, head_y + self.dy)

        # Проверка коллизий (Стены, Препятствия, Тело)
        collision = False
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or 
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT or
            new_head in self.obstacles or 
            new_head in self.snake):
            collision = True

        if collision:
            if self.shield_active:
                self.shield_active = False # Щит поглощает удар
                # Телепортация на другую сторону, если врезались в стену
                if new_head[0] < 0: new_head = (GRID_WIDTH-1, new_head[1])
                elif new_head[0] >= GRID_WIDTH: new_head = (0, new_head[1])
                elif new_head[1] < 0: new_head = (new_head[0], GRID_HEIGHT-1)
                elif new_head[1] >= GRID_HEIGHT: new_head = (new_head[0], 0)
                else: 
                    # Если врезались в себя или препятствие, просто отменяем шаг
                    return 
            else:
                self.state = "GAME_OVER"
                return

        self.snake.insert(0, new_head)

        # Обработка Power-ups
        if self.powerup and new_head == self.powerup["pos"]:
            p_type = self.powerup["type"]
            if p_type == "speed":
                self.current_speed = self.current_speed + 10
                self.effect_end_time = current_time + 5000
            elif p_type == "slow":
                self.current_speed = max(5, self.current_speed - 10)
                self.effect_end_time = current_time + 5000
            elif p_type == "shield":
                self.shield_active = True
            self.powerup = None

        # Обработка Еды
        if new_head in self.foods:
            f_type = self.foods.pop(new_head)
            if f_type == "normal":
                self.score += 10
                self.food_eaten += 1
                self.spawn_food("normal")
                # Шанс спавна яда (20%) и powerup (10%)
                if random.random() < 0.2: self.spawn_food("poison")
                if random.random() < 0.1: self.spawn_powerup()
                
                # Повышение уровня
                if self.food_eaten % 5 == 0:
                    self.level += 1
                    self.current_speed += 2
                    self.generate_obstacles()
            elif f_type == "poison":
                self.snake.pop() # Одно удаление здесь (плюс одно внизу)
                if len(self.snake) <= 1:
                    self.state = "GAME_OVER"
        else:
            self.snake.pop() # Обычное движение
            
    def draw(self, surface):
        # Отрисовка еды
        for pos, f_type in self.foods.items():
            color = COLORS["food_normal"] if f_type == "normal" else COLORS["food_poison"]
            pygame.draw.rect(surface, color, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE, CELL_SIZE, CELL_SIZE))
            
        # Отрисовка препятствий
        for obs in self.obstacles:
            pygame.draw.rect(surface, COLORS["obstacle"], (obs[0]*CELL_SIZE, obs[1]*CELL_SIZE, CELL_SIZE, CELL_SIZE))

        # Отрисовка Power-ups
        if self.powerup:
            p_color = COLORS["powerup_" + self.powerup["type"]]
            pygame.draw.circle(surface, p_color, 
                               (self.powerup["pos"][0]*CELL_SIZE + CELL_SIZE//2, 
                                self.powerup["pos"][1]*CELL_SIZE + CELL_SIZE//2), CELL_SIZE//2)

        # Отрисовка Змеи
        for i, pos in enumerate(self.snake):
            color = tuple(self.settings["snake_color"])
            if i == 0 and self.shield_active:
                color = COLORS["powerup_shield"] # Голова светится, если есть щит
            pygame.draw.rect(surface, color, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE, CELL_SIZE, CELL_SIZE))