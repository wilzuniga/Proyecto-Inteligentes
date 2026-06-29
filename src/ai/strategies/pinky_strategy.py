from typing import Tuple, List
from src.ai.strategies.base_strategy import GhostStrategy
from src.utils.action import Action

class PinkyStrategy(GhostStrategy):
    """
    Estrategia de Pinky (rosa): Predicción.
    Apunta a interceptar a Pac-Man situándose 4 celdas por delante de su dirección actual.
    """
    
    def get_target(self, ghost, player, ghosts: List, maze) -> Tuple[int, int]:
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
            # Si no se mueve por velocidad, usar su acción actual
            act = player.current_action
            if act == Action.RIGHT:
                dir_x = 1
            elif act == Action.LEFT:
                dir_x = -1
            elif act == Action.DOWN:
                dir_y = 1
            elif act == Action.UP:
                dir_y = -1
                
        # Calcular celda objetivo (4 celdas adelante)
        target_col = player.nearest_col + dir_x * 4
        target_row = player.nearest_row + dir_y * 4
        
        # En el Pac-Man original, la dirección UP también se desplazaba a la izquierda por un bug.
        # Aquí haremos una extrapolación lineal directa, que es más inteligente y predecible.
        return self.get_nearest_walkable(target_col, target_row, ghost.path_finder)
        
    def get_scatter_target(self, ghost) -> Tuple[int, int]:
        # Esquina superior izquierda
        return self.get_nearest_walkable(0, 0, ghost.path_finder)
