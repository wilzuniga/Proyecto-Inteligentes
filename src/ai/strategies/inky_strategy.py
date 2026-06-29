from typing import Tuple, List
from src.ai.strategies.base_strategy import GhostStrategy
from src.utils.action import Action

class InkyStrategy(GhostStrategy):
    """
    Estrategia de Inky (cyan): Emboscada Coordinada.
    Utiliza la posición de Blinky (rojo) y Pac-Man para establecer un punto de emboscada.
    Establece una posición objetivo duplicando el vector que va desde Blinky hasta 2 celdas por delante de Pac-Man.
    """
    
    def get_target(self, ghost, player, ghosts: List, maze) -> Tuple[int, int]:
        # Buscar a Blinky (ID 0)
        blinky = None
        for g in ghosts:
            if g.id == 0:
                blinky = g
                break
                
        # Obtener dirección de Pac-Man
        dir_x, dir_y = 0, 0
        if player.vel_x > 0:
            dir_x = 1
        elif player.vel_x < 0:
            dir_x = -1
        elif player.vel_y > 0:
            dir_y = 1
        elif player.vel_y < 0:
            dir_y = -1
        else:
            act = player.current_action
            if act == Action.RIGHT:
                dir_x = 1
            elif act == Action.LEFT:
                dir_x = -1
            elif act == Action.DOWN:
                dir_y = 1
            elif act == Action.UP:
                dir_y = -1
                
        # Celda intermedia: 2 celdas adelante de Pac-Man
        inter_col = player.nearest_col + dir_x * 2
        inter_row = player.nearest_row + dir_y * 2
        
        if blinky is not None:
            # Vector desde Blinky hasta la celda intermedia
            vec_x = inter_col - blinky.nearest_col
            vec_y = inter_row - blinky.nearest_row
            
            # Duplicar el vector
            target_col = blinky.nearest_col + 2 * vec_x
            target_row = blinky.nearest_row + 2 * vec_y
        else:
            # Fallback a Pinky modificada (2 celdas adelante de Pacman)
            target_col = inter_col
            target_row = inter_row
            
        return self.get_nearest_walkable(target_col, target_row, ghost.path_finder)
        
    def get_scatter_target(self, ghost) -> Tuple[int, int]:
        # Esquina inferior derecha
        rows = ghost.path_finder.map_shape[0]
        cols = ghost.path_finder.map_shape[1]
        return self.get_nearest_walkable(cols - 1, rows - 1, ghost.path_finder)
