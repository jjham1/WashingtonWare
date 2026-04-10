import pygame
from UI.screen_manager import ScreenManager
from utils import RESOLUTION, UPSCALED

def main():

    pygame.init()
    
    pygame.font.init()
    
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    drawSurface = pygame.Surface(list(map(int, RESOLUTION)))

    screen_w, screen_h = screen.get_size()
    scale_x = float(RESOLUTION[0]) / screen_w
    scale_y = float(RESOLUTION[1]) / screen_h

    screenManager = ScreenManager()

    RUNNING = True
    gameClock = pygame.time.Clock()

    while RUNNING:
        screenManager.draw(drawSurface)

        pygame.transform.scale(drawSurface,
                               screen.get_size(),
                               screen)

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                RUNNING = False
            else:
                if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                    sx, sy = event.pos
                    event = pygame.event.Event(event.type, {
                        "pos": (int(sx * scale_x), int(sy * scale_y)),
                        "button": event.button
                    })
                elif event.type == pygame.MOUSEMOTION:
                    sx, sy = event.pos
                    event = pygame.event.Event(event.type, {
                        "pos": (int(sx * scale_x), int(sy * scale_y)),
                        "rel": (int(event.rel[0] * scale_x), int(event.rel[1] * scale_y)),
                        "buttons": event.buttons
                    })

                result = screenManager.handleEvent(event)

                if result == "exit":
                    RUNNING = False
        
        gameClock.tick(60)
        seconds = gameClock.get_time() / 1000
        
        screenManager.update(seconds)
     
    pygame.quit()


if __name__ == '__main__':
    main()