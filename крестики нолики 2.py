import pygame
import random
import sys
pygame.init()

# Размеры окна
WIDTH = 700
HEIGHT = 750
CELL = 200

# Цвета
DARK_BLUE = (25, 55, 95)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
LIGHT_BLUE = (70, 130, 200)
GRAY = (100, 110, 120)
GOLD = (255, 215, 0)

# Создаём окно
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Крестики-Нолики")
clock = pygame.time.Clock()

# Шрифты
font_title_big = pygame.font.SysFont("Segoe UI", 52, bold=True)    # Большой для TRIPLE THREAT
font_title_small = pygame.font.SysFont("Segoe UI", 24, bold=True)  # Маленький для "Крестики-Нолики"
font_status = pygame.font.SysFont("Segoe UI", 16, bold=True)
font_button = pygame.font.SysFont("Segoe UI", 18, bold=True)

# Состояния игры
MENU = 0
GAME = 1
SETTINGS = 2
GAME_OVER = 3

EASY = 0
NORMAL = 1
HARD = 2

class Game:
    def __init__(self):
        self.board = [[0, 0, 0] for _ in range(3)]
        self.current_player = 1
        self.game_over = False
        self.winner = 0
        self.win_combo = None
        self.score_x = 0
        self.score_o = 0
        self.difficulty = NORMAL
        self.state = MENU
        self.start_time = 0
        self.show_winner_time = 0
    
    def start_new_game(self):
        # Начинает новую игру
        self.board = [[0, 0, 0] for _ in range(3)]
        self.current_player = 1
        self.game_over = False
        self.winner = 0
        self.win_combo = None
        self.start_time = pygame.time.get_ticks()
        self.show_winner_time = 0
    
    def make_move(self, row, col):
          # Игрок делает ход
        if self.board[row][col] == 0 and not self.game_over and self.current_player == 1:
            self.board[row][col] = 1
            self.check_winner()
            if not self.game_over:
                self.current_player = 2
                self.computer_move()
            return True
        return False
    
    def computer_move(self):
        # Компьютер делает ход
        if self.game_over or self.current_player != 2:
            return
        
        empty = [(r, c) for r in range(3) for c in range(3) if self.board[r][c] == 0]
        if not empty:
            return
        
        if self.difficulty == EASY:
            # Легко: случайный ход
            row, col = random.choice(empty) # значение по умолчанию
        
        elif self.difficulty == NORMAL:
            # Нормально: блокирует победу игрока
            blocked = False
            for r, c in empty:
                self.board[r][c] = 1
                if self.check_winner_fast(1):
                    self.board[r][c] = 0
                    row, col = r, c
                    blocked = True
                    break
                self.board[r][c] = 0
            if not blocked:
                row, col = random.choice(empty)
        else:
            # Сложно: сам пытается победить
            made_win = False
            for r, c in empty:
                self.board[r][c] = 2
                if self.check_winner_fast(2):
                    self.board[r][c] = 0
                    row, col = r, c
                    made_win = True
                    break
                self.board[r][c] = 0
            
            if not made_win:
                # Если не может победить, блокирует игрока
                blocked = False
                for r, c in empty:
                    self.board[r][c] = 1
                    if self.check_winner_fast(1):
                        self.board[r][c] = 0
                        row, col = r, c
                        blocked = True
                        break
                    self.board[r][c] = 0
                if not blocked:
                    row, col = random.choice(empty)
        
        self.board[row][col] = 2
        self.check_winner()
        if not self.game_over:
            self.current_player = 1
    
    def check_winner_fast(self, player):
         # Быстрая проверка победы
        combos = [
            [(0,0),(0,1),(0,2)], [(1,0),(1,1),(1,2)], [(2,0),(2,1),(2,2)],
            [(0,0),(1,0),(2,0)], [(0,1),(1,1),(2,1)], [(0,2),(1,2),(2,2)],
            [(0,0),(1,1),(2,2)], [(0,2),(1,1),(2,0)]
        ]
        for combo in combos:
            if all(self.board[r][c] == player for r, c in combo):
                return True
        return False
    
    def check_winner(self):
        #Проверка победителя
        combos = [
            [(0,0),(0,1),(0,2)], [(1,0),(1,1),(1,2)], [(2,0),(2,1),(2,2)],
            [(0,0),(1,0),(2,0)], [(0,1),(1,1),(2,1)], [(0,2),(1,2),(2,2)],
            [(0,0),(1,1),(2,2)], [(0,2),(1,1),(2,0)]
        ]
        
        for combo in combos:
            vals = [self.board[r][c] for r, c in combo]
            if vals[0] == vals[1] == vals[2] and vals[0] != 0:
                self.game_over = True
                self.winner = vals[0]
                self.win_combo = combo
                self.show_winner_time = pygame.time.get_ticks()
                if self.winner == 1:
                    self.score_x += 1
                else:
                    self.score_o += 1
                return
        
        if all(self.board[r][c] != 0 for r in range(3) for c in range(3)):
            self.game_over = True
            self.winner = -1
            self.win_combo = None
            self.show_winner_time = pygame.time.get_ticks()
    
    def get_time(self):
         # Время в формате ММ:СС
        if self.start_time == 0:
            return "0:00"
        sec = (pygame.time.get_ticks() - self.start_time) // 1000
        return f"{sec // 60}:{sec % 60:02d}"
    
    def get_status(self):
        if self.game_over:
            if self.winner == 1:
                return "Победа крестиков!"
            elif self.winner == 2:
                return "Победа ноликов!"
            return "Ничья!"
        return "Ход крестиков" if self.current_player == 1 else "Ход ноликов"

def draw_button(text, x, y, w, h, color, hover_color, tip=""):
    mx, my = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()[0]
    rect = pygame.Rect(x, y, w, h)
    
    if rect.collidepoint(mx, my):
        pygame.draw.rect(screen, hover_color, rect, border_radius=10)
        if tip:
            tip_surf = font_button.render(tip, True, BLACK)
            tip_rect = tip_surf.get_rect(center=(x + w // 2, y - 20))
            pygame.draw.rect(screen, (200,200,200), tip_rect.inflate(10,5), border_radius=5)
            screen.blit(tip_surf, tip_rect)
        if click:
            pygame.time.wait(150)
            return True
    else:
        pygame.draw.rect(screen, color, rect, border_radius=10)
    
    pygame.draw.rect(screen, BLACK, rect, 2, border_radius=10)
    text_surf = font_button.render(text, True, BLACK)
    text_rect = text_surf.get_rect(center=(x + w // 2, y + h // 2))
    screen.blit(text_surf, text_rect)
    return False

def draw_menu():
    # Главное меню
    screen.fill(DARK_BLUE)
    title_big = font_title_big.render("TRIPLE THREAT", True, GOLD)
    screen.blit(title_big, (WIDTH//2 - title_big.get_width()//2, 100))
    title_small = font_title_small.render("Крестики-Нолики", True, WHITE)
    screen.blit(title_small, (WIDTH//2 - title_small.get_width()//2, 165))
    
    if draw_button("Новая игра", 200, 300, 300, 60, LIGHT_BLUE, (130,140,150), "Начать игру"):
        game.start_new_game()
        game.state = GAME
    if draw_button("Настройки", 200, 390, 300, 60, LIGHT_BLUE, (130,140,150), "Выбрать сложность"):
        game.state = SETTINGS
    if draw_button("Выход из игры", 200, 480, 300, 60, RED, (255, 100, 100), "Закрыть приложение"):
        pygame.quit()
        sys.exit()

def draw_settings():
     # Экран настроек
    screen.fill(DARK_BLUE)
    title = font_title_big.render("НАСТРОЙКИ", True, GOLD)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
    
    status = font_status.render("Сложность:", True, WHITE)
    screen.blit(status, (WIDTH//2 - status.get_width()//2, 200))
    
    # Кнопки сложности
    if draw_button("Легко", 200, 280, 300, 55, LIGHT_BLUE, (130,140,150), "Случайные ходы"):
        game.difficulty = EASY
    if draw_button("Нормально", 200, 355, 300, 55, LIGHT_BLUE, (130,140,150), "Блокировка игрока"):
        game.difficulty = NORMAL
    if draw_button("Сложно", 200, 430, 300, 55, LIGHT_BLUE, (130,140,150), "Алгоритм минимакс"):
        game.difficulty = HARD
    
    # Подсветка выбранной сложности
    y_pos = [280, 355, 430]
    pygame.draw.rect(screen, GREEN, (200, y_pos[game.difficulty], 300, 55), 3, border_radius=10)
    
    if draw_button("Назад", 250, 520, 200, 50, GRAY, (150,160,170), "Вернуться в меню"):
        game.state = MENU

def draw_game():
     # Игровой экран
    screen.fill(DARK_BLUE)
    
    # Верхняя панель
    pygame.draw.rect(screen, GRAY, (0, 0, WIDTH, 100))
    
     # Таймер
    time_surf = font_status.render(game.get_time(), True, BLACK)
    screen.blit(time_surf, (20, 40))
    
    status_surf = font_status.render(game.get_status(), True, BLACK)
    screen.blit(status_surf, (WIDTH//2 - status_surf.get_width()//2, 40))
    
     # Счёт
    score_surf = font_status.render(f"X:{game.score_x}  O:{game.score_o}", True, BLACK)
    screen.blit(score_surf, (WIDTH - 120, 40))
    
    if draw_button("ВЫЙТИ", WIDTH - 90, 10, 80, 35, RED, (255, 100, 100), "Выйти в меню"):
        game.state = MENU
        
     # Игровое поле
    for row in range(3):
        for col in range(3):
            x = col * CELL
            y = row * CELL + 100
            pygame.draw.rect(screen, DARK_BLUE, (x, y, CELL, CELL))
            pygame.draw.rect(screen, WHITE, (x, y, CELL, CELL), 2)
            
            if game.board[row][col] == 1: # X
                m = 30
                pygame.draw.line(screen, WHITE, (x+m, y+m), (x+CELL-m, y+CELL-m), 8)
                pygame.draw.line(screen, WHITE, (x+CELL-m, y+m), (x+m, y+CELL-m), 8)
            elif game.board[row][col] == 2:  # O
                pygame.draw.circle(screen, WHITE, (x+CELL//2, y+CELL//2), CELL//2 - 30, 8)

    # Линия победителя
    if game.win_combo:
        (r1,c1), _, (r2,c2) = game.win_combo
        x1 = c1 * CELL + CELL//2
        y1 = r1 * CELL + CELL//2 + 100
        x2 = c2 * CELL + CELL//2
        y2 = r2 * CELL + CELL//2 + 100
        pygame.draw.line(screen, RED, (x1, y1), (x2, y2), 12)
        
    # Переход на экран Game Over через 2 секунды
    if game.game_over and pygame.time.get_ticks() - game.show_winner_time > 2000:
        game.state = GAME_OVER

def draw_game_over():
     # Экран окончания игры
    screen.fill(DARK_BLUE)
    
    if game.winner == 1:
        msg = "Победа крестиков!"
    elif game.winner == 2:
        msg = "Победа ноликов!"
    else:
        msg = "Ничья!"
    
    msg_surf = font_title_big.render(msg, True, GOLD)
    screen.blit(msg_surf, (WIDTH//2 - msg_surf.get_width()//2, 200))
    
    if draw_button("Сыграть ещё раз", 200, 350, 300, 55, LIGHT_BLUE, (130,140,150), "Новая игра"):
        game.start_new_game()
        game.state = GAME
    if draw_button("Выйти в меню", 200, 430, 300, 55, LIGHT_BLUE, (130,140,150), "В главное меню"):
        game.state = MENU

game = Game()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and game.state == GAME and not game.game_over:
            x, y = event.pos
            if y > 100:
                row = (y - 100) // CELL
                col = x // CELL
                if 0 <= row < 3 and 0 <= col < 3:
                    game.make_move(row, col)
                    
    # Отрисовка в зависимости от состояния
    if game.state == MENU:
        draw_menu()
    elif game.state == SETTINGS:
        draw_settings()
    elif game.state == GAME:
        draw_game()
    elif game.state == GAME_OVER:
        draw_game_over()
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()

if __name__ == "__main__":
    main()
