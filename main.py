import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voxel Lilypad River Hop — Cute Pygame")
clock = pygame.time.Clock()

# Palette Voxel Nocturne & Rivière Scintillante
SKY_BG = (12, 16, 34)
GRASS_TOP = (92, 174, 82)
GRASS_SIDE = (68, 136, 62)
WATER_DEEP = (24, 58, 108)
WATER_WAVE = (48, 106, 172)
LILY_GREEN = (84, 186, 104)
LILY_LIGHT = (128, 224, 142)
LOTUS_PINK = (255, 168, 212)
LOG_BROWN = (138, 88, 56)
LOG_LIGHT = (172, 116, 78)
FROG_GREEN = (118, 228, 112)
FROG_BELLY = (212, 252, 188)
FROG_CHEEK = (255, 148, 184)
FIREFLY_GOLD = (255, 228, 92)
OUTLINE = (22, 20, 32)
TEXT_COLOR = (245, 246, 255)
GRAY = (138, 146, 172)

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class PixelSpark:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1.2, 2.8)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = 45
        self.max_life = 45

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color, alpha), (1, 1, 6, 6))
        surface.blit(s, (int(self.x) - 4, int(self.y) - 4))


class RiverPlatform:
    def __init__(self, x, lane_y, speed, direction, kind="lilypad"):
        self.x = float(x)
        self.y = float(lane_y)
        self.speed = speed
        self.direction = direction
        self.kind = kind
        self.w = 84 if kind == "lilypad" else 132
        self.h = 34
        self.has_flower = (kind == "lilypad" and random.random() < 0.35)

    def update(self):
        self.x += self.speed * self.direction
        if self.direction == 1 and self.x - self.w // 2 > WIDTH + 80:
            self.x = -self.w
        elif self.direction == -1 and self.x + self.w // 2 < -80:
            self.x = WIDTH + self.w

    def get_rect(self):
        return pygame.Rect(int(self.x - self.w // 2 + 4), int(self.y - self.h // 2 + 4), self.w - 8, self.h - 8)

    def draw(self, surface):
        ix = int(self.x - self.w // 2)
        iy = int(self.y - self.h // 2)

        if self.kind == "lilypad":
            pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, self.h))
            pygame.draw.rect(surface, LILY_GREEN, (ix + 2, iy + 2, self.w - 4, self.h - 4))
            pygame.draw.rect(surface, LILY_LIGHT, (ix + 6, iy + 5, self.w - 16, self.h - 14))
            pygame.draw.rect(surface, WATER_DEEP, (ix + self.w - 14, iy + self.h // 2 - 4, 14, 8))
            if self.has_flower:
                pygame.draw.rect(surface, OUTLINE, (ix + 10, iy + 6, 12, 12))
                pygame.draw.rect(surface, LOTUS_PINK, (ix + 11, iy + 7, 10, 10))
                pygame.draw.rect(surface, FIREFLY_GOLD, (ix + 14, iy + 10, 4, 4))
        else:
            pygame.draw.rect(surface, OUTLINE, (ix, iy + 2, self.w, self.h - 4))
            pygame.draw.rect(surface, LOG_BROWN, (ix + 2, iy + 4, self.w - 4, self.h - 8))
            pygame.draw.rect(surface, LOG_LIGHT, (ix + 6, iy + 7, self.w - 12, 6))
            pygame.draw.rect(surface, LOG_LIGHT, (ix + 2, iy + 4, 8, self.h - 8))
            pygame.draw.rect(surface, LOG_LIGHT, (ix + self.w - 10, iy + 4, 8, self.h - 8))


class GoldenFirefly:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.phase += 0.1

    def draw(self, surface):
        bob = int(math.sin(self.phase) * 3)
        ix, iy = int(self.x), int(self.y + bob)
        halo = pygame.Surface((26, 26), pygame.SRCALPHA)
        pygame.draw.rect(halo, (*FIREFLY_GOLD, 55), (0, 0, 26, 26))
        surface.blit(halo, (ix - 13, iy - 13))

        pygame.draw.rect(surface, OUTLINE, (ix - 6, iy - 5, 12, 10))
        pygame.draw.rect(surface, FIREFLY_GOLD, (ix - 4, iy - 3, 8, 6))


class VoxelFrog:
    def __init__(self, start_x, start_y):
        self.start_x = start_x
        self.start_y = start_y
        self.x = float(start_x)
        self.y = float(start_y)
        self.hop_timer = 0
        self.facing_right = True
        self.goal_timer = 0

    def reset_pos(self):
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.hop_timer = 0
        self.goal_timer = 0

    def move(self, dx, dy):
        if self.goal_timer > 0:
            return
        self.x = max(45, min(WIDTH - 45, self.x + dx))
        self.y = max(112, min(HEIGHT - 45, self.y + dy))
        if dx > 0:
            self.facing_right = True
        elif dx < 0:
            self.facing_right = False
        self.hop_timer = 8

    def get_rect(self):
        return pygame.Rect(int(self.x) - 12, int(self.y) - 12, 24, 24)

    def draw(self, surface):
        hop = -6 if self.hop_timer > 0 else 0
        if self.hop_timer > 0:
            self.hop_timer -= 1

        ix, iy = int(self.x), int(self.y + hop)

        pygame.draw.rect(surface, OUTLINE, (ix - 18, iy + 2, 8, 10))
        pygame.draw.rect(surface, FROG_GREEN, (ix - 17, iy + 3, 6, 8))
        pygame.draw.rect(surface, OUTLINE, (ix + 10, iy + 2, 8, 10))
        pygame.draw.rect(surface, FROG_GREEN, (ix + 11, iy + 3, 6, 8))

        pygame.draw.rect(surface, OUTLINE, (ix - 14, iy - 12, 28, 22))
        pygame.draw.rect(surface, FROG_GREEN, (ix - 12, iy - 10, 24, 18))
        pygame.draw.rect(surface, FROG_BELLY, (ix - 8, iy - 2, 16, 8))

        for ex in (-11, 3):
            pygame.draw.rect(surface, OUTLINE, (ix + ex, iy - 21, 9, 10))
            pygame.draw.rect(surface, FROG_GREEN, (ix + ex + 1, iy - 20, 7, 8))
            pygame.draw.rect(surface, (255, 255, 255), (ix + ex + 2, iy - 18, 5, 5))
            pygame.draw.rect(surface, OUTLINE, (ix + ex + 4, iy - 17, 2, 3))

        pygame.draw.rect(surface, FROG_CHEEK, (ix - 10, iy - 7, 4, 3))
        pygame.draw.rect(surface, FROG_CHEEK, (ix + 6, iy - 7, 4, 3))


LANE_STEP = 56
START_Y = HEIGHT - 52
GOAL_Y = 122
LANE_YS = [START_Y - LANE_STEP * i for i in range(1, 8)]


def build_river(level):
    platforms = []
    fireflies = []
    speed_mult = 1.0 + (level - 1) * 0.14
    for idx, ly in enumerate(LANE_YS):
        direction = 1 if idx % 2 == 0 else -1
        base_speed = random.uniform(1.6, 2.8) * speed_mult
        kind = "log" if idx % 3 == 1 else "lilypad"
        count = 4 if kind == "lilypad" else 3
        spacing = (WIDTH + 160) / count
        offset = random.uniform(0, spacing)
        for c in range(count):
            px = offset + c * spacing - 80
            plat = RiverPlatform(px, ly, base_speed, direction, kind=kind)
            platforms.append(plat)
            if random.random() < 0.25:
                fireflies.append(GoldenFirefly(px, ly - 10))
    return platforms, fireflies


frog = VoxelFrog(WIDTH // 2, START_Y)
level = 1
score = 0
best_score = 0
lives = 3
platforms, fireflies = build_river(level)
sparks = []

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w, pygame.K_z):
                frog.move(0, -LANE_STEP)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                frog.move(0, LANE_STEP)
            elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_q):
                frog.move(-52, 0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                frog.move(52, 0)
            elif event.key == pygame.K_r:
                level = 1
                score = 0
                lives = 3
                frog.reset_pos()
                platforms, fireflies = build_river(level)
                sparks.clear()

    for p in platforms:
        p.update()

    # Arrivée sur la berge fleurie du haut avec courte pause visible
    if frog.goal_timer > 0:
        frog.goal_timer -= 1
        if frog.goal_timer == 0:
            frog.reset_pos()
            platforms, fireflies = build_river(level)
    elif frog.y <= GOAL_Y + 12:
        score += 100 * level
        best_score = max(best_score, score)
        level += 1
        frog.goal_timer = 25
        for _ in range(18):
            sparks.append(PixelSpark(frog.x, frog.y, FROG_GREEN))

    # Collecte des lucioles dorées
    frog_rect = frog.get_rect()
    for ff in fireflies[:]:
        ff.update()
        ff_rect = pygame.Rect(int(ff.x) - 10, int(ff.y) - 10, 20, 20)
        if frog_rect.colliderect(ff_rect):
            fireflies.remove(ff)
            score += 30
            best_score = max(best_score, score)
            for _ in range(10):
                sparks.append(PixelSpark(ff.x, ff.y, FIREFLY_GOLD))

    # Vérification de la traversée de la rivière si la grenouille n'est pas en pause de victoire
    in_river = (GOAL_Y + 25) < frog.y < (START_Y - 25) and frog.goal_timer == 0
    if in_river:
        carrying_plat = None
        for p in platforms:
            if frog_rect.colliderect(p.get_rect()):
                carrying_plat = p
                break

        if carrying_plat:
            frog.x += carrying_plat.speed * carrying_plat.direction
            if frog.x < 25 or frog.x > WIDTH - 25:
                carrying_plat = None

        if not carrying_plat:
            for _ in range(14):
                sparks.append(PixelSpark(frog.x, frog.y, (135, 205, 255)))
            lives -= 1
            frog.reset_pos()
            if lives <= 0:
                level = 1
                score = 0
                lives = 3
                platforms, fireflies = build_river(level)

    for sp in sparks[:]:
        sp.update()
        if sp.life <= 0:
            sparks.remove(sp)

    # --- RENDU GRAPHIQUE ---
    screen.fill(SKY_BG)
    ticks = pygame.time.get_ticks()

    pygame.draw.rect(screen, GRASS_TOP, (0, 82, WIDTH, 66))
    pygame.draw.rect(screen, GRASS_SIDE, (0, 142, WIDTH, 8))

    river_top = 150
    river_h = (HEIGHT - 88) - river_top
    pygame.draw.rect(screen, WATER_DEEP, (0, river_top, WIDTH, river_h))

    for wy in range(river_top + 18, river_top + river_h - 12, 42):
        for wx in range(30, WIDTH - 40, 95):
            shift = int(math.sin(ticks * 0.003 + wx + wy) * 8)
            pygame.draw.rect(screen, WATER_WAVE, (wx + shift, wy, 26, 4))

    pygame.draw.rect(screen, GRASS_TOP, (0, HEIGHT - 84, WIDTH, 84))
    pygame.draw.rect(screen, GRASS_SIDE, (0, HEIGHT - 88, WIDTH, 6))

    for p in platforms:
        p.draw(screen)

    for ff in fireflies:
        ff.draw(screen)

    frog.draw(screen)

    for sp in sparks:
        sp.draw(screen)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("VOXEL LILYPAD RIVER HOP — TRAVERSE LA RIVIÈRE", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Score : {score} | Record : {best_score} | Niveau : {level} | Vies : {'♥' * lives}",
        True,
        FROG_GREEN,
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("Flèches / ZQSD / WASD : Bondir | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()