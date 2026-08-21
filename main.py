"""
Эволюционный симулятор — Уровень 1 (День 1)
=============================================
10 существ, которые просто двигаются случайно по миру.

Это основа для дальнейшего развития проекта:
  - Неделя 1: еда + поиск ближайшей
  - Неделя 2: размножение с мутациями (мини нейросеть)
  - Неделя 3: голод, борьба за ресурсы
  - ... и далее по плану

Управление:
  ПРОБЕЛ   — пауза / продолжить
  R        — сброс мира
  N        — добавить существо
  + / -    — ускорить / замедлить симуляцию
  ESC      — выход
"""

import math
import random
import sys

import pygame

# ---------------------------------------------------------------------------
# Настройки
# ---------------------------------------------------------------------------

WIDTH, HEIGHT = 900, 600
FPS = 60

CREATURE_COUNT = 10
CREATURE_RADIUS = 7
BASE_SPEED = 1.3          # пикселей за тик при timeScale = 1
TURN_JITTER = 0.35        # максимальный случайный поворот за тик (радианы)
TRAIL_LENGTH = 40

BG_COLOR = (16, 32, 26)
GRID_COLOR = (24, 44, 36)
PANEL_COLOR = (22, 33, 28)
TEXT_COLOR = (231, 240, 234)
MUTED_COLOR = (143, 167, 155)


# ---------------------------------------------------------------------------
# Существо
# ---------------------------------------------------------------------------

class Creature:
    """Одно существо мира. Пока умеет только случайно бродить."""

    _counter = 0

    def __init__(self, x=None, y=None):
        Creature._counter += 1
        self.id = Creature._counter

        self.x = x if x is not None else random.uniform(CREATURE_RADIUS * 2, WIDTH - CREATURE_RADIUS * 2)
        self.y = y if y is not None else random.uniform(CREATURE_RADIUS * 2, HEIGHT - CREATURE_RADIUS * 2)
        self.angle = random.uniform(0, math.tau)
        self.speed = BASE_SPEED * random.uniform(0.7, 1.3)

        # цвет — разброс по зелёно-бирюзовой гамме, чтобы существа отличались
        hue = (140 + (self.id * 37) % 80) / 360.0
        self.color = self._hsv_to_rgb(hue, 0.55, 0.85)

        self.trail = []

    @staticmethod
    def _hsv_to_rgb(h, s, v):
        import colorsys
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        return int(r * 255), int(g * 255), int(b * 255)

    def step(self, time_scale: float):
        """Случайное блуждание: небольшой случайный поворот каждый тик."""
        self.angle += random.uniform(-TURN_JITTER, TURN_JITTER)

        self.x += math.cos(self.angle) * self.speed * time_scale
        self.y += math.sin(self.angle) * self.speed * time_scale

        # отражение от границ мира
        if self.x < CREATURE_RADIUS:
            self.x = CREATURE_RADIUS
            self.angle = math.pi - self.angle
        elif self.x > WIDTH - CREATURE_RADIUS:
            self.x = WIDTH - CREATURE_RADIUS
            self.angle = math.pi - self.angle

        if self.y < CREATURE_RADIUS:
            self.y = CREATURE_RADIUS
            self.angle = -self.angle
        elif self.y > HEIGHT - CREATURE_RADIUS:
            self.y = HEIGHT - CREATURE_RADIUS
            self.angle = -self.angle

        self.trail.append((self.x, self.y))
        if len(self.trail) > TRAIL_LENGTH:
            self.trail.pop(0)

    def draw(self, surface: pygame.Surface):
        # след
        n = len(self.trail)
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int((i / max(n, 1)) * 60)
            if alpha <= 0:
                continue
            trail_surf = pygame.Surface((4, 4), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*self.color, alpha), (2, 2), 2)
            surface.blit(trail_surf, (tx - 2, ty - 2))

        # тело — треугольник, направленный по углу движения
        p1 = (self.x + math.cos(self.angle) * (CREATURE_RADIUS + 3),
              self.y + math.sin(self.angle) * (CREATURE_RADIUS + 3))
        side = self.angle + math.pi * 0.75
        p2 = (self.x + math.cos(side) * CREATURE_RADIUS,
              self.y + math.sin(side) * CREATURE_RADIUS)
        side2 = self.angle - math.pi * 0.75
        p3 = (self.x + math.cos(side2) * CREATURE_RADIUS,
              self.y + math.sin(side2) * CREATURE_RADIUS)
        pygame.draw.polygon(surface, self.color, [p1, p2, p3])


# ---------------------------------------------------------------------------
# Мир / симуляция
# ---------------------------------------------------------------------------

class World:
    def __init__(self):
        self.creatures = []
        self.tick = 0
        self.reset()

    def reset(self):
        self.creatures = [Creature() for _ in range(CREATURE_COUNT)]
        self.tick = 0

    def add_creature(self):
        self.creatures.append(Creature())

    def step(self, time_scale: float):
        for c in self.creatures:
            c.step(time_scale)
        self.tick += 1


# ---------------------------------------------------------------------------
# Приложение
# ---------------------------------------------------------------------------

class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Эволюционный симулятор — День 1")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT + 70))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("Arial", 16)
        self.font_small = pygame.font.SysFont("Arial", 13)

        self.world = World()
        self.paused = False
        self.time_scale = 1.0

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.quit()
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.world.reset()
                elif event.key == pygame.K_n:
                    self.world.add_creature()
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    self.time_scale = min(3.0, round(self.time_scale + 0.2, 1))
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    self.time_scale = max(0.2, round(self.time_scale - 0.2, 1))

    def quit(self):
        pygame.quit()
        sys.exit()

    def draw_grid(self):
        for x in range(0, WIDTH, 35):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 35):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WIDTH, y), 1)

    def draw_panel(self):
        panel_rect = pygame.Rect(0, HEIGHT, WIDTH, 70)
        pygame.draw.rect(self.screen, PANEL_COLOR, panel_rect)
        pygame.draw.line(self.screen, GRID_COLOR, (0, HEIGHT), (WIDTH, HEIGHT), 1)

        status = "Пауза" if self.paused else "Идёт"
        lines = [
            f"Существ: {len(self.world.creatures)}    Тиков: {self.world.tick}    "
            f"Скорость: {self.time_scale:.1f}×    Статус: {status}",
            "Пробел — пауза   R — сброс   N — добавить существо   +/- — скорость   Esc — выход",
        ]
        for i, line in enumerate(lines):
            color = TEXT_COLOR if i == 0 else MUTED_COLOR
            font = self.font if i == 0 else self.font_small
            surf = font.render(line, True, color)
            self.screen.blit(surf, (16, HEIGHT + 12 + i * 24))

    def run(self):
        while True:
            self.handle_events()

            if not self.paused:
                self.world.step(self.time_scale)

            self.screen.fill(BG_COLOR)
            self.draw_grid()
            for c in self.world.creatures:
                c.draw(self.screen)
            self.draw_panel()

            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    App().run()