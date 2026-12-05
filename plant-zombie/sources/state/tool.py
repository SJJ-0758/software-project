import os
import json
from abc import abstractmethod
import  pandas as pg
from . import  constants as c

class State():
    def __init__(self):
        self.start_time=0.0
        self.current_time=0.0
        self.done=False
        self.next=None
        self.persist={}

    @abstractmethod
    def startup(self,current_time,persist):
        """abstract method for startup"""
    def cleanup(self):
        self.done=False
        return self.persist
    @abstractmethod
    def update(self, surface , keys, current_time):
        """abstract method for update"""

class Control():
    def __init__(self):
        self.screen=pg.display.get_surface()
        self.done= False
        self.clock=pg.time.Clock()
        self.fps = 60
        self.keys=pg.key.get_pressed()
        self.mouse_pos= None
        self.mouse_click=[False,False]
        self.current_time=0.0
        self.state_dict = {}
        self.state_name=None
        self.state=None
        self.game_info={c.CURRENT_TIME:0.0,
                        c.LEVEL_NUM:c.START_LEVEL_NUM}

    def setup_State(self,state_dict,start_state):
        self.state_dict= state_dict
        self.state_name= start_state
        self.state= self.state_dict[self.state_name]
        self.state.startup(self.current_time,self.game_info)

    def update(self):
        self.current_time=pg.time.get_ticks()
        if self.state.done:
            self.flip_state()
        self.state.update(self.screen,self.current_time,self.mouse_pos,self.mouse_click)
        self.mouse_pos= None
        self.mouse_click[0]=False
        self.mouse_click[1]=False
    def flip_state(self):
        previous,self.state_name=self.state_name,self.state.next
        persist=self.state.cleanup()
        self.state=self.state_dict[self.state_name]
        self.state.startup(self.current_time,persist)

    def filp_state(self):
        previous,self.state_name=self.state_name,self.state.next
        persist=self.state.cleanup()
        self.state=self.state_dict[self.state_name]
        self.state.startup(self.current_time,persist)
    def event_loop(self):
        for event in pg.event.get():
            if event.type==pg.QUIT:
                self.done=True
            elif event.type==pg.KEYDOWN:
                self.keys=pg.key.get_pressed()
            elif event.type== pg.KEYUP:
                self.keys=pg.key.get_pressed()
            elif event.type==pg.MOUSEBUTTONDOWN:
                self.mouse_pos=pg.mouse.get_pos()
                self.mouse_click[0], _, self.mouse_click[1]= pg.mouse.get_pos()
                print('mouse_pos=',self.mouse_pos,'mouse:',self.mouse_click)

    def main(self):
        while not self.done:
            self.event_loop()
            self.update()
            pg.display.update()
            self.clock.tick(self.fps)
        print('Game Over')
def get_image(sheet,x,y, width, height,colorkey=c.BLACK,scale=1):
    image=pg.Surface((width,height))
    rect= image.get_rect()

    image.blit(sheet,(0,0),(x,y,width,height))
    image.set_colorkey(colorkey)
    image=pg.transform.scale(image,
                             (int(rect.width*scale),
                              int(rect.height*scale)))
    return image
def load_image_frames(directory,image_name,colokey,accept):
    frames=[]
    tmp={}
    #image_name is "Peashooter", pic name is "Peashooter_1",get the index 1
    index_star





