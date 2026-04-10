from FSMs.screen import ScreenManagerFSM
from gameObjects.engine import GameEngine
from . import TextEntry, EventMenu
from .dialogue import DialogueBox
from utils.vector import vec
from utils.constants import RESOLUTION
from utils.story import SCENES
from gameObjects.animated import AnimatedSpriteBackground

import pygame
from pygame.locals import *
import os


class ScreenManager(object):

    def __init__(self):
        self.state = ScreenManagerFSM(self)
        self.game = GameEngine(self.state)

        # --- Paused overlay text ---
        self.pausedText = TextEntry(vec(0, 0), "Paused")
        size = self.pausedText.getSize()
        midpoint = RESOLUTION // 2 - size
        self.pausedText.position = vec(*midpoint)

        # --- Main Title Headline ---
        self.titleText = TextEntry(
            vec(0, 0), "WARIO IN LEXINGTON",
            font="title", color=(255, 215, 0)
        )
        title_size = self.titleText.getSize()
        self.titleText.position = vec(
            RESOLUTION[0] // 2 - title_size[0] // 2,
            RESOLUTION[1] // 2 - 130
        )

        # Subtitle below title
        self.subtitleText = TextEntry(
            vec(0, 0), "A Course Registration Saga",
            font="default8", color=(220, 200, 120)
        )
        sub_size = self.subtitleText.getSize()
        self.subtitleText.position = vec(
            RESOLUTION[0] // 2 - sub_size[0] // 2,
            self.titleText.position[1] + title_size[1] + 10
        )

        # --- MENUS ---
        self.mainMenu = EventMenu("background.png", fontName="default8")
        self.mainMenu.addOption(
            "start",
            "Press SPACE or ENTER\nto Start Registration",
            RESOLUTION // 2 - vec(0, 20),
            lambda x: x.type == KEYDOWN and x.key in [K_SPACE, K_RETURN],
            center="both",
            pulse=True         
        )

        self.winMenu = EventMenu("wario_congrats.jpg", fontName="default8")
        self.winMenu.addOption(
            "reset",
            "You got the class!\nPress SPACE to play again",
            RESOLUTION // 2 + vec(0, 80),
            lambda x: x.type == KEYDOWN and x.key == K_SPACE,
            center="both",
            pulse=True
        )

        self.loseMenu = EventMenu("background.png", fontName="default8")
        self.loseMenu.addOption(
            "reset",
            "Registration failed...\nPress SPACE to try again",
            RESOLUTION // 2 - vec(0, 20),
            lambda x: x.type == KEYDOWN and x.key == K_SPACE,
            center="both",
            pulse=True
        )

        # --- INTRO DIALOGUE SETUP ---
        self.intro_text = []
        self.dialogue_bgs = {}

        for i, line_data in enumerate(SCENES["intro"]):
            if isinstance(line_data, tuple):
                text = line_data[0]
                bg_info = line_data[1] if len(line_data) > 1 else None
            else:
                text = line_data
                bg_info = None

            self.intro_text.append(text)

            if isinstance(bg_info, dict):
                self.dialogue_bgs[i] = AnimatedSpriteBackground(
                    bg_info["file"],
                    bg_info.get("frames", 1),
                    bg_info.get("fps", 10)
                )

            elif isinstance(bg_info, str):
                try:
                    bg_path = os.path.join("images", bg_info)
                    bg = pygame.image.load(bg_path).convert()
                    self.dialogue_bgs[i] = pygame.transform.scale(bg, list(map(int, RESOLUTION)))
                except Exception as e:
                    print(f"Could not load intro bg {bg_info}: {e}")
                    self.dialogue_bgs[i] = None

            else:
                self.dialogue_bgs[i] = None

        self.dialogue_box = DialogueBox(self.intro_text)

    def draw(self, drawSurf):
        if self.state.isInGame():
            self.game.draw(drawSurf)
            if self.state == "paused":
                self.pausedText.draw(drawSurf)

        elif self.state == "mainMenu":
            self.mainMenu.draw(drawSurf)
            self.titleText.draw(drawSurf)
            self.subtitleText.draw(drawSurf)

        elif self.state == "gameWon":
            self.winMenu.draw(drawSurf)

        elif self.state == "gameOver":
            self.loseMenu.draw(drawSurf)

        elif self.state == "dialogue":
            current_bg = self.dialogue_bgs.get(self.dialogue_box.current_page)

            if hasattr(current_bg, 'draw'):
                current_bg.draw(drawSurf)
            elif current_bg:
                drawSurf.blit(current_bg, (0, 0))
            else:
                drawSurf.fill((0, 0, 0))

            self.dialogue_box.draw(drawSurf)

    def handleEvent(self, event):
        if self.state in ["game", "paused"]:
            if event.type == KEYDOWN and event.key == K_q:
                self.state.quitGame()
            elif event.type == KEYDOWN and event.key == K_p:
                self.state.pause()
            else:
                self.game.handleEvent(event)

        elif self.state == "mainMenu":
            choice = self.mainMenu.handleEvent(event)
            if choice == "start":
                self.state.startDialogue()

        elif self.state == "dialogue":
            self.dialogue_box.handleEvent(event)
            if self.dialogue_box.is_finished:
                self.game.reset()
                self.state.startGame()

        elif self.state in ["gameWon", "gameOver"]:
            menu = self.winMenu if self.state == "gameWon" else self.loseMenu
            choice = menu.handleEvent(event)
            if choice == "reset":
                self.game.reset()
                self.dialogue_box.reset(self.intro_text)
                self.state.startDialogue()  

    def update(self, seconds):
        if self.state == "game":
            self.game.update(seconds)

        elif self.state == "mainMenu":
            self.mainMenu.update(seconds)

        elif self.state == "gameWon":
            self.winMenu.update(seconds)

        elif self.state == "gameOver":
            self.loseMenu.update(seconds)

        elif self.state == "dialogue":
            self.dialogue_box.update(seconds)

            current_bg = self.dialogue_bgs.get(self.dialogue_box.current_page)
            if hasattr(current_bg, 'update'):
                current_bg.update(seconds)
