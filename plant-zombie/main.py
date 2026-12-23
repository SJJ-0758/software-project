import pygame as pg
from sources import tool
from sources.main import main

if __name__ == '__main__':
    tool.init_audio()
    main()
    pg.quit()
