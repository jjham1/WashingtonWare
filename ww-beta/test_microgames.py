import pygame
import random
import math
import sys

RESOLUTION = (800, 600)

class GameEngine:
    def __init__(self):
        self.status = "playing" 
        
    def win_current_minigame(self):
        self.status = "won"
        
    def lose_current_minigame(self):
        self.status = "lost"

# BASE CLASSES AND HELPERS 
class Sprite:
    def __init__(self, image_name, fallback_color, position, size=(50, 50)):
        self.position = list(position)
        self.velocity = [0.0, 0.0]
        self.size = size
        
        try:
            self.image = pygame.image.load(f"images/{image_name}").convert_alpha()
            self.image = pygame.transform.scale(self.image, size)
        except:
            self.image = pygame.Surface(size)
            self.image.fill(fallback_color)
            
        self.rect = self.image.get_rect()
        self.rect.center = self.position

    def update(self, seconds):
        self.position[0] += self.velocity[0] * seconds
        self.position[1] += self.velocity[1] * seconds
        self.rect.center = self.position

    def draw(self, surface):
        surface.blit(self.image, self.rect)
        
    def enforce_boundaries(self, width, height, bounce=False):
        if self.rect.left < 0:
            self.position[0] = self.size[0] / 2
            if bounce: self.velocity[0] = abs(self.velocity[0])
            else: self.velocity[0] = 0
                
        elif self.rect.right > width:
            self.position[0] = width - self.size[0] / 2
            if bounce: self.velocity[0] = -abs(self.velocity[0])
            else: self.velocity[0] = 0

        if self.rect.top < 0:
            self.position[1] = self.size[1] / 2
            if bounce: self.velocity[1] = abs(self.velocity[1])
            else: self.velocity[1] = 0
            
        elif self.rect.bottom > height:
            self.position[1] = height - self.size[1] / 2
            if bounce: self.velocity[1] = -abs(self.velocity[1])
            else: self.velocity[1] = 0


class MicrogameTemplate(object):
    def __init__(self, engine):
        self.engine = engine 
        self.font = pygame.font.Font(None, 36)
        self.reset()

    def reset(self):
        self.timer = 0.0
        self.setup() 
        
    def setup(self): 
        pass

    def handleEvent(self, event): 
        pass

    def update(self, seconds): 
        pass
    
    def draw(self, drawSurf):
        drawSurf.fill((40, 40, 60))
        time_text = self.font.render(f"Time: {max(0, self.time_limit - self.timer):.1f}", True, (255, 255, 255))
        drawSurf.blit(time_text, (10, 10))

# MICROGAMES
class SnoozeGame(MicrogameTemplate):
    time_limit = 4.0
    def setup(self):
        center_x, center_y = RESOLUTION[0] // 2, RESOLUTION[1] // 2
        self.button = Sprite("orb.png", (200, 50, 50), (center_x, center_y), (80, 80))
        self.arm = Sprite("star.png", (255, 200, 150), (center_x, center_y), (60, 60))
        self.dragging = False

    def handleEvent(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.arm.rect.collidepoint(event.pos): 
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP: 
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.arm.position = list(event.pos)

    def update(self, seconds):
        self.timer += seconds
        self.arm.update(seconds)
        dist = math.hypot(self.arm.position[0] - self.button.position[0], self.arm.position[1] - self.button.position[1])

        if dist > 250: 
            self.engine.win_current_minigame()

        elif self.timer >= self.time_limit: 
            self.engine.lose_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Drag the arm off the snooze!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 150, 50))
        self.button.draw(drawSurf)
        self.arm.draw(drawSurf)

class MatchGame(MicrogameTemplate):
    time_limit = 2.0
    def setup(self):
        self.cards = []
        positions = [(RESOLUTION[0]//4, RESOLUTION[1]//2), (RESOLUTION[0]//2, RESOLUTION[1]//2), (RESOLUTION[0]*3//4, RESOLUTION[1]//2)]
        correct_index = random.randint(0, 2)
        for i in range(3):
            if i == correct_index:
                card = Sprite("star.png", (255, 255, 0), positions[i], (100, 100))
                card.is_target = True
            else:
                card = Sprite("orb.png", (100, 100, 255), positions[i], (100, 100))
                card.is_target = False
            self.cards.append(card)

    def handleEvent(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for card in self.cards:
                if card.rect.collidepoint(event.pos):
                    if card.is_target: self.engine.win_current_minigame()
                    else: self.engine.lose_current_minigame()

    def update(self, seconds):
        self.timer += seconds
        if self.timer >= self.time_limit: self.engine.lose_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Click the Star (Yellow)!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 120, 50))
        for card in self.cards: card.draw(drawSurf)

class CarGame(MicrogameTemplate):
    time_limit = 10.0
    def setup(self):
        self.player = Sprite("star.png", (0, 255, 0), (100, RESOLUTION[1]//2))
        self.accel, self.max_speed = 800.0, 300.0
        self.enemy = Sprite("orb.png", (255, 0, 0), (RESOLUTION[0] - 100, RESOLUTION[1]//2))
        angle = random.uniform(math.pi/2, 3*math.pi/2)
        self.enemy.velocity = [math.cos(angle) * 250.0, math.sin(angle) * 250.0]

    def update(self, seconds):
        self.timer += seconds
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:  self.player.velocity[0] -= self.accel * seconds
        if keys[pygame.K_RIGHT]: self.player.velocity[0] += self.accel * seconds
        if keys[pygame.K_UP]:    self.player.velocity[1] -= self.accel * seconds
        if keys[pygame.K_DOWN]:  self.player.velocity[1] += self.accel * seconds

        speed = math.hypot(*self.player.velocity)
        if speed > self.max_speed:
            scale = self.max_speed / speed
            self.player.velocity[0] *= scale; self.player.velocity[1] *= scale
            
        self.player.velocity[0] *= 0.95; self.player.velocity[1] *= 0.95
        self.player.update(seconds)
        self.player.enforce_boundaries(RESOLUTION[0], RESOLUTION[1], bounce=False)
        
        self.enemy.update(seconds)
        self.enemy.enforce_boundaries(RESOLUTION[0], RESOLUTION[1], bounce=True)

        if self.player.rect.colliderect(self.enemy.rect): self.engine.lose_current_minigame()
        if self.timer >= self.time_limit: self.engine.win_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Dodge Pubsafe (Arrow Keys)!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 180, 50))
        self.player.draw(drawSurf)
        self.enemy.draw(drawSurf)

class BoogerGame(MicrogameTemplate):
    time_limit = 5.0
    def setup(self):
        self.boogers = []
        for i in range(3):
            booger = Sprite("orb.png", (0, 200, 0), (random.randint(100, RESOLUTION[0] - 100), random.randint(-150, -50)), (40, 40))
            booger.velocity[1] = random.uniform(100, 150)
            self.boogers.append(booger)

    def handleEvent(self, event):
        if (event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]) or event.type == pygame.MOUSEBUTTONDOWN:
            for booger in self.boogers[:]:
                if booger.rect.collidepoint(event.pos): self.boogers.remove(booger)

    def update(self, seconds):
        self.timer += seconds
        if not self.boogers: self.engine.win_current_minigame()
        for booger in self.boogers:
            booger.update(seconds)
            if booger.rect.bottom > RESOLUTION[1]: self.engine.lose_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Swipe/Click the falling Boogers!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 180, 50))
        for booger in self.boogers: booger.draw(drawSurf)

class RunGame(MicrogameTemplate):
    time_limit = 15.0
    def setup(self):
        self.player = Sprite("star.png", (255, 255, 0), (100, RESOLUTION[1] - 100))
        self.gravity, self.is_jumping, self.spawn_timer = 900.0, False, 0.0
        self.obstacles = []

    def handleEvent(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_UP and not self.is_jumping:
            self.player.velocity[1] = -500.0
            self.is_jumping = True

    def update(self, seconds):
        self.timer += seconds; self.spawn_timer += seconds
        self.player.velocity[1] += self.gravity * seconds
        self.player.update(seconds)
        
        if self.player.rect.bottom >= RESOLUTION[1] - 50:
            self.player.rect.bottom = RESOLUTION[1] - 50
            self.player.position[1] = self.player.rect.center[1]
            self.player.velocity[1] = 0; self.is_jumping = False
            
        if self.spawn_timer > 1.5:
            obs = Sprite("orb.png", (200, 0, 0), (RESOLUTION[0] + 50, RESOLUTION[1] - 75))
            obs.velocity[0] = -350.0
            self.obstacles.append(obs)
            self.spawn_timer = 0.0
            
        for obs in self.obstacles[:]:
            obs.update(seconds)
            if self.player.rect.colliderect(obs.rect): self.engine.lose_current_minigame()
            if obs.rect.right < 0: self.obstacles.remove(obs)
                
        if self.timer >= self.time_limit: self.engine.win_current_minigame()

    def draw(self, drawSurf):
        super().draw(drawSurf)
        instruction = self.font.render("Press UP to jump obstacles!", True, (255,255,255))
        drawSurf.blit(instruction, (RESOLUTION[0]//2 - 180, 50))
        pygame.draw.rect(drawSurf, (100, 100, 100), (0, RESOLUTION[1]-50, RESOLUTION[0], 50))
        self.player.draw(drawSurf)
        for obs in self.obstacles: obs.draw(drawSurf)


def main():
    pygame.init()
    screen = pygame.display.set_mode(RESOLUTION)
    pygame.display.set_caption("Microgames Tester")
    clock = pygame.time.Clock()

    engine = GameEngine()
    
    # List of all games to test
    games = [
        SnoozeGame(engine),
        # MatchGame(engine),
        # CarGame(engine),
        # BoogerGame(engine),
        # RunGame(engine)
    ]
    
    current_idx = 0
    current_game = games[current_idx]

    running = True
    while running:
        seconds = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            else:
                current_game.handleEvent(event)

        # Check engine status
        if engine.status == "playing":
            current_game.update(seconds)
            
        elif engine.status == "won":
            print(f"You beat: {current_game.__class__.__name__}!")
            
            current_idx = (current_idx + 1) % len(games)
            current_game = games[current_idx]
            current_game.reset()
            engine.status = "playing"
            
        elif engine.status == "lost":
            print(f"You lost: {current_game.__class__.__name__}! Restarting...")
            # Restart the current game
            current_game.reset()
            engine.status = "playing"

        current_game.draw(screen)
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()