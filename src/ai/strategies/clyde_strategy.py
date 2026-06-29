from typing import Tuple, List
import random
from src.ai.strategies.base_strategy import GhostStrategy
from src.ai.q_learning import QLearningAgent
from src.utils.ghost_state import GhostState

class ClydeStrategy(GhostStrategy):
    """
    Estrategia de Clyde (naranja): Q-Learning Adaptativo.
    Aprende a alternar dinámicamente entre perseguir a Pac-Man, huir a su esquina,
    o patrullar aleatoriamente, dependiendo del estado actual del juego.
    """
    def __init__(self, filename="clyde_qtable.pkl"):
        self.agent = QLearningAgent(filename=filename)
        self.last_state = None
        self.last_action = None
        self.last_distance = None
        self.steps_count = 0
        
    def get_target(self, ghost, player, ghosts: List, maze) -> Tuple[int, int]:
        shape = ghost.path_finder.map_shape
        ghost_pos = (ghost.nearest_col, ghost.nearest_row)
        player_pos = (player.nearest_col, player.nearest_row)
        is_vuln = (ghost.state == GhostState.vulnerable)
        
        # Calcular estado actual
        current_state = self.agent.get_state(ghost_pos, player_pos, is_vuln, shape)
        current_dist = abs(ghost_pos[0] - player_pos[0]) + abs(ghost_pos[1] - player_pos[1])
        
        # 1. Calcular recompensa y entrenar si existe paso previo
        if self.last_state is not None and self.last_action is not None:
            reward = 0.1  # Recompensa base por supervivencia
            
            # Penalización por estar vulnerable
            if is_vuln:
                if self.last_action in [1, 2]: # Huir o patrullar es mejor
                    reward += 1.0
                else:
                    reward -= 1.0
            else:
                # Comportamiento normal
                if self.last_action == 0:  # Persecución
                    # Si se acercó a Pac-man, recompensa positiva
                    if self.last_distance is not None and current_dist < self.last_distance:
                        reward += 0.8
                    else:
                        reward -= 0.2
                elif self.last_action == 1:  # Dispersión (ir a su esquina)
                    # Si Pac-Man está cerca, alejarse es bueno
                    if self.last_distance is not None and self.last_distance <= 6:
                        if current_dist > self.last_distance:
                            reward += 1.2
                        else:
                            reward -= 0.5
                    else:
                        reward += 0.2
                elif self.last_action == 2:  # Patrullar
                    reward += 0.3
                    
            # Si Clyde fue comido (cambió a spectacles)
            if ghost.state == GhostState.spectacles:
                reward -= 15.0
            
            # Actualizar Q-Table
            self.agent.learn(self.last_state, self.last_action, reward, current_state)
            
            # Guardar Q-Table periódicamente
            self.steps_count += 1
            if self.steps_count % 100 == 0:
                self.agent.save_qtable()
                
        # 2. Elegir acción
        action = self.agent.choose_action(current_state, training=True)
        
        # Guardar para el próximo paso
        self.last_state = current_state
        self.last_action = action
        self.last_distance = current_dist
        
        # 3. Determinar target basado en acción elegida
        if action == 0:
            # Chase
            target_col, target_row = player.nearest_col, player.nearest_row
        elif action == 1:
            # Scatter (esquina inferior izquierda)
            target_col, target_row = 0, shape[0] - 1
        else:
            # Patrol (posición aleatoria)
            target_col, target_row = ghost.path_finder.get_random_allow_position()
            
        return self.get_nearest_walkable(target_col, target_row, ghost.path_finder)
        
    def get_scatter_target(self, ghost) -> Tuple[int, int]:
        # Esquina inferior izquierda
        rows = ghost.path_finder.map_shape[0]
        return self.get_nearest_walkable(0, rows - 1, ghost.path_finder)
