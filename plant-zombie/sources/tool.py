__author__ = 'marble_xu'

import os
import json
from abc import abstractmethod
import pygame as pg
from . import constants as c

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESOURCE_DIR = os.path.join(BASE_DIR, 'resource')
GRAPHIC_DIR = os.path.join(RESOURCE_DIR, 'graphic')
CARD_DIR = os.path.join(RESOURCE_DIR, 'Plant_cards')
MUSIC_DIR = os.path.join(RESOURCE_DIR, 'musics')
DATA_DIR = os.path.join(BASE_DIR, 'sources', 'data')

MENU_BGM_FILE = 'gmindemen-plants-vs-zombiesmp3-465999.mp3'
GAME_BGM_FILE = 'el_roxit0-watery-graves-181198.mp3'
BGM_FILE = MENU_BGM_FILE
BGM_FILES = {
    'menu': MENU_BGM_FILE,
    'game': GAME_BGM_FILE,
}
SOUND_FILES = {
    'planted': ('planted.mp3', 0.8),
    'game_victory': ('植物大战僵尸之植物胜利音效win-.mp3', 0.9),
}
_sounds = {}
_audio_mixer_ready = False
_audio_initialized = False
_current_bgm = None

class State():
    def __init__(self):
        self.start_time = 0.0
        self.current_time = 0.0
        self.done = False
        self.next = None
        self.persist = {}
    
    @abstractmethod
    def startup(self, current_time, persist):
        '''abstract method'''

    def cleanup(self):
        self.done = False
        return self.persist
    
    @abstractmethod
    def update(self, surface, keys, current_time):
        '''abstract method'''

class Control():
    def __init__(self):
        self.screen = pg.display.get_surface()
        self.done = False
        self.clock = pg.time.Clock()
        self.fps = 60
        self.keys = pg.key.get_pressed()
        self.mouse_pos = None
        self.mouse_click = [False, False]  # value:[left mouse click, right mouse click]
        self.current_time = 0.0
        self.state_dict = {}
        self.state_name = None
        self.state = None
        self.game_info = {c.CURRENT_TIME:0.0,
                          c.LEVEL_NUM:c.START_LEVEL_NUM}
 
    def setup_states(self, state_dict, start_state):
        self.state_dict = state_dict
        self.state_name = start_state
        self.state = self.state_dict[self.state_name]
        self.state.startup(self.current_time, self.game_info)

    def update(self):
        self.current_time = pg.time.get_ticks()
        if self.state.done:
            self.flip_state()
        self.state.update(self.screen, self.current_time, self.mouse_pos, self.mouse_click)
        self.mouse_pos = None
        self.mouse_click[0] = False
        self.mouse_click[1] = False

    def flip_state(self):
        previous, self.state_name = self.state_name, self.state.next
        persist = self.state.cleanup()
        self.state = self.state_dict[self.state_name]
        self.state.startup(self.current_time, persist)

    def event_loop(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.done = True
            elif event.type == pg.KEYDOWN:
                self.keys = pg.key.get_pressed()
            elif event.type == pg.KEYUP:
                self.keys = pg.key.get_pressed()
            elif event.type == pg.MOUSEBUTTONDOWN:
                self.mouse_pos = pg.mouse.get_pos()
                self.mouse_click[0], _, self.mouse_click[1] = pg.mouse.get_pressed()
                print('pos:', self.mouse_pos, ' mouse:', self.mouse_click)

    def main(self):
        while not self.done:
            self.event_loop()
            self.update()
            pg.display.update()
            self.clock.tick(self.fps)
        print('game over')

def init_audio():
    global _audio_mixer_ready, _audio_initialized
    if _audio_initialized:
        return
    _audio_initialized = True
    try:
        if not pg.mixer.get_init():
            pg.mixer.init()
        _audio_mixer_ready = True
    except Exception as exc:
        print('Audio disabled:', exc)
        return

    play_bgm('menu')

    for key, (file_name, volume) in SOUND_FILES.items():
        file_path = os.path.join(MUSIC_DIR, file_name)
        try:
            if os.path.isfile(file_path):
                sound = pg.mixer.Sound(file_path)
                sound.set_volume(volume)
                _sounds[key] = sound
        except Exception as exc:
            print('Sound disabled (%s): %s' % (key, exc))

def play_bgm(name):
    global _current_bgm
    if not _audio_mixer_ready:
        return
    if _current_bgm == name and pg.mixer.music.get_busy():
        return
    file_name = BGM_FILES.get(name)
    if not file_name:
        return
    bgm_path = os.path.join(MUSIC_DIR, file_name)
    try:
        if os.path.isfile(bgm_path):
            pg.mixer.music.load(bgm_path)
            pg.mixer.music.set_volume(0.4)
            pg.mixer.music.play(-1)
            _current_bgm = name
    except Exception as exc:
        _current_bgm = None
        print('BGM disabled (%s): %s' % (name, exc))

def play_sound(name):
    if not _audio_mixer_ready:
        return
    sound = _sounds.get(name)
    if sound:
        sound.play()

def get_image(sheet, x, y, width, height, colorkey=c.BLACK, scale=1):
        image = pg.Surface([width, height])
        rect = image.get_rect()

        image.blit(sheet, (0, 0), (x, y, width, height))
        image.set_colorkey(colorkey)
        image = pg.transform.scale(image,
                                   (int(rect.width*scale),
                                    int(rect.height*scale)))
        return image

def load_alpha_image(file_path):
    return pg.image.load(file_path).convert_alpha()

def load_single_image(file_path, colorkey=c.BLACK, use_colorkey=True):
    img = pg.image.load(file_path)
    if img.get_alpha():
        img = img.convert_alpha()
    else:
        img = img.convert()
        if use_colorkey:
            img.set_colorkey(colorkey)
    return img

def load_image_frames(directory, image_name, colorkey=c.BLACK, accept=('.png', '.jpg', '.bmp', '.gif'), use_colorkey=True):
    frame_list = []
    tmp = {}
    prefix = image_name + '_'
    for pic in os.listdir(directory):
        name, ext = os.path.splitext(pic)
        if ext.lower() not in accept:
            continue
        if name == image_name:
            index = 0
        elif name.startswith(prefix) and name[len(prefix):].isdigit():
            index = int(name[len(prefix):])
        else:
            continue
        tmp[index] = load_single_image(os.path.join(directory, pic), colorkey, use_colorkey)

    for i in sorted(tmp.keys()):
        frame_list.append(tmp[i])
    return frame_list

MENUBAR_CUT_X = 406
MENUBAR_BORDER_X = 511
PANEL_HEADER_H = 35
PANEL_ROW_Y = 43
PANEL_CELL_W = 46
PANEL_CELL_H = 66
PANEL_CELL_X0 = 24
PANEL_CELL_STEP = 74
PANEL_FOOTER_SRC_Y = 440
PANEL_FOOTER_DST_Y = PANEL_ROW_Y + PANEL_CELL_H
PANEL_BUTTON_SRC_Y = 460
PANEL_BUTTON_REL_Y = PANEL_FOOTER_DST_Y + (PANEL_BUTTON_SRC_Y - PANEL_FOOTER_SRC_Y)

def make_boom_image():
    image = pg.Surface((100, 100), pg.SRCALPHA)
    pg.draw.circle(image, (255, 120, 0, 230), (50, 50), 45)
    pg.draw.circle(image, (255, 230, 80, 255), (50, 50), 28)
    return image.convert_alpha()

def make_six_slot_menu_bar(image):
    width, height = image.get_size()
    border_width = width - MENUBAR_BORDER_X
    new_width = MENUBAR_CUT_X + border_width
    bar = pg.Surface((new_width, height), pg.SRCALPHA).convert_alpha()
    bar.blit(image, (0, 0), (0, 0, MENUBAR_CUT_X, height))
    bar.blit(image, (MENUBAR_CUT_X, 0), (MENUBAR_BORDER_X, 0, border_width, height))
    return bar

def make_six_slot_panel(image):
    width, height = image.get_size()
    footer_height = height - PANEL_FOOTER_SRC_Y
    panel_height = PANEL_FOOTER_DST_Y + footer_height
    panel = pg.Surface((width, panel_height), pg.SRCALPHA).convert_alpha()
    panel.fill((76, 32, 12, 255))
    panel.blit(image, (0, 0), (0, 0, width, PANEL_HEADER_H))
    cell = image.subsurface((PANEL_CELL_X0, PANEL_ROW_Y, PANEL_CELL_W, PANEL_CELL_H))
    for i in range(6):
        panel.blit(cell, (PANEL_CELL_X0 + i * PANEL_CELL_STEP, PANEL_ROW_Y))
    panel.blit(image, (0, PANEL_FOOTER_DST_Y),
               (0, PANEL_FOOTER_SRC_Y, width, footer_height))
    return panel

def load_all_gfx():
    graphics = {}
    graphics['Background'] = load_image_frames(
        os.path.join(GRAPHIC_DIR, 'scene'), 'Background', c.BLACK, use_colorkey=False)

    plant_dir = os.path.join(GRAPHIC_DIR, 'plant')
    frame_specs = [
        (os.path.join(plant_dir, 'Sun'), 'Sun'),
        (os.path.join(plant_dir, 'Bean_normal'), 'Peashooter'),
        (os.path.join(plant_dir, 'Pea_ice'), 'SnowPea'),
        (os.path.join(plant_dir, 'Sunflower'), 'SunFlower'),
        (os.path.join(plant_dir, 'CherryBomb'), 'CherryBomb'),
        (os.path.join(plant_dir, 'Wallnut', 'new'), 'WallNut'),
        (os.path.join(plant_dir, 'Wallnut', 'CrackWallNut'), 'WallNut_cracked1'),
        (os.path.join(plant_dir, 'Wallnut', 'CrackHardWallNutA'), 'WallNut_cracked2'),
        (os.path.join(plant_dir, 'potatomine', 'PotatoMine'), 'PotatoMine'),
        (os.path.join(plant_dir, 'potatomine', 'PotatoMineSmall'), 'PotatoMineInit'),
        (os.path.join(plant_dir, 'potatomine', 'potatoMineExplode'), 'PotatoMineExplode'),
    ]
    for directory, key in frame_specs:
        if os.path.isdir(directory):
            frames = load_image_frames(directory, key)
            if frames:
                graphics[key] = frames

    bullet_dir = os.path.join(GRAPHIC_DIR, 'bullets')
    graphics['PeaNormal'] = [load_single_image(os.path.join(bullet_dir, 'normalBean', 'img.png'))]
    graphics['PeaNormalExplode'] = [load_single_image(os.path.join(bullet_dir, 'normalBeanExplode', 'img.png'))]
    ice_bullet = load_image_frames(os.path.join(bullet_dir, 'pea_ice'), 'PeaIce')
    if ice_bullet:
        graphics['PeaIce'] = ice_bullet

    cherry_dir = os.path.join(bullet_dir, 'cherry')
    if os.path.isdir(cherry_dir):
        cherry_files = []
        for file_name in os.listdir(cherry_dir):
            stem, ext = os.path.splitext(file_name)
            if ext.lower() in ('.png', '.jpg', '.bmp', '.gif'):
                cherry_files.append((stem, file_name))
        cherry_files.sort()
        for _, file_name in cherry_files:
            frame = pg.image.load(os.path.join(cherry_dir, file_name)).convert_alpha()
            graphics[c.CHERRY_BOOM_IMAGE] = [frame]
            break

    zombie_dir = os.path.join(GRAPHIC_DIR, 'zombie')
    zombie_specs = [
        (os.path.join(zombie_dir, 'Normal_zombie', 'Zombie'), 'Zombie'),
        (os.path.join(zombie_dir, 'Normal_zombie', 'ZombieAttack'), 'ZombieAttack'),
        (os.path.join(zombie_dir, 'Normal_zombie', 'ZombieBody'), 'ZombieLostHead'),
        (os.path.join(zombie_dir, 'Normal_zombie', 'ZombieBodyContinueAttack'), 'ZombieLostHeadAttack'),
        (os.path.join(zombie_dir, 'Normal_zombie', 'ZombieDead'), 'ZombieDie'),
        (os.path.join(zombie_dir, 'Normal_zombie', 'ZombieHead'), 'ZombieHead'),
        (os.path.join(zombie_dir, 'ConeheadZombie', 'ConeheadZombie'), 'ConeheadZombie'),
        (os.path.join(zombie_dir, 'ConeheadZombie', 'ConeheadZombieAttack'), 'ConeheadZombieAttack'),
        (os.path.join(zombie_dir, 'BucketheadZombie', 'BucketheadZombie'), 'BucketheadZombie'),
        (os.path.join(zombie_dir, 'BucketheadZombie', 'BucketheadZombieAttack'), 'BucketheadZombieAttack'),
        (os.path.join(zombie_dir, 'FlagZombie', 'FalgZombie'), 'FlagZombie'),
        (os.path.join(zombie_dir, 'FlagZombie', 'FlagZombieAttack'), 'FlagZombieAttack'),
        (os.path.join(zombie_dir, 'FlagZombie', 'FlagZombieBody'), 'FlagZombieLostHead'),
        (os.path.join(zombie_dir, 'FlagZombie', 'FlagZombieLostHeadAttack'), 'FlagZombieLostHeadAttack'),
    ]
    for directory, key in zombie_specs:
        if os.path.isdir(directory):
            frames = load_image_frames(directory, key, c.WHITE)
            if frames:
                graphics[key] = frames

    icon_dir = os.path.join(GRAPHIC_DIR, 'icons')
    icon_specs = [
        ('MainMenu', 'initscene.png'),
        ('Adventure_0', 'Adventure_0.png'),
        ('Adventure_1', 'Adventure_1.png'),
        ('ChooserBackground', 'zhiwulan.png'),
        ('MoveBackground', 'zhiwulan.png'),
        ('PanelBackground', 'selections.png'),
        ('StartButton', 'starting.png'),
        ('car', 'xiaotuicar.png'),
    ]
    for key, file_name in icon_specs:
        file_path = os.path.join(icon_dir, file_name)
        if os.path.isfile(file_path):
            graphics[key] = load_single_image(file_path, c.WHITE)

    alpha_icon_specs = [
        (c.SHOVEL_IMAGE, '铲子.png'),
        (c.SHOVEL_SLOT_IMAGE, '铲子槽.png'),
        (c.FLAG_METER_EMPTY, 'FlagMeterEmpty.png'),
        (c.FLAG_METER_FULL, 'FlagMeterFull.png'),
        (c.FLAG_METER_LABEL, 'FlagMeterLevelProgress.png'),
        (c.FLAG_METER_HEAD, 'FlagMeterParts1.png'),
        (c.LARGE_WAVE_IMAGE, '大波僵尸.png'),
    ]
    for key, file_name in alpha_icon_specs:
        file_path = os.path.join(icon_dir, file_name)
        if os.path.isfile(file_path):
            graphics[key] = load_alpha_image(file_path)

    for key in ('ChooserBackground', 'MoveBackground'):
        if key in graphics:
            graphics[key] = make_six_slot_menu_bar(graphics[key])
    if 'PanelBackground' in graphics:
        graphics['PanelBackground'] = make_six_slot_panel(graphics['PanelBackground'])

    if os.path.isdir(CARD_DIR):
        for file_name in os.listdir(CARD_DIR):
            stem, ext = os.path.splitext(file_name)
            if ext.lower() in ('.png', '.jpg', '.bmp', '.gif'):
                graphics[stem] = load_single_image(os.path.join(CARD_DIR, file_name), c.WHITE)

    graphics.setdefault(c.CHERRY_BOOM_IMAGE, make_boom_image())
    graphics['BoomDie'] = graphics['ZombieDie']

    return graphics

def load_image_rect(file_name):
    file_path = os.path.join(DATA_DIR, 'pandzclass', file_name)
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def loadZombieImageRect():
    data = load_image_rect('zombie.json')
    return data[c.ZOMBIE_IMAGE_RECT]

def loadPlantImageRect():
    data = load_image_rect('plant.json')
    return data[c.PLANT_IMAGE_RECT]

pg.init()
pg.display.set_caption(c.ORIGINAL_CAPTION)
SCREEN = pg.display.set_mode(c.SCREEN_SIZE)

GFX = load_all_gfx()
ZOMBIE_RECT = loadZombieImageRect()
PLANT_RECT = loadPlantImageRect()
