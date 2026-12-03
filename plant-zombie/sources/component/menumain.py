import random
import pygame as py
from fontTools.merge.util import current_time
from numpy.distutils.fcompiler import pg

from .. import  constants as c
from .. import  tool

PANEL_Y_START = 87
PANEL_X_START = 22
PANEL_Y_INTERNAL = 74
PANEL_X_INTERNAL = 53
CARD_LIST_NUM= 8

card_name_list=[c.CARD_SUNFLOWER,c.CARD_PEASHOOTER,c.CARD_SNOWPEASHOOTER,
                c.CARD_CHERRYBOMB,c.CARD_POTATOMINE,c.CARD_WALLNUT]
plant_name_list=[c.SUNFLOWER,c.PEASHOOTER,c.SNOWPEASHOOTER,
                 c.CHERRYBOMB,c.POTATOMINE,c.WALLNUT]
plant_sun_list=[50,100,175,150,25,50]
plant_frozen_time_list=[7500,7500,7500,4500,1500]
all_card_list=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]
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

class Card():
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
        self.rect.x=10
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

#关卡模式选植物的初始化界面
class Panel():
    def __init__(self,card_list,sun_value,background_type=c.BACKGROUND_DAY):
        self.loadImages(sun_value)
        self.selected_cards=[]
        self.selected_num=0
        self.background_type=background_type
        self.setupCards(card_list)
    def loadFrame(self,name):
        frame=tool.GFX[name]
        rect=frame.get_rect()
        frame_rect=(rect.x,rect.y,rect.w,rect.h)
        return tool.get_image(tool.GFX[name],*frame_rect,c.WHITE,1)

    def loadImages(self,sun_value):
        self.menu_image=self.loadFrame(c.MENUBAR_BACKGROUND)
        self.menu_rect=self.menu_image.get_rect()
        self.menu_rect.x=0
        self.menu_rect.y=0

        self.panel_image=self.loadFrame(c.MENUBAR_BACKGROUND)
        self.panel_rect=self.panel_image.get_rect()
        self.panel_rect.x=0
        self.panel_rect.y=0
        self_rect.y=PANEL_Y_START

        self.value_image=get_Sun_Value_Image(sun_value)
        self.value_react=self.value_image.get_rect()
        self.value_react.x=21
        self.value_react.y=self.menu_rect.bottom-24

        self.button_image=self.loadFrame(c.START_BUTTON)
        self.button_rect=self.button_image.get_rect()
        self.button_rect.x=155
        self.button_rect.y=547
    def setupCards(self,card_list):
        self.card_list=[]
        x=PANEL_X_START-PANEL_X_INTERNAL
        y=PANEL_Y_START+43-PANEL_Y_INTERNAL
        for i,index in enumerate(card_list):
            if i%8==0:
                x=PANEL_X_START-PANEL_X_INTERNAL
                y=PANEL_Y_START+43-PANEL_Y_INTERNAL
            x+=PANEL_X_INTERNAL
            self.card_list.append(Card(x,y,index,0.75))
    def check_Card_Click(self,mouse_pos):
        delete_card=None
        for card in self.selected_cards:
            if delete_card:
                card.rect.x-=55
            elif card.check_MouseClick(mouse_pos):
                self.delete_Card(card.name_index)
                delete_card=card

        if delete_card:
            self.selected_cards.remove(delete_card)
            self.selected_num-=1
        if self.selected_num==CARD_LIST_NUM:
            return
        for card in self.card_list:
            if card.check_MouseClick(mouse_pos):
                if card.can_Select():
                    self.add_Card(card)
                break
        def add_Card(self,card):
            card.set_Select(False)
            y=8
            x=78+self.selected_num*55
            self.selected_cards.append(Card(x,y,card.name_index))
            self.selected_num+=1
        def delete_Card(self,index):
            self.card_list[index].set_Select(True)
        def check_StartButtonClick(self,mouse_pos):
            if self.selected_num<CARD_LIST_NUM:
                return False
            x,y=mouse_pos
            if(x>=self.button_rect.x and x<self.button_rect.right and
               y>=self.button_rect.bottom and y<self.button_rect.bottom):
                return True
            return False

        def get_SelectCards(self):
            card_index_list=[]
            for card in self.selected_cards:
                card_index_list.append(card.name_index)
            return card_index_list

        def draw(self,surface):
            self.menu_image.blit(self.value_image,self.value_rect)
            surface.blit(self.menu_image,self.menu_rect)
            surface.blit(self.panel_image,self.panel_rect)
            for card in self.selected_cards:
                card.draw(surface)
            if self.selected_num==CARD_LIST_NUM:
                surface.blit(self.button_image,self.button_rect)

class MoveCard():
    def __init__(self,x,y,card_name,plant_name,sacle=0.70):
        self.loadFrame(card_name,sacle)
        self.rect=self.orig_image.get_rect()
        self.rect.x=x
        self.rect.y=y
        self.rect.w=1
        self.image=self.create_ShowImage()

        self.card_name=card_name
        self.plant_name=plant_name
        self.move_time=0
        self.select=True
    def loadFrame(self,name,sacle):
        frame=tool.GFX[name]
        rect=frame.get_rect()
        width,height=rect.w,rect.h

        self.orig_image=tool.get_image(frame,width,height,c.BLACK,sacle)
        self.orig_react=self.orig_image.get_rect()
        self.image=self.orig_image

    def check_MouseClick(self,mouse_pos):
        x,y=mouse_pos
        if(x>=self.rect.x and x<self.rect.right and
        y>=self.rect and y<self.rect.bottom):
            return True
        return False

    def create_ShowImage(self):
        """create a part card image when card appears from left"""
        if self.rect.w<self.orig_react.w:#create a part card image
            image=pg.Surface([self.rect.w,self.rect.h])
            image.blit(self.orig_image,(0,0),(0,0,self.rect.w,self.rect.h))
            self.rect+=1
        else:
            image=self.orig_image
        return image

    def updete(self,left_x,current_time):
        if self.move_time==0:
            self.move_time=current_time
        elif(current_time-self.move_time)>=c.CARD_MOVE_TIME:
            if self.rect.x>left_x:
                self.rect.x-=1
                self.image=self.create_ShowImage()
            self.move_time+=c.CARD_MOVE_TIME
    def draw(self,surface):
        surface.blit(self.image,self.rect)

class MoveBar():
    def __init__(self,card_grocery):
        self.loadFrame(c.MOVEBAR_BACKGROUND)
        self.reat=self.image.get_rect()
        self.rect.x=90
        self.reat.y=0

        self.card_start_x= self.reat.x + 8
        self.card_end_x= self.reat.right -5
        self.card_grocery=card_grocery
        self.card_list=[]
        self.create_timer=-c.MOVEBAR_CARD_FRESH_TIME
    def loadFrame(self,name):
        frame=tool.GFX[name]
        rect=frame.get_rect()
        frame_rect=(rect.x,rect.y,rect.w,rect.h)

        self.image = tool.get_image(tool.GFX[name],*frame_rect,c.WHITE,1)
    def createCard(self):
        if len(self.card_list)>0 and self.card_list[-1].rect.right > self.card_end_x:
            return False
        x= self.card_end_x
        y=6
        index=random.randint(0,len(self.card_grocery)-1)
        card_index=self.card_grocery[index]
        card_name= plant_name_list[card_index]
        self.card_list.append(MoveCard(x,y,card_name,plant_name))
        return True

    def update(self,current_time):
        self.current_time=current_time
        left_x=self.card_start_x
        for card in self.card_list:
            card.update(left_x,self.current_time)
            left_x+=card.rect.right +1
        if(self.current_time-self.create_timer)>c.MOVEBAR_FRESH_TIME:
            if self.createCard():
                self.create_timer=self.current_time

    def check_CardClick(self,mouse_pos):
        result = None
        for index,card in enumerate(self.card_list):
            if card.check_MouseClick(mouse_pos):
                result=(card.plant_name,card)
                break
        return result

    def check_MenuBarClick(self,mouse_pos):
        x,y=mouse_pos
        if(x>=self.reat.x and x<self.reat.right and
        y>=self.reat.y and y<self.reat.bottom):
            return True
        return False

    def deleteCard(self,card):
        self.card_list.remove(card)
    def draw(self,surface):
        suface.blit(self.image,self.reat)
        for card in self.card_list:
            card.draw(surface)

