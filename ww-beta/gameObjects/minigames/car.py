import pygame
import os
from utils.constants import RESOLUTION
from utils.vector import vec
from .base import MicrogameTemplate
from gameObjects.mobile import Mobile

class FroggerPlayer(Mobile):
    def __init__(self, position):
        super().__init__(position, "car/wario-car.png")
        self.animate = False 

        self.image = self.image.convert_alpha()
        self.image = pygame.transform.scale(self.image, (40, 40))
        self.rect = self.image.get_rect(center=self.position)
        self.hop_distance = 70

    def update(self, seconds):
        super().update(seconds)
        self.rect.center = self.position

class TrafficCar(Mobile):

    _FRAME_COUNTS = {
        "car/potato-cars.png": 4,
        "car/sausage-cars.png": 4,
        "car/shark-cars.png": 2,
        "car/car-truck.png": 2,
    }
    _FPS = {
        "car/potato-cars.png": 3,
        "car/sausage-cars.png": 3,
        "car/shark-cars.png": 6,
        "car/car-truck.png": 3,
    }

    def __init__(self, position, speed_x, image_file):
        super().__init__(position, image_file)

        # Enable animation with correct frame count
        self.nFrames = TrafficCar._FRAME_COUNTS.get(image_file, 1)
        self.framesPerSecond = TrafficCar._FPS.get(image_file, 6)
        self.animate = True

        self._flip = speed_x < 0
        self.velocity = vec(speed_x, 0.0)

        self._apply_transform()

    def _apply_transform(self):
        img = self.image.convert_alpha()
        img = pygame.transform.scale(img, (80, 45))
        if self._flip:
            img = pygame.transform.flip(img, True, False)
        self.image = img
        self.rect = self.image.get_rect(center=self.position)

    def update(self, seconds):
        super().update(seconds)

        self._apply_transform()
        self.rect.center = self.position

        if self.velocity[0] > 0 and self.rect.left > RESOLUTION[0]:
            self.position[0] = -self.rect.width
        elif self.velocity[0] < 0 and self.rect.right < 0:
            self.position[0] = RESOLUTION[0] + self.rect.width

# --- GAME LOGIC ---

class CarGame(MicrogameTemplate):
    """ Cross the road to reach the top. Avoid Pubsafe. """
    time_limit = 10.0 
    
    _IX = int(RESOLUTION[0] * 23  / 240)  
    _IY = int(RESOLUTION[1] * 15  / 160)  
    _IR = int(RESOLUTION[0] * 217 / 240)   
    _IB = int(RESOLUTION[1] * 145 / 160)  

    _SIDEWALK_TOP_Y = 94
    _SIDEWALK_TOP_H = 45                    
    SAFE_H = 45                           
    _LANE_Y = [176, 255, 341, 420]          
    _SPAWN_Y = 480                         

    def setup(self):
        self.player = FroggerPlayer((RESOLUTION[0]//2, CarGame._SPAWN_Y))

        try:
            bg_path = os.path.join("images", "car", "car-background.jpg")
            self.bg_image = pygame.transform.scale(pygame.image.load(bg_path).convert(), list(map(int, RESOLUTION)))
        except Exception:
            self.bg_image = None

        sheet = pygame.image.load(
            os.path.join("images", "ui", "keyboard_mouse.png")
        ).convert_alpha()

        _s = 3
        self._key_up    = pygame.transform.scale(sheet.subsurface(pygame.Rect(320, 80, 16, 18)), (16*_s, 18*_s))
        self._key_left  = pygame.transform.scale(sheet.subsurface(pygame.Rect(304, 94, 16, 18)), (16*_s, 18*_s))
        self._key_down  = pygame.transform.scale(sheet.subsurface(pygame.Rect(320, 94, 16, 18)), (16*_s, 18*_s))
        self._key_right = pygame.transform.scale(sheet.subsurface(pygame.Rect(336, 94, 16, 18)), (16*_s, 18*_s))

        self.enemies = []

        def add_car(x, y, speed_x, image_file):
            self.enemies.append(TrafficCar((x, y), speed_x, image_file))

        L = CarGame._LANE_Y

        add_car(100, L[3], 200.0,  "car/potato-cars.png")   
        add_car(450, L[3], 200.0,  "car/potato-cars.png")

        add_car(300, L[2], -250.0, "car/sausage-cars.png")  
        add_car(650, L[2], -250.0, "car/sausage-cars.png")

        add_car(150, L[1], 300.0,  "car/shark-cars.png")   
        add_car(500, L[1], 300.0,  "car/shark-cars.png")

        add_car(200, L[0], -220.0, "car/car-truck.png")  
        add_car(550, L[0], -220.0, "car/car-truck.png")

    def handleEvent(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.player.position[1] -= self.player.hop_distance
            elif event.key == pygame.K_DOWN:
                self.player.position[1] += self.player.hop_distance
            elif event.key == pygame.K_LEFT:
                self.player.position[0] -= self.player.hop_distance
            elif event.key == pygame.K_RIGHT:
                self.player.position[0] += self.player.hop_distance
                
            self.player.rect.center = self.player.position
            
            hw = self.player.rect.width  // 2
            hh = self.player.rect.height // 2

            if self.player.rect.left < CarGame._IX:
                self.player.position[0] = CarGame._IX + hw
            elif self.player.rect.right > CarGame._IR:
                self.player.position[0] = CarGame._IR - hw

            if self.player.rect.bottom > CarGame._IB:
                self.player.position[1] = CarGame._IB - hh
                
            self.player.rect.center = self.player.position

    def update(self, seconds):
        self.timer += seconds
        
        if self.timer >= self.time_limit:
            self.engine.lose_current_minigame()
            return

        if self.player.rect.top < CarGame._SIDEWALK_TOP_Y + CarGame.SAFE_H:
            self.engine.win_current_minigame()
            return

        for car in self.enemies:
            car.update(seconds) 
            
            if self.player.rect.colliderect(car.rect):
                self.engine.lose_current_minigame()

    def draw(self, drawSurf):
        if self.bg_image:
            drawSurf.blit(self.bg_image, (0, 0))
        else:
            super().draw(drawSurf)
        self.draw_timer_bar(drawSurf) 
        
        safe_zone = pygame.Surface((CarGame._IR - CarGame._IX, CarGame.SAFE_H), pygame.SRCALPHA)
        safe_zone.fill((50, 150, 50, 128))
        drawSurf.blit(safe_zone, (CarGame._IX, CarGame._SIDEWALK_TOP_Y))

        ks = self._key_up.get_width()    
        kh = self._key_up.get_height()   
        ax = CarGame._IR - ks * 3 - 12  
        ay = CarGame._IB - kh * 2 - 12 
        drawSurf.blit(self._key_up,    (ax + ks,     ay))
        drawSurf.blit(self._key_left,  (ax,          ay + kh))
        drawSurf.blit(self._key_down,  (ax + ks,     ay + kh))
        drawSurf.blit(self._key_right, (ax + ks * 2, ay + kh))
        
        for car in self.enemies:
            car.draw(drawSurf)

        self.player.draw(drawSurf)
        self.draw_border(drawSurf)