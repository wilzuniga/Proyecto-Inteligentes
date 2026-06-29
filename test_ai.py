import pygame as pg

pg.init()
from src.map import Map
from src.game import Game
from src.utils.game_mode import GameMode

GHOST_NAMES = {0: "Blinky", 1: "Pinky", 2: "Inky", 3: "Clyde"}

maze = Map('classic')
game = Game(maze=maze, screen=None, sounds_active=False, state_active=False, agent=None)
game.init_players_in_map()
game.game_mode = GameMode.normal

errors = []
for i in range(200):
    try:
        game.metrics.record_step()
        game.ai_manager.update()
        for ghost in game.ghosts:
            ghost.move(player=game.player)
        game.update_ghosts_position_in_map()
    except Exception as e:
        errors.append(f'Frame {i}: {e}')
        import traceback
        traceback.print_exc()
        break

if errors:
    print('ERRORS:')
    for err in errors:
        print(' ', err)
else:
    print('60 frames simulados correctamente!')
    print('Estado de los fantasmas:')
    for g in game.ghosts:
        name = GHOST_NAMES.get(g.id, 'Unknown')
        strat = type(g.strategy).__name__ if g.strategy else 'Sin estrategia'
        print(f'  Ghost {g.id} ({name}): pos=({g.nearest_col},{g.nearest_row}), estado={g.state.name}, estrategia={strat}')
    print()
    print('AI Manager modo global:', game.ai_manager.current_global_mode)

pg.quit()
