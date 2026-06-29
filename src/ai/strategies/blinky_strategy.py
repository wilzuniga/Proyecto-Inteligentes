from typing import Tuple, List
from src.ai.strategies.base_strategy import GhostStrategy

class BlinkyStrategy(GhostStrategy):
    """
    Estrategia de Blinky (rojo): Persecución directa.
    Persigue a Pac-Man directamente hacia su celda actual.
    Tiene comportamiento 'Cruise Elroy': aumenta velocidad cuando quedan pocas galletas.
    """
    
    def get_target(self, ghost, player, ghosts: List, maze) -> Tuple[int, int]:
        # Cruise Elroy: Modifica la velocidad del fantasma si quedan pocas galletas
        total_pellets = maze.get_number_of_pellets()
        # Si quedan menos de 20 galletas, aumenta velocidad a 3 (normal es 2)
        if total_pellets < 20:
            ghost.speed = 3
        else:
            ghost.speed = 2
            
        target_col, target_row = player.nearest_col, player.nearest_row
        return self.get_nearest_walkable(target_col, target_row, ghost.path_finder)
        
    def get_scatter_target(self, ghost) -> Tuple[int, int]:
        # Esquina superior derecha
        cols = ghost.path_finder.map_shape[1]
        return self.get_nearest_walkable(cols - 1, 0, ghost.path_finder)
