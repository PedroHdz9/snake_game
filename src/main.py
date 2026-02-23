# --- Configuración general ---
import pygame
import random

pygame.init()

WIDTH, HEIGHT = 800, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Retro")

# Colores estilo retro
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BROWN = (139, 69, 19)

# Configuración del juego
SNAKE_SIZE = 20
FPS = 10
NUM_FRUITS = 3
NUM_OBSTACLES = 5  # Obstáculos iniciales

# --- Clases ---
class Snake:
    def __init__(self):
        self.body = [(WIDTH//2, HEIGHT//2), (WIDTH//2 - SNAKE_SIZE, HEIGHT//2)]
        self.direction = (SNAKE_SIZE, 0)
        self.grow_pending = 0

    def move(self):
        new_head = (self.body[0][0] + self.direction[0],
                    self.body[0][1] + self.direction[1])
        self.body.insert(0, new_head)
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()

    def grow(self):
        self.grow_pending += 1

    def change_direction(self, new_dir):
        opposite = (-self.direction[0], -self.direction[1])
        if new_dir != opposite:
            self.direction = new_dir

    def check_collision(self):
        head = self.body[0]
        if head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT:
            return True
        if head in self.body[1:]:
            return True
        return False

    def draw(self, surface):
        for segment in self.body:
            pygame.draw.rect(surface, GREEN, (*segment, SNAKE_SIZE, SNAKE_SIZE))


class Food:
    def __init__(self):
        self.position = (0, 0)

    def random_position(self, snake_body):
        while True:
            x = random.randrange(0, WIDTH // SNAKE_SIZE) * SNAKE_SIZE
            y = random.randrange(0, HEIGHT // SNAKE_SIZE) * SNAKE_SIZE
            if (x, y) not in snake_body:
                self.position = (x, y)
                break

    def draw(self, surface):
        pygame.draw.rect(surface, RED, (*self.position, SNAKE_SIZE, SNAKE_SIZE))


class Obstacle:
    def __init__(self):
        self.position = (0, 0)

    def random_position(self, snake_body, food_positions, existing_obstacles):
        while True:
            x = random.randrange(0, WIDTH // SNAKE_SIZE) * SNAKE_SIZE
            y = random.randrange(0, HEIGHT // SNAKE_SIZE) * SNAKE_SIZE
            if (x, y) not in snake_body and (x, y) not in food_positions and (x, y) not in existing_obstacles:
                self.position = (x, y)
                break

    def draw(self, surface):
        x, y = self.position
        points = [
            (x + SNAKE_SIZE // 2, y),           # punta superior
            (x, y + SNAKE_SIZE),                # esquina inferior izquierda
            (x + SNAKE_SIZE, y + SNAKE_SIZE)    # esquina inferior derecha
        ]
        pygame.draw.polygon(surface, BROWN, points)


# --- Funciones UI ---
def draw_button(win, text, x, y, w, h, color, hover_color, font):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    rect = pygame.Rect(x, y, w, h)

    if rect.collidepoint(mouse):
        pygame.draw.rect(win, hover_color, rect)
        if click[0] == 1:
            return True
    else:
        pygame.draw.rect(win, color, rect)

    text_surface = font.render(text, True, BLACK)
    text_rect = text_surface.get_rect(center=rect.center)
    win.blit(text_surface, text_rect)
    return False


def start_screen():
    font = pygame.font.SysFont("consolas", 35, True)
    big_font = pygame.font.SysFont("consolas", 60, True)
    while True:
        WIN.fill(BLACK)
        title = big_font.render("SNAKE RETRO", True, GREEN)
        WIN.blit(title, (WIDTH//2 - title.get_width()//2, 150))
        instr = font.render("Usa las flechas para mover la serpiente", True, GREEN)
        WIN.blit(instr, (WIDTH//2 - instr.get_width()//2, 220))

        if draw_button(WIN, "Iniciar", WIDTH//2 - 100, 300, 200, 50, GREEN, (0,200,0), font):
            return
        if draw_button(WIN, "Salir", WIDTH//2 - 100, 370, 200, 50, RED, (200,0,0), font):
            pygame.quit()
            quit()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        pygame.display.update()


def game_over_screen(score):
    font = pygame.font.SysFont("consolas", 35, True)
    big_font = pygame.font.SysFont("consolas", 60, True)
    while True:
        WIN.fill(BLACK)
        text = big_font.render("GAME OVER", True, RED)
        WIN.blit(text, (WIDTH//2 - text.get_width()//2, 150))
        score_text = font.render(f"Puntuación final: {score}", True, GREEN)
        WIN.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 220))

        if draw_button(WIN, "Reiniciar", WIDTH//2 - 100, 300, 200, 50, GREEN, (0,200,0), font):
            main()
            return
        if draw_button(WIN, "Salir", WIDTH//2 - 100, 370, 200, 50, RED, (200,0,0), font):
            pygame.quit()
            quit()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        pygame.display.update()


# --- Función principal ---
def main():
    clock = pygame.time.Clock()
    snake = Snake()
    foods = [Food() for _ in range(NUM_FRUITS)]
    for f in foods:
        f.random_position(snake.body)

    obstacles = [Obstacle() for _ in range(NUM_OBSTACLES)]
    for o in obstacles:
        o.random_position(snake.body, [f.position for f in foods], [ob.position for ob in obstacles])

    score = 0
    fruits_eaten = 0
    running = True
    font = pygame.font.SysFont("consolas", 30, True)

    while running:
        pygame.time.delay(100)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    snake.change_direction((-SNAKE_SIZE, 0))
                if event.key == pygame.K_RIGHT:
                    snake.change_direction((SNAKE_SIZE, 0))
                if event.key == pygame.K_UP:
                    snake.change_direction((0, -SNAKE_SIZE))
                if event.key == pygame.K_DOWN:
                    snake.change_direction((0, SNAKE_SIZE))

        snake.move()

        # Comer frutas
        for f in foods:
            if snake.body[0] == f.position:
                snake.grow()
                score += 1
                fruits_eaten += 1
                f.random_position(snake.body)
                while f.position == snake.body[0]:
                    f.random_position(snake.body)

                # Cada 2 frutas, añadir un nuevo obstáculo
                if fruits_eaten % 2 == 0:
                    new_obstacle = Obstacle()
                    new_obstacle.random_position(snake.body, [f.position for f in foods], [o.position for o in obstacles])
                    obstacles.append(new_obstacle)

        # Colisión con obstáculos
        for o in obstacles:
            if snake.body[0] == o.position:
                game_over_screen(score)
                return

        # Colisión normal (pared o cuerpo)
        if snake.check_collision():
            game_over_screen(score)
            return

        # Dibujar todo
        WIN.fill(BLACK)
        snake.draw(WIN)
        for f in foods:
            f.draw(WIN)
        for o in obstacles:
            o.draw(WIN)

        score_text = font.render(f"Puntuación: {score}", True, GREEN)
        WIN.blit(score_text, (10, 10))

        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    start_screen()
    main()
