__author__ = 'marble_xu'

import pygame as pg
from .. import tool
from .. import constants as c

class Screen(tool.State):
    def __init__(self):
        tool.State.__init__(self)
        self.end_time = 3000

    def startup(self, current_time, persist):
        self.start_time = current_time
        self.next = c.LEVEL
        self.persist = persist
        self.game_info = persist
        name = self.getImageName()
        self.setupImage(name)
        self.next = self.set_next_state()
    
    def getImageName(self):
        pass

    def set_next_state(self):
        pass

    def setupImage(self, name):
        bg = tool.GFX[c.BACKGROUND_NAME][0]
        self.image = pg.Surface(c.SCREEN_SIZE)
        self.image.blit(bg, (0, 0))
        overlay = pg.Surface(c.SCREEN_SIZE, pg.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        self.image.blit(overlay, (0, 0))
        self.rect = self.image.get_rect()
        self.rect.x = 0
        self.rect.y = 0

        if name == c.GAME_VICTORY_IMAGE:
            text = 'You Win!'
            color = (255, 230, 80)
        else:
            text = 'Game Over'
            color = (255, 80, 80)

        font = pg.font.Font(None, 80)
        text_image = font.render(text, True, color)
        text_rect = text_image.get_rect(center=self.rect.center)
        self.image.blit(text_image, text_rect)

    def update(self, surface, current_time, mouse_pos, mouse_click):
        if(current_time - self.start_time) < self.end_time:
            surface.fill(c.WHITE)
            surface.blit(self.image, self.rect)
        else:
            self.done = True

class GameVictoryScreen(Screen):
    def __init__(self):
        Screen.__init__(self)
    
    def getImageName(self):
        return c.GAME_VICTORY_IMAGE
    
    def set_next_state(self):
        return c.LEVEL

class GameLoseScreen(Screen):
    def __init__(self):
        Screen.__init__(self)
    
    def getImageName(self):
        return c.GAME_LOOSE_IMAGE
    
    def set_next_state(self):
        return c.MAIN_MENU
