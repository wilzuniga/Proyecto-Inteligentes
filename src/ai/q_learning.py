import numpy as np
import pickle
import os
from typing import Tuple

class QLearningAgent:
    """
    Agente de Q-Learning Tabular para la toma de decisiones de Clyde.
    Aprende a elegir entre:
    0: Persecución (ir directo a Pac-Man)
    1: Dispersión (ir a su esquina inferior izquierda)
    2: Patrulla (ir a una posición aleatoria)
    """
    def __init__(self, alpha=0.2, gamma=0.9, epsilon=0.1, filename="clyde_qtable.pkl"):
        self.alpha = alpha      # Tasa de aprendizaje
        self.gamma = gamma      # Factor de descuento
        self.epsilon = epsilon  # Probabilidad de exploración
        self.filename = filename
        
        # Acciones: 0 = Chase, 1 = Scatter, 2 = Random Patrol
        self.num_actions = 3
        
        # Q-Table vacía
        self.q_table = {}
        
        self.load_qtable()

    def get_state(self, ghost_pos: Tuple[int, int], player_pos: Tuple[int, int], is_vulnerable: bool, maze_shape: Tuple[int, int]) -> Tuple:
        """
        Discretiza el estado del juego para Clyde.
        El estado consta de:
        - Distancia a Pac-Man (0: Cerca <= 4, 1: Media 5-8, 2: Lejos > 8)
        - Estado del fantasma (0: Normal, 1: Vulnerable)
        - Zona de Clyde en el mapa (0: Sup-Izq, 1: Sup-Der, 2: Inf-Izq, 3: Inf-Der)
        """
        gc, gr = ghost_pos
        pc, pr = player_pos
        rows, cols = maze_shape
        
        # 1. Distancia de Manhattan
        dist = abs(gc - pc) + abs(gr - pr)
        if dist <= 4:
            dist_state = 0
        elif dist <= 8:
            dist_state = 1
        else:
            dist_state = 2
            
        # 2. Vulnerabilidad
        vuln_state = 1 if is_vulnerable else 0
        
        # 3. Zona en el mapa (4 cuadrantes)
        half_r = rows // 2
        half_c = cols // 2
        
        if gr < half_r:
            zone_state = 0 if gc < half_c else 1
        else:
            zone_state = 2 if gc < half_c else 3
            
        return (dist_state, vuln_state, zone_state)

    def get_q_values(self, state: Tuple) -> np.ndarray:
        if state not in self.q_table:
            self.q_table[state] = np.zeros(self.num_actions)
        return self.q_table[state]

    def choose_action(self, state: Tuple, training=True) -> int:
        """
        Elige acción usando política epsilon-greedy.
        """
        if training and np.random.rand() < self.epsilon:
            return np.random.randint(self.num_actions)
            
        q_vals = self.get_q_values(state)
        # argmax con selección aleatoria en caso de empates
        return int(np.random.choice(np.flatnonzero(q_vals == q_vals.max())))

    def learn(self, state: Tuple, action: int, reward: float, next_state: Tuple):
        """
        Actualiza los Q-values con la ecuación de Bellman.
        """
        q_predict = self.get_q_values(state)[action]
        q_target = reward + self.gamma * np.max(self.get_q_values(next_state))
        
        # Actualización de Q-value
        self.q_table[state][action] += self.alpha * (q_target - q_predict)

    def save_qtable(self):
        try:
            with open(self.filename, 'wb') as f:
                pickle.dump(self.q_table, f)
        except Exception as e:
            print(f"Error al guardar Q-Table: {e}")

    def load_qtable(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'rb') as f:
                    self.q_table = pickle.load(f)
            except Exception as e:
                print(f"Error al cargar Q-Table: {e}. Iniciando una nueva.")
                self.q_table = {}
