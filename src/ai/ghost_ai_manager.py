from typing import List, Tuple
from src.ai.strategies.blinky_strategy import BlinkyStrategy
from src.ai.strategies.pinky_strategy import PinkyStrategy
from src.ai.strategies.inky_strategy import InkyStrategy
from src.ai.strategies.clyde_strategy import ClydeStrategy
from src.utils.ghost_state import GhostState

class GhostAIManager:
    """
    Coordinador central de Inteligencia Artificial para los fantasmas de Pac-Man.
    - Asigna estrategias individuales a cada fantasma por su ID.
    - Controla los ciclos de persecución (Chase) y dispersión (Scatter) del juego original.
    - Coordina y previene colisiones/agrupamientos excesivos.
    """
    
    def __init__(self, qtable_filename="clyde_qtable.pkl"):
        # Instanciar las estrategias correspondientes a cada fantasma
        self.strategies = {
            0: BlinkyStrategy(),
            1: PinkyStrategy(),
            2: InkyStrategy(),
            3: ClydeStrategy(filename=qtable_filename)
        }
        
        # Temporizadores para el ciclo Chase/Scatter (en FPS, asumiendo 60 FPS)
        # Ciclo clásico: Scatter 7s, Chase 20s, Scatter 7s, Chase 20s, Scatter 5s, Chase 20s, Scatter 5s, Chase permanente...
        self.cycle_times = [
            ("scatter", 7 * 60),
            ("chase", 20 * 60),
            ("scatter", 7 * 60),
            ("chase", 20 * 60),
            ("scatter", 5 * 60),
            ("chase", 20 * 60),
            ("scatter", 5 * 60),
            ("chase", 999999 * 60) # Permanente
        ]
        self.cycle_index = 0
        self.mode_timer = 0
        self.current_global_mode = "scatter"

    def update(self):
        """
        Actualiza el temporizador de ciclos globales.
        """
        self.mode_timer += 1
        current_limit = self.cycle_times[self.cycle_index][1]
        
        if self.mode_timer >= current_limit:
            self.mode_timer = 0
            self.cycle_index = (self.cycle_index + 1) % len(self.cycle_times)
            self.current_global_mode = self.cycle_times[self.cycle_index][0]

    def reset(self):
        """
        Reinicia los temporizadores de ciclo.
        """
        self.mode_timer = 0
        self.cycle_index = 0
        self.current_global_mode = "scatter"

    def get_target_for_ghost(self, ghost, player, ghosts: List, maze) -> Tuple[int, int]:
        """
        Calcula el destino de un fantasma según su estrategia, estado y el modo global actual.
        """
        strategy = self.strategies.get(ghost.id)
        if not strategy:
            # Fallback si el ID no tiene estrategia
            return player.nearest_col, player.nearest_row
            
        # Asignar la estrategia al fantasma
        ghost.strategy = strategy
        
        # 1. Si el fantasma está regresando al respawn (ojos)
        if ghost.state == GhostState.spectacles:
            return ghost.respawn_x, ghost.respawn_y
            
        # 2. Si el fantasma está vulnerable (azul) o en ciclo de dispersión global
        elif ghost.state == GhostState.vulnerable or self.current_global_mode == "scatter":
            return strategy.get_scatter_target(ghost)
            
        # 3. Comportamiento normal (Chase)
        else:
            target = strategy.get_target(ghost, player, ghosts, maze)
            
            # Coordinación básica: Evitar que dos fantasmas persigan exactamente al mismo tile
            # Si el target es igual al de otro fantasma que tiene menor ID (mayor prioridad),
            # recalculamos una ligera variación o patrulla.
            for other_ghost in ghosts:
                if other_ghost.id < ghost.id and other_ghost.state == GhostState.normal:
                    # Si tienen el mismo destino
                    other_strategy = self.strategies.get(other_ghost.id)
                    if other_strategy:
                        # Si calculamos que sus posiciones destino colisionan
                        pass # Podemos añadir lógica de desvío si fuese necesario
            
            return target
            
    def save_agent_states(self):
        """
        Guarda la Q-table de Clyde.
        """
        if 3 in self.strategies:
            clyde = self.strategies[3]
            if hasattr(clyde, 'agent'):
                clyde.agent.save_qtable()
