import random
import pygame as py
from fontTools.merge.util import current_time
from numpy.distutils.fcompiler import pg

from .. import  constants as c
from .. import  tool

def get_Sun_Value_Image(sun_value):
    """"for pack,must include ttf"""
    font = pg.font.Font(c.FONT_PATH,14)
    font.bold=True
    width=35
    msg_image=front.render(str(sun_value),True,c.NAVYBLUE,c.LIGHTYELLOW)
    msg_rect=msg_image.get_rect()
    msg_w=msg_rect.width

    image =pg.Surface((width,17))
    x=width-msg_w

    image.fill(c.LIGHTYELLOW)
    image.blit(msg_image,(x,0),(0,0,msg_rect.w,msg_rect.h))
    image.set_colorkey(c.black)
    return image

def getCardPool(data):
    card_pool={
        c.PLANT_CARD_INFO[c.PLANT_CARD_INFO[card_name]]:data[card_name]
        for card_name in data
    }
    return card_pool

class Card:
    def __init__(self,x:int,y:int,index:int,scale:float=0.5,
                 not_recommend=0):
        self.info=c.PLANT_CARD_INFO[index]
        self.loadFrame(self.info[c.CRAF_INDEX],scale)
        self.rect=self.orig_image.get_rect()
        self.rect.x=x
        self.rect.y=y
        #绘制植物阳光消耗大小
        font=pg.font.Font(c.FONT_PATH,12)
        self.sun_cost_img=font.render(
            str(self.info[c.SUN_INDEX]),True,c.black
        )
        self .sun_cost_img_rect=self.sun_cost_img.get_rect()
        sun_cost_img_x=32-self.sun_cost_img_rect.w
        self.orig_image.blit(
            self.sun_cost_img,
            (
                sun_cost_img_x,
                52,
                self.sun_cost_img_rect.w,
                self.sun_cost_img_rect.h,
            ),
        )
        self.index=index
        self.sun_cost=self.info[c.SUN_INDEX]
        self.frozen_time=self.info[c.FROZEN_TIME_INDEX]
        self.frozen_timer=-self.frozen_time
        self.refresh_timer=0
        self.select=True
        self.not_recommend=not_recommend
        if self.not_recommend:
            self.orig_image.set_alpha(128)
            self.image=pg.Surface((self.rect.w,self.rect.h))
            self.image.blit(
                self.orig_image,(0,0),(0,0,self.rect.w,self.rect.h)
            )
        else:
            self.image=self.orig_image
            self.image.set_alpha(255)
    def load_Frame(self,name,scale):
        frame=tool.GFX[name]
        rect=frame.get_rect()
        width,height=rect.w,rect.h

        self.orig_image=tool.get_frame(
            frame,0,0,width,height,c.black,scale
        )
        self.image=self.orig_image

    def check_MouseClick(self,mouse_pos):
            x,y=mouse_pos
            if(
                self.rect.x<=x<=self.rect.right
                and self.rect.y<=y<=self.rect.bottom
            ):
                return True
            return False

    def can_Click(self,sun_value,curent_time):
        if(
            self.sun_cost<=sun_value
            and(current_time-self.frozen_timer)>self.frozen_time

        ):
            return True
        return False

    def can_Select(self):
        return self.select
    def set_Select(self,can_select):
        self.select=can_select
        if can_select:
            if self.not_recommend % 2:
                self.orig_image.set_alpha(128)
                self.image=pg.Surface((self.rect.w,self.rect.h))
                self.image.blit(
                    self.orig_image,(0,0),(0,0,self.rect.w,self.rect.h)

                )
            else:
                self.image=self.orig_image
                self.image.set_alpha(255)
        else:
            self.orig_image.set_alpha(64)
            self.image=pg.Surface((self.rect.w,self.rect.h))
            self.image.blit(
                self.orig_image,(0,0),(0,0,self.rect.w,self.rect.h)
            )
    def set_Forzen_Time(self,current_time):
        self.frozen_timer=current_time
    def create_Show_Image(self,sun_value,curent_time):
        #有关是否满足冷却与阳光条件的图片模式
        time=current_time-self.frozen_timer
        if time<self.frozen_time: #to be ready time
            image=pg.Surface((self.rect.w,self.rect.h))
            frozen_image=self.orig_image
            frozen_image.set_alpha(128)
            frozen_height=(
                (self.frozen_time-time)/self.frozen_time
            )*self.rect.h

            image.blit(
                frozen_image,(0,0),(0,0,self.rect.w,frozen_height)
            )
            self.orig_image.set_alpha(192)
            image.blit(
                self.orig_image,
                (0,frozen_height),
                (0,frozen_height,self.rect.w,self.rect.h-frozen_height),
            )
        elif self.sun_cost>sun_value:
            image=pg.Surface((self.rect.w,self.rect.h))
            self.orig_image.set_alpha(192)
            image.blit(
                self.origimage,(0,0),(0,0,self.rect.w,self.rect.h)
            )
        elif self.sun_cost>sun_value:
            image=pg.Surface((self.rect.w,self.rect.h))
            chosen_image=self.orig_image
            chosen_image.set_alpha(128)

            image.blit(
                chosen_image,(0,0),(0,0,self.rect.w,self.rect.h)
            )
        else:
            image=self.orig_image
            image.set_alpha(255)
        return image

    def update(self,sun_value,curent_time):
        if(current_time-self.refresh_timer)>=250:
            self.image=self.create_Show_Image(sun_value,curent_time)
            self.refresh_timer=current_time
    def draw(self,surface):
        surface.blit(self.image,self.rect)


#plants menu
class MenuBar:
    def __init__(self,card_list,sun_value):
        self.loadFrame(c.MENUBAR_BACKGROUND)
        self.rect=self.image.get_rect()
        self.rect.x=0
        self.rect.y=0

        self.sun_value=sun_value
        self.card_offset_x=26
        self.setupCards(card_list)
        self.current_time=0

    def loadFrame(self,name):
        frame=tool.GFX[name]
        rect=frame.get_rect()
        frame_rect=(rect.x,rect.y,rect.w,rect.h)

        self.image=tool.get_image(tool.GFX[name],*frame_rect,c.WHITE,1)

    def update(self,current_time):
        self.current_time=current_time
        for card in self.card_list:
            card.update(self.sun_value,self.current_time)

    def createImage(self,x,y,num):
        if num==1:
            return
        img=self.image
        rect=self.image.get_rect()
        width=rect.w
        height=rect.h
        self.image=pg.Surface((width*num,height)).convert()
        self.rect=self.image.get_rect()
        self.rect.x=x
        self.rect.y=y
        for i in range(num):
            x=i*width
            self.image.blit(img,(x,0))
        self.image.set_colorkey(c.BLACK)

    def setupCards(self,card_list):
        self.card_list=[]
        x=self.card_offset_x
        y=8
        for index in card_list:
            x+=c.BAR_CARD_X_INTERNAL
            self.card_list.append(Card(x,y,index))

    def check_Card_Click(self,mouse_pos):
        result=None
        for card in self.card_list:
            if card.check_MouseClick(mouse_pos):
                if card.can_Click(self.sun_value,self.current_time):
                    result=(
                        c.PLANT_CARD_INFO[card.index][c.PLANT_NAME_INDEX],
                        card,
                    )
                else:
                    # 播出无法使用该卡片的警告音
                    c.SOUND_CANNOT_CHOOSE_WARNING.play()
                break
        return result
    def check_MenuBAR_Click(self,mouse_pos):
        x,y=mouse_pos
        if(
            self.rect.x<=x<=self.rect.right
            and self.rect.y<=y<=self.rect.bottom

        ):
            return True
        return False

    def decrease_Sunvalue(self,value):
        self.sun_value-=value
    def increase_Sunvalue(self,value):
        self.sun_value+=value
        if self.sun_value>9990:
            self.sun_value=9990

    def set_CardFrozenTime(self,plant_Name):
        for card in self.card_list:
            if c.PLANT_CARD_INFO[card.index][c.PLANT_NAME_INDEX]==plant_Name:
                cad.set_FrozenTime(self.current_time)
                break

    def draw_SunValue(self):
        self.value_image=get_Sun_Value_Image(self.sun_value)
        self.value_react=self.value_image.get_rect()
        self.value_react.x=21
        self.value_react.y=self.rect.bottom-24

        self.image.blit(self.value_image,self.value_react)

    def draw(self,surface):
        self.draw_SunValue()
        surface.blit(self.image,self.rect)
        for card in self.card_list:
            card.draw(surface)