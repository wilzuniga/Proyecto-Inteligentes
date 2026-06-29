from abc import ABC, abstractmethod
from typing import Tuple, List
import numpy as np

class GhostStrategy(ABC):
    """
    Clase base para las estrategias de comportamiento de los fantasmas.
    """
    
    @abstractmethod
    def get_target(self, ghost, player, ghosts: List, maze) -> Tuple[int, int]:
        """
        Retorna la coordenada de destino (col, row) para el fantasma en estado normal.
        """
        pass
        
    @abstractmethod
    def get_scatter_target(self, ghost) -> Tuple[int, int]:
        """
        Retorna la coordenada de destino (col, row) en modo huida o scatter.
        """
        pass

    def get_nearest_walkable(self, col: int, row: int, path_finder) -> Tuple[int, int]:
        """
        Encuentra la celda transitable (valor 0 en state_map) más cercana a la coordenada dada.
        """
        state_map = path_finder.state_map
        rows, cols = state_map.shape
        col = max(0, min(col, cols - 1))
        row = max(0, min(row, rows - 1))
        
        if state_map[row][col] == 0:
            return col, row
            
        walkable_coords = np.argwhere(state_map == 0)
        if len(walkable_coords) == 0:
            return col, row  # fallback
            
        min_dist = float('inf')
        best_tile = (col, row)
        for r, c in walkable_coords:
            dist = abs(c - col) + abs(r - row)
            if dist < min_dist:
                min_dist = dist
                best_tile = (int(c), int(r))
        return best_tile
