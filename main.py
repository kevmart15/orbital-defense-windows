"""
Orbital Defense - Windows Version
A tower defense game where you protect your space station
Cross-platform (Windows, Mac, Linux)
"""

import pygame
import math
import random

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
STATION_RADIUS = 150
MAX_TURRET_SLOTS = 12
STATION_MAX_HP = 100
STARTING_CREDITS = 200
FPS = 60

# Colors
COLOR_BG = (5, 5, 15)
COLOR_STATION = (76, 127, 204)
COLOR_STATION_BRIGHT = (102, 178, 255)
COLOR_LASER = (51, 255, 76)
COLOR_MISSILE = (255, 51, 51)
COLOR_TESLA = (76, 127, 255)
COLOR_SHIELD = (255, 229, 51)
COLOR_SCOUT = (255, 102, 102)
COLOR_CRUISER = (255, 153, 25)
COLOR_TANK = (204, 51, 204)
COLOR_SWARM = (153, 255, 153)
COLOR_HUD = (204, 229, 255)
COLOR_CREDITS = (255, 217, 51)

# Game states
STATE_MENU = 0
STATE_BUILDING = 1
STATE_WAVE = 2
STATE_GAMEOVER = 3

class TurretType:
    LASER = 1
    MISSILE = 2
    TESLA = 3
    SHIELD = 4

    NAMES = {1: "Laser", 2: "Missile", 3: "Tesla", 4: "Shield"}
    COSTS = {1: 50, 2: 100, 3: 150, 4: 75}
    COLORS = {1: COLOR_LASER, 2: COLOR_MISSILE, 3: COLOR_TESLA, 4: COLOR_SHIELD}
    FIRE_RATES = {1: 0.3, 2: 1.5, 3: 0.8, 4: 0}
    DAMAGE = {1: 10, 2: 40, 3: 15, 4: 0}
    RANGE = {1: 200, 2: 250, 3: 180, 4: 0}

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Orbital Defense")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        self.state = STATE_MENU
        self.station_hp = STATION_MAX_HP
        self.credits = STARTING_CREDITS
        self.wave = 0
        self.turrets = {}
        self.enemies = []
        self.projectiles = []
        self.selected_turret_type = None

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_input(event)

            self.update(dt)
            self.draw()

        pygame.quit()

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == STATE_MENU:
                if event.key == pygame.K_SPACE:
                    self.state = STATE_BUILDING
            elif self.state == STATE_BUILDING:
                if event.key == pygame.K_SPACE:
                    self.start_wave()
                elif event.key == pygame.K_1:
                    self.selected_turret_type = TurretType.LASER
                elif event.key == pygame.K_2:
                    self.selected_turret_type = TurretType.MISSILE
                elif event.key == pygame.K_3:
                    self.selected_turret_type = TurretType.TESLA
                elif event.key == pygame.K_4:
                    self.selected_turret_type = TurretType.SHIELD
            elif self.state == STATE_GAMEOVER:
                if event.key == pygame.K_r:
                    self.__init__()
                    self.state = STATE_BUILDING

        if event.type == pygame.MOUSEBUTTONDOWN and self.state == STATE_BUILDING:
            if self.selected_turret_type:
                self.try_place_turret(event.pos)

    def try_place_turret(self, mouse_pos):
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        angle = math.atan2(mouse_pos[1] - cy, mouse_pos[0] - cx)

        # Find nearest slot
        slot = int((angle + math.pi) / (2 * math.pi / MAX_TURRET_SLOTS))
        slot_angle = slot * (2 * math.pi / MAX_TURRET_SLOTS) - math.pi

        if slot not in self.turrets:
            cost = TurretType.COSTS[self.selected_turret_type]
            if self.credits >= cost:
                self.turrets[slot] = Turret(slot_angle, self.selected_turret_type)
                self.credits -= cost
                self.selected_turret_type = None

    def start_wave(self):
        self.state = STATE_WAVE
        self.wave += 1
        num_enemies = 5 + self.wave * 3

        for i in range(num_enemies):
            enemy_type = random.choice([0, 0, 1, 1, 2, 3])
            self.enemies.append(Enemy(enemy_type, i * 0.5))

    def update(self, dt):
        if self.state == STATE_WAVE:
            # Update turrets
            for turret in self.turrets.values():
                turret.update(dt, self.enemies, self.projectiles)

            # Update enemies
            for enemy in self.enemies[:]:
                enemy.update(dt)
                if enemy.reached_station:
                    self.station_hp -= enemy.damage
                    self.enemies.remove(enemy)
                    if self.station_hp <= 0:
                        self.state = STATE_GAMEOVER
                elif enemy.hp <= 0:
                    self.credits += enemy.reward
                    self.enemies.remove(enemy)

            # Update projectiles
            for proj in self.projectiles[:]:
                proj.update(dt, self.enemies)
                if proj.dead:
                    self.projectiles.remove(proj)

            # Check if wave complete
            if not self.enemies:
                self.state = STATE_BUILDING

    def draw(self):
        self.screen.fill(COLOR_BG)

        # Draw stars
        for i in range(100):
            x = (i * 137) % WINDOW_WIDTH
            y = (i * 211) % WINDOW_HEIGHT
            pygame.draw.circle(self.screen, (255, 255, 255), (x, y), 1)

        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2

        # Draw station
        pygame.draw.circle(self.screen, COLOR_STATION, (cx, cy), STATION_RADIUS, 5)
        pygame.draw.circle(self.screen, COLOR_STATION_BRIGHT, (cx, cy), STATION_RADIUS - 10, 2)

        # Draw turret slots
        for i in range(MAX_TURRET_SLOTS):
            angle = i * (2 * math.pi / MAX_TURRET_SLOTS) - math.pi
            x = cx + math.cos(angle) * STATION_RADIUS
            y = cy + math.sin(angle) * STATION_RADIUS
            color = (100, 100, 100) if i not in self.turrets else (50, 50, 50)
            pygame.draw.circle(self.screen, color, (int(x), int(y)), 8)

        # Draw turrets
        for turret in self.turrets.values():
            turret.draw(self.screen, cx, cy)

        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(self.screen, cx, cy)

        # Draw projectiles
        for proj in self.projectiles:
            proj.draw(self.screen)

        # Draw HUD
        self.draw_hud()

        if self.state == STATE_MENU:
            self.draw_menu()
        elif self.state == STATE_GAMEOVER:
            self.draw_gameover()

        pygame.display.flip()

    def draw_hud(self):
        # HP
        hp_text = self.font.render(f"HP: {max(0, self.station_hp)}", True, COLOR_HUD)
        self.screen.blit(hp_text, (20, 20))

        # Credits
        credits_text = self.font.render(f"Credits: {self.credits}", True, COLOR_CREDITS)
        self.screen.blit(credits_text, (20, 60))

        # Wave
        wave_text = self.font.render(f"Wave: {self.wave}", True, COLOR_HUD)
        self.screen.blit(wave_text, (20, 100))

        if self.state == STATE_BUILDING:
            # Turret info
            y = 150
            for t_type in [1, 2, 3, 4]:
                name = TurretType.NAMES[t_type]
                cost = TurretType.COSTS[t_type]
                color = TurretType.COLORS[t_type]
                text = self.small_font.render(f"{t_type}: {name} (${cost})", True, color)
                self.screen.blit(text, (20, y))
                y += 30

            inst = self.small_font.render("Click to place | SPACE: Start Wave", True, COLOR_HUD)
            self.screen.blit(inst, (WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT - 40))

class Turret:
    def __init__(self, angle, turret_type):
        self.angle = angle
        self.type = turret_type
        self.fire_timer = 0

    def update(self, dt, enemies, projectiles):
        self.fire_timer -= dt

        if self.type == TurretType.SHIELD:
            return

        if self.fire_timer <= 0 and enemies:
            # Find closest enemy
            cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
            tx = cx + math.cos(self.angle) * STATION_RADIUS
            ty = cy + math.sin(self.angle) * STATION_RADIUS

            closest = None
            closest_dist = float('inf')
            for enemy in enemies:
                dist = math.hypot(enemy.x - tx, enemy.y - ty)
                if dist < closest_dist and dist < TurretType.RANGE[self.type]:
                    closest = enemy
                    closest_dist = dist

            if closest:
                projectiles.append(Projectile(tx, ty, closest, self.type))
                self.fire_timer = TurretType.FIRE_RATES[self.type]

    def draw(self, screen, cx, cy):
        x = cx + math.cos(self.angle) * STATION_RADIUS
        y = cy + math.sin(self.angle) * STATION_RADIUS
        color = TurretType.COLORS[self.type]
        pygame.draw.circle(screen, color, (int(x), int(y)), 12)
        pygame.draw.circle(screen, (255, 255, 255), (int(x), int(y)), 5)

class Enemy:
    def __init__(self, enemy_type, delay):
        self.type = enemy_type
        self.delay = delay
        self.reached_station = False

        types = [
            {"hp": 30, "speed": 80, "damage": 10, "reward": 15, "color": COLOR_SCOUT, "size": 8},
            {"hp": 60, "speed": 50, "damage": 20, "reward": 30, "color": COLOR_CRUISER, "size": 12},
            {"hp": 120, "speed": 30, "damage": 30, "reward": 50, "color": COLOR_TANK, "size": 16},
            {"hp": 20, "speed": 100, "damage": 5, "reward": 10, "color": COLOR_SWARM, "size": 6},
        ]

        data = types[enemy_type]
        self.max_hp = data["hp"]
        self.hp = self.max_hp
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.reward = data["reward"]
        self.color = data["color"]
        self.size = data["size"]

        # Spawn from random edge
        angle = random.uniform(0, 2 * math.pi)
        distance = 600
        self.x = WINDOW_WIDTH // 2 + math.cos(angle) * distance
        self.y = WINDOW_HEIGHT // 2 + math.sin(angle) * distance

    def update(self, dt):
        if self.delay > 0:
            self.delay -= dt
            return

        # Move toward station
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        dx = cx - self.x
        dy = cy - self.y
        dist = math.hypot(dx, dy)

        if dist < STATION_RADIUS:
            self.reached_station = True
        else:
            self.x += (dx / dist) * self.speed * dt
            self.y += (dy / dist) * self.speed * dt

    def draw(self, screen, cx, cy):
        if self.delay > 0:
            return

        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)

        # HP bar
        bar_width = self.size * 3
        bar_height = 4
        hp_percent = self.hp / self.max_hp
        pygame.draw.rect(screen, (255, 0, 0),
                         (self.x - bar_width // 2, self.y - self.size - 8, bar_width, bar_height))
        pygame.draw.rect(screen, (0, 255, 0),
                         (self.x - bar_width // 2, self.y - self.size - 8, bar_width * hp_percent, bar_height))

class Projectile:
    def __init__(self, x, y, target, proj_type):
        self.x = x
        self.y = y
        self.target = target
        self.type = proj_type
        self.speed = 400
        self.dead = False

    def update(self, dt, enemies):
        if self.target not in enemies:
            self.dead = True
            return

        # Move toward target
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        dist = math.hypot(dx, dy)

        if dist < 10:
            self.target.hp -= TurretType.DAMAGE[self.type]
            self.dead = True
        else:
            self.x += (dx / dist) * self.speed * dt
            self.y += (dy / dist) * self.speed * dt

    def draw(self, screen):
        color = TurretType.COLORS[self.type]
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), 4)

    def draw_menu(self):
        title = self.font.render("ORBITAL DEFENSE", True, (255, 255, 255))
        start = self.font.render("Press SPACE to Start", True, COLOR_HUD)
        self.screen.blit(title, (WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(start, (WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 + 20))

    def draw_gameover(self):
        over = self.font.render("GAME OVER", True, (255, 0, 0))
        wave_text = self.font.render(f"Survived {self.wave} Waves", True, COLOR_HUD)
        restart = self.small_font.render("Press R to Restart", True, COLOR_HUD)
        self.screen.blit(over, (WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(wave_text, (WINDOW_WIDTH // 2 - 120, WINDOW_HEIGHT // 2 + 20))
        self.screen.blit(restart, (WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 + 70))

if __name__ == "__main__":
    game = Game()
    game.run()
