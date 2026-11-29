#from . import tool
#form . import constants as c
#from .state import mainmenu,screen,level
def main():
    game=tool.Control()
    state_dict={c.MAIN_MENU:mainmenu.Menu(),
                c.GAME_VICTORY:screen.GameVictoryScreen(),
                c.GAME_OVER:screen.GameOverScreen(),
                c.LEVEL:level.Level()
    }
    game.set_state(state_dict,c.MAIN_MENU)
    game.main()