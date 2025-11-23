import pgzrun
from random import randint, choice, shuffle
import math

WIDTH = HEIGHT = 640
TILE_SIZE = 32

GAME_MAP = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 5, 1, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 1, 2, 0, 1, 0, 1, 0, 0, 5, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1],
    [1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 5, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 2, 1, 0, 1],
    [1, 0, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 2, 1],
    [1, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 1, 0, 1],
    [1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 4, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]

class Entity:
    def __init__(self, gx, gy, speed=0.2):
        self.grid_x = self.target_x = gx
        self.grid_y = self.target_y = gy
        self.x = gx * TILE_SIZE + TILE_SIZE // 2
        self.y = gy * TILE_SIZE + TILE_SIZE // 2
        self.is_moving = False
        self.speed = speed
        self.frame = self.counter = 0
        
    def move_to(self, dx, dy):
        nx, ny = self.grid_x + dx, self.grid_y + dy
        if 0 <= nx < 20 and 0 <= ny < 20 and GAME_MAP[ny][nx] != 1:
            self.target_x, self.target_y = nx, ny
            self.is_moving = True
            self.frame = self.counter = 0
            return True
        return False
    
    def update_position(self):
        if self.is_moving:
            tx = self.target_x * TILE_SIZE + TILE_SIZE // 2
            ty = self.target_y * TILE_SIZE + TILE_SIZE // 2
            dx, dy = tx - self.x, ty - self.y
            dist = (dx**2 + dy**2)**0.5
            if dist < 2:
                self.x, self.y = tx, ty
                self.grid_x, self.grid_y = self.target_x, self.target_y
                self.is_moving = False
                self.frame = self.counter = 0
            else:
                self.x += dx * self.speed
                self.y += dy * self.speed

class Player(Entity):
    def __init__(self, gx, gy):
        super().__init__(gx, gy, 0.2)
        self.lives = 3
        self.has_key = False
        self.invuln_timer = 0
        self.cooldown = 0

        # Direction the player is facing: "down", "up", "left", "right"
        self.direction = "down"

        # Animation configuration
        self.anim_speed_run = 4     # faster when moving
        self.anim_speed_idle = 10   # slower when idle
        self.total_frames = 8       # 000..007

    def _current_anim_prefix(self):
        """Return the base name of the current animation, e.g. 'run_down' or 'idle_left'."""
        state = "run" if self.is_moving else "idle"
        return f"{state}_{self.direction}"

    def _update_direction_from_input(self, dx, dy):
        if dy < 0:
            self.direction = "up"
        elif dy > 0:
            self.direction = "down"
        elif dx < 0:
            self.direction = "left"
        elif dx > 0:
            self.direction = "right"

    def update(self, sound_mgr):
        if self.lives <= 0:
            return

        # Invulnerability timer
        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        # Handle movement input with small cooldown
        if self.cooldown > 0:
            self.cooldown -= 1
        elif not self.is_moving:
            dx = dy = 0
            if keyboard.w or keyboard.up:
                dy = -1
            elif keyboard.s or keyboard.down:
                dy = 1
            elif keyboard.a or keyboard.left:
                dx = -1
            elif keyboard.d or keyboard.right:
                dx = 1

            if dx != 0 or dy != 0:
                self._update_direction_from_input(dx, dy)
                if self.move_to(dx, dy):
                    self.cooldown = 8

        # Animation frame update
        self.counter += 1
        speed = self.anim_speed_run if self.is_moving else self.anim_speed_idle
        if self.counter >= speed:
            self.counter = 0
            self.frame = (self.frame + 1) % self.total_frames

        # Position interpolation
        self.update_position()

    def take_damage(self):
        if not self.invuln_timer and self.lives > 0:
            self.lives -= 1
            self.invuln_timer = 60
            return True
        return False

    def draw(self):
        # Blink effect when invulnerable
        if self.invuln_timer and self.invuln_timer // 5 % 2:
            return

        prefix = self._current_anim_prefix()       # e.g. "run_down"
        frame_str = f"{self.frame:03}"            # 000..007
        image_name = f"{prefix}{frame_str}"       # e.g. "run_down003"

        actor = Actor(image_name)
        actor.pos = (self.x, self.y)
        actor.draw()

class Enemy(Entity):
    def __init__(self, gx, gy):
        super().__init__(gx, gy, 0.08)
        self.timer = 0
        self.delay = randint(60, 120)
        self.sprites = [
            "slime_normal_rest",
            "slime_normal_flat",
            "slime_normal_walk_a",
            "slime_normal_walk_b",
        ]
    
    def update(self, player):
        self.counter += 1
        speed = 10 if self.is_moving else 20
        if self.counter >= speed:
            self.counter = 0
            self.frame = (self.frame + 1) % 2
        
        if not self.is_moving:
            self.timer += 1
            if self.timer >= self.delay:
                self.timer = 0
                self.delay = randint(60, 120)
                dx, dy = choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
                nx, ny = self.grid_x + dx, self.grid_y + dy
                if 0 <= nx < 20 and 0 <= ny < 20 and GAME_MAP[ny][nx] not in [1, 2, 3, 4]:
                    self.move_to(dx, dy)
        self.update_position()
    
    def draw(self):
        image = self.sprites[2 + self.frame] if self.is_moving else self.sprites[self.frame]
        actor = Actor(image)
        actor.pos = (self.x, self.y)
        actor.draw()

class Button:
    def __init__(self, x, y, w, h, text, size=28):
        self.rect = Rect((x, y), (w, h))
        self.text = text
        self.size = size
        self.hovered = False
        self.pulse = 0
    
    def update(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        self.pulse += 0.1
    
    def draw(self):
        outer, inner = (
            (220, 180, 100), (40, 25, 15)
        ) if self.hovered else (
            (180, 140, 70), (25, 15, 10)
        )
        inner_rect = Rect(
            (self.rect.x + 4, self.rect.y + 4),
            (self.rect.width - 8, self.rect.height - 8),
        )
        screen.draw.filled_rect(self.rect, outer)
        screen.draw.filled_rect(inner_rect, inner)
        
        for i in range(3):
            o = i + 1
            r = Rect(
                (self.rect.x + o, self.rect.y + o),
                (self.rect.width - o * 2, self.rect.height - o * 2),
            )
            screen.draw.rect(r, (100 + i * 20, 70 + i * 15, 30 + i * 10))
        
        col = (200, 170, 120) if not self.hovered else (255, 220, 150)
        if self.hovered:
            glow = int(abs(math.sin(self.pulse)) * 30)
            col = tuple(min(255, c + glow) for c in col)
        screen.draw.text(self.text, center=self.rect.center, fontsize=self.size, color=col)

class Game:
    def __init__(self):
        self.state = "menu"
        self.player = None
        self.enemies = []
        self.chests = []
        self.walls = []
        self.door = None
        
        self.buttons = {
            "start": Button(200, 280, 240, 55, "BEGIN JOURNEY"),
            "music": Button(200, 350, 240, 50, "Music: ON", 24),
            "sound": Button(200, 410, 240, 50, "Sound: ON", 24),
            "exit": Button(200, 480, 240, 50, "Abandon Quest", 24),
        }
        
        self.music_on = True
        self.sound_on = True
        self.particles = []
        self.timer = 0
        self.pulse = 0
        self.victory_delay = 0
        
        try:
            music.play("background")
        except:
            pass
    
    def start(self):
        self.state = "playing"
        self.player = Player(1, 1)
        self.enemies, self.chests, self.walls = [], [], []
        self.timer = 0
        self.victory_delay = 0
        
        chest_pos = []
        for y in range(20):
            for x in range(20):
                t = GAME_MAP[y][x]
                if t == 1:
                    self.walls.append(Actor("wall1", pos=(x * TILE_SIZE + 16, y * TILE_SIZE + 16)))
                elif t == 2:
                    chest_pos.append((x, y))
                elif t == 4:
                    self.door = Actor("door_closed", pos=(x * TILE_SIZE + 16, y * TILE_SIZE + 16))
                elif t == 5:
                    self.enemies.append(Enemy(x, y))
        
        shuffle(chest_pos)
        for i, (x, y) in enumerate(chest_pos):
            c = Actor("chest_closed", pos=(x * TILE_SIZE + 16, y * TILE_SIZE + 16))
            c.gx = x
            c.gy = y
            c.has_key = (i == 0)
            c.open = False
            self.chests.append(c)
    
    def play_sound(self, name):
        if not self.sound_on:
            return
        try:
            getattr(sounds, name).play()
        except:
            pass
    
    def update(self):
        self.timer += 1
        self.pulse += 0.05
        
        if self.state == "menu":
            if self.timer % 10 == 0:
                self.particles.append({
                    "x": randint(0, WIDTH),
                    "y": HEIGHT,
                    "speed": randint(1, 3),
                    "alpha": randint(100, 200),
                })
            for p in self.particles:
                p["y"] -= p["speed"]
            self.particles = [p for p in self.particles if p["y"] > 0]
        
        elif self.state == "playing":
            if self.victory_delay:
                self.victory_delay -= 1
                if not self.victory_delay:
                    self.state = "won"
                    self.particles = []
                    self.timer = 0
                return
            
            self.player.update(self)
            
            for e in self.enemies:
                e.update(self.player)
                if e.grid_x == self.player.grid_x and e.grid_y == self.player.grid_y:
                    if self.player.take_damage():
                        self.play_sound("hit")
                        if self.player.lives <= 0:
                            self.state = "dead"
                            self.play_sound("game_over")
                            self.particles = []
                            self.timer = 0
            
            for c in self.chests:
                if c.gx == self.player.grid_x and c.gy == self.player.grid_y and not c.open:
                    c.open = True
                    c.image = "chest_open"
                    if c.has_key:
                        self.player.has_key = True
                        self.play_sound("find_key")
                    else:
                        self.play_sound("open_chest")
            
            if self.door and self.door.image == "door_closed":
                dx = self.door.x // TILE_SIZE
                dy = self.door.y // TILE_SIZE
                if self.player.grid_x == dx and self.player.grid_y == dy:
                    if self.player.has_key:
                        self.door.image = "door_open"
                        self.play_sound("dooropen_1")
                        self.victory_delay = 30
                    else:
                        self.play_sound("doorclose")
        
        elif self.state in ["won", "dead"]:
            is_won = (self.state == "won")
            if self.timer % 3 == 0:
                self.particles.append({
                    "x": randint(100, WIDTH - 100),
                    "y": randint(100, HEIGHT - 100) if is_won else 0,
                    "vx": randint(-2, 2),
                    "vy": randint(-3, -1) if is_won else randint(2, 5),
                    "life": 60,
                    "size": randint(2, 5),
                    "alpha": randint(120, 220),
                })
            for p in self.particles:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["life"] -= 1
            self.particles = [
                p for p in self.particles
                if p["life"] > 0 and 0 < p["y"] < HEIGHT
            ]
    
    def draw(self):
        if self.state == "menu":
            screen.fill((10, 8, 15))
            for p in self.particles:
                screen.draw.filled_circle(
                    (p["x"], int(p["y"])),
                    2,
                    (p["alpha"], p["alpha"] // 2, p["alpha"] // 3),
                )
            
            for i in range(5, 0, -1):
                o = i * 2
                r = Rect((30 - o, 30 - o), (580 + o * 2, 580 + o * 2))
                screen.draw.rect(r, (50 + i * 10, 30 + i * 10, 10 + i * 10))
            
            glow = int(abs(math.sin(self.pulse)) * 30)
            for text, y, size in [("THE ABYSSAL", 120, 48), ("LABYRINTH", 170, 54)]:
                screen.draw.text(text, center=(324, y + 4), fontsize=size, color=(20, 10, 10))
                screen.draw.text(
                    text,
                    center=(320, y),
                    fontsize=size,
                    color=(150 + glow, 100 + glow, 180 + glow),
                )
            
            sub = Rect((150, 205), (340, 40))
            screen.draw.filled_rect(sub, (20, 15, 25))
            for i in range(3):
                r = Rect((150 - i, 205 - i), (340 + i * 2, 40 + i * 2))
                screen.draw.rect(r, (100 - i * 20, 70 - i * 15, 40 - i * 10))
            screen.draw.text(
                "Seek the key and escape the depths",
                center=(320, 225),
                fontsize=18,
                color=(160, 140, 120),
            )
            
            for b in self.buttons.values():
                b.draw()
            
            screen.draw.text(
                "~ A Roguelike Adventure ~",
                center=(320, 590),
                fontsize=16,
                color=(100, 80, 70),
            )
        
        elif self.state == "playing":
            screen.fill((30, 25, 40))
            for w in self.walls:
                w.draw()
            for c in self.chests:
                c.draw()
            if self.door:
                self.door.draw()
            for e in self.enemies:
                e.draw()
            self.player.draw()
            
            if self.player.has_key:
                screen.draw.text("Key:", (140, 10), fontsize=25, color=(255, 215, 0))
                try:
                    key_actor = Actor("key")
                    key_actor.pos = (216, 26)
                    key_actor.draw()
                except:
                    screen.draw.filled_rect((200, 10, 30, 30), (255, 255, 0))
            else:
                screen.draw.text("Key: ???", (140, 10), fontsize=25, color=(150, 150, 150))
            
            for i in range(self.player.lives):
                screen.draw.filled_circle((610 - i * 35, 20), 10, (255, 50, 50))
            
            screen.draw.text(
                "WASD or Arrows to move",
                (10, 610),
                fontsize=20,
                color=(200, 200, 200),
            )
        
        else:
            is_won = (self.state == "won")
            screen.fill((10, 25, 15) if is_won else (20, 10, 15))
            
            for p in self.particles:
                life_ratio = max(0, min(1, p["life"] / 60))
                alpha = int(life_ratio * 255)
                color = (alpha, 255, 100) if is_won else (p["alpha"], 50, 50)
                screen.draw.filled_circle((int(p["x"]), int(p["y"])), p["size"], color)
            
            panel = Rect((80, 150), (480, 340))
            for i in range(6, 0, -1):
                c = 40 + i * 10
                r = Rect((80 - i * 2, 150 - i * 2), (480 + i * 4, 340 + i * 4))
                if is_won:
                    screen.draw.rect(r, (c, c + 20, c))
                else:
                    screen.draw.rect(r, (c + 10, c // 2, c // 2))
            screen.draw.filled_rect(panel, (15, 35, 20) if is_won else (30, 15, 15))
            
            glow = int(abs(math.sin(self.timer * 0.1)) * 40)
            title = "VICTORY!" if is_won else "DEFEATED"
            title_color = (
                min(255, 100 + glow),
                255,
                min(255, 150 + glow),
            ) if is_won else (
                255,
                min(255, 80 + glow),
                min(255, 80 + glow),
            )
            screen.draw.text(
                title,
                center=(323, 243),
                fontsize=64 if is_won else 60,
                color=(10, 20 if is_won else 5, 10 if is_won else 5),
            )
            screen.draw.text(
                title,
                center=(320, 240),
                fontsize=64 if is_won else 60,
                color=title_color,
            )
            
            y = 290
            screen.draw.line(
                (120, y),
                (520, y),
                (80, 150, 100) if is_won else (120, 50, 50),
            )
            screen.draw.line(
                (120, y + 2),
                (520, y + 2),
                (120, 200, 140) if is_won else (180, 70, 70),
            )
            
            if is_won:
                texts = [
                    ("You have escaped the", 330, 24, (180, 220, 190)),
                    ("Abyssal Labyrinth!", 365, 28, (200, 240, 210)),
                    ("The darkness has been conquered", 410, 18, (140, 180, 150)),
                ]
            else:
                texts = [
                    ("The slimes have consumed you", 330, 24, (220, 150, 150)),
                    ("in the depths below...", 365, 22, (200, 140, 140)),
                    ("Your quest has ended in darkness", 410, 18, (160, 120, 120)),
                ]
            for text, ty, size, color in texts:
                screen.draw.text(text, center=(320, ty), fontsize=size, color=color)
            
            inst = Rect((180, 450), (280, 45))
            screen.draw.filled_rect(inst, (25, 45, 30) if is_won else (40, 20, 20))
            for i in range(2):
                r = Rect((180 - i, 450 - i), (280 + i * 2, 45 + i * 2))
                col = (
                    100 + i * 30,
                    180 + i * 20,
                    120 + i * 20,
                ) if is_won else (
                    150 + i * 20,
                    80 + i * 10,
                    80 + i * 10,
                )
                screen.draw.rect(r, col)
            msg = "Press SPACE to continue" if is_won else "Press SPACE to try again"
            screen.draw.text(
                msg,
                center=(320, 473),
                fontsize=20,
                color=(180, 220, 190) if is_won else (220, 150, 150),
            )

game = Game()

def update():
    game.update()

def draw():
    game.draw()

def on_key_down(key):
    if game.state in ["won", "dead"] and key == keys.SPACE:
        game.state = "menu"
        game.particles = []
        game.timer = 0

def on_mouse_move(pos):
    if game.state == "menu":
        for b in game.buttons.values():
            b.update(pos)

def on_mouse_down(pos):
    if game.state == "menu":
        if game.buttons["start"].rect.collidepoint(pos):
            game.start()
        elif game.buttons["music"].rect.collidepoint(pos):
            game.music_on = not game.music_on
            game.buttons["music"].text = f"Music: {'ON' if game.music_on else 'OFF'}"
            try:
                if game.music_on:
                    music.play("background")
                else:
                    music.stop()
            except:
                pass
        elif game.buttons["sound"].rect.collidepoint(pos):
            game.sound_on = not game.sound_on
            game.buttons["sound"].text = f"Sound: {'ON' if game.sound_on else 'OFF'}"
        elif game.buttons["exit"].rect.collidepoint(pos):
            exit()

pgzrun.go()
