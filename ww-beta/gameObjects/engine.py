from FSMs.game_flow import GameFlowFSM
from .minigames import SnoozeGame, MatchGame, CarGame, BoogerGame, RunGame

from UI.dialogue import DialogueBox  
from utils.story import SCENES       
from utils.constants import RESOLUTION 
from gameObjects.animated import AnimatedSpriteBackground 

import pygame
import os

class GameEngine(object):
    def __init__(self, screen_fsm):
        self.screen_fsm = screen_fsm
        self.flow_state = GameFlowFSM(self)

        self.lives = 3

        # --- Transition State ---
        self.transitioning = False
        self.transition_timer = 0.0
        self.transition_time = 1.5 
        self.last_result = ""

        # --- Dialogue State ---
        self.in_dialogue = False
        self.dialogue_box = DialogueBox([""]) 
        
        # --- Scene Management ---
        self.scene_bgs = []  
        self.bg_cache = {}   
        
        self.font = pygame.font.Font(None, 64)
        self.small_font = pygame.font.Font(None, 36)

        self.games = {
            "snooze": SnoozeGame(self),
            "match": MatchGame(self),
            "car": CarGame(self),
            "booger": BoogerGame(self),
            "run": RunGame(self)
        }

    def current_game(self):
        return self.games.get(self.flow_state.current_state.id)
    
    def reset(self):
        self.lives = 3
        self.transitioning = False
        self.in_dialogue = False
        self.flow_state.reset_flow()

        for game in self.games.values():
            game.reset()
    
    def draw(self, drawSurf):
        if self.in_dialogue:
            drawSurf.fill((0, 0, 0))
        elif self.current_game():
            self.current_game().draw(drawSurf)

        if self.transitioning:
            overlay = pygame.Surface(list(map(int, RESOLUTION)))
            overlay.set_alpha(200) 
            
            if self.last_result == "win":
                overlay.fill((0, 150, 0))
                text = self.font.render("SUCCESS!", True, (255, 255, 255))
            else:
                overlay.fill((180, 0, 0))
                text = self.font.render("FAILURE...", True, (255, 255, 255))
                
            drawSurf.blit(overlay, (0,0))
            text_rect = text.get_rect(center=(RESOLUTION[0]//2, RESOLUTION[1]//2 - 20))
            drawSurf.blit(text, text_rect)

        elif self.in_dialogue:
            current_page = self.dialogue_box.current_page
            
            if current_page < len(self.scene_bgs) and self.scene_bgs[current_page]:
                bg = self.scene_bgs[current_page]
                if hasattr(bg, 'draw'):
                    bg.draw(drawSurf)
                else:
                    drawSurf.blit(bg, (0, 0))
            else:
                dim = pygame.Surface(list(map(int, RESOLUTION)))
                dim.set_alpha(150)
                dim.fill((0,0,0))
                drawSurf.blit(dim, (0,0))
            
            self.dialogue_box.draw(drawSurf)
            
    def handleEvent(self, event):
        if self.transitioning:
            return
            
        if self.in_dialogue:
            self.dialogue_box.handleEvent(event)
            if self.dialogue_box.is_finished:
                self.in_dialogue = False
            return
            
        if self.current_game():
            self.current_game().handleEvent(event)

    def update(self, seconds):
        if self.transitioning:
            self.transition_timer += seconds
            if self.transition_timer >= self.transition_time:
                self.end_transition()
                
        elif self.in_dialogue:
            self.dialogue_box.update(seconds)
            
            current_page = self.dialogue_box.current_page
            if current_page < len(self.scene_bgs) and self.scene_bgs[current_page]:
                bg = self.scene_bgs[current_page]
                if hasattr(bg, 'update'):
                    bg.update(seconds)
            
        else:
            if self.current_game():
                self.current_game().update(seconds)

    def start_transition(self, result):
        self.transitioning = True
        self.transition_timer = 0.0
        self.last_result = result
        
        if result == "lose":
            self.lives -= 1

    def end_transition(self):
        self.transitioning = False
        
        if self.lives <= 0:
            self.screen_fsm.loseGame()
            return

        current_id = self.flow_state.current_state.id
        
        if self.last_result == "win":
            if current_id == "snooze":
                self.flow_state.win_snooze()
                self.load_scene("pre_car")

            elif current_id == "car":
                self.flow_state.win_car()
                self.load_scene("pre_booger")

            elif current_id == "booger":
                self.flow_state.win_booger()
                self.load_scene("pre_match")

            elif current_id == "match":
                self.flow_state.win_match()
                self.load_scene("pre_run")

            elif current_id == "run":
                self.flow_state.win_run()
                self.screen_fsm.winGame()
                return
        else:
            self.flow_state.fail()
            
        if self.current_game():
            self.current_game().reset()

    def win_current_minigame(self):
        if not self.transitioning:
            self.start_transition("win")
    
    def lose_current_minigame(self):
        if not self.transitioning:
            self.start_transition("lose")

    # --- SCENE DIRECTOR ---
    def load_scene(self, scene_key):
        scene_data = SCENES.get(scene_key, [("Ready?", None)])
        
        texts = []
        self.scene_bgs = []
        
        for line_data in scene_data:
            if isinstance(line_data, tuple):
                text = line_data[0]
                bg_info = line_data[1] if len(line_data) > 1 else None
            else:
                text = line_data
                bg_info = None
                
            texts.append(text)
            
            if isinstance(bg_info, dict):
                filename = bg_info["file"]
                if filename not in self.bg_cache:
                    self.bg_cache[filename] = AnimatedSpriteBackground(
                        filename, 
                        bg_info.get("frames", 1), 
                        bg_info.get("fps", 10)
                    )
                self.scene_bgs.append(self.bg_cache[filename])
                
            elif isinstance(bg_info, str):
                if bg_info not in self.bg_cache:
                    try:
                        path = os.path.join("images", bg_info)
                        img = pygame.image.load(path).convert()
                        self.bg_cache[bg_info] = pygame.transform.scale(img, list(map(int, RESOLUTION)))
                    except Exception as e:
                        print(f"Error loading dialogue bg {bg_info}: {e}")
                        self.bg_cache[bg_info] = None
                self.scene_bgs.append(self.bg_cache[bg_info])
                
            else:
                self.scene_bgs.append(None)
                
        self.dialogue_box.reset(texts)
        self.in_dialogue = True