import sys
import os
import argparse
import pygame as pg
import numpy as np

# Añadir directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.controller import Controller
from src.env.agent import Agent
from src.utils.action import Action
from src.utils.functions import get_neighbors

class HeuristicPacmanAgent(Agent):
    """
    Un agente heurístico simple para controlar a Pac-Man en el modo automático.
    - Si un fantasma está cerca, huye en la dirección opuesta.
    - De lo contrario, busca la galleta (pellet) más cercana y se dirige hacia ella.
    """
    name = "heuristic_pacman"
    
    def act(self, player_pos, player_pixel_pos, matrix, ghost_positions, screen, player_action):
        pc, pr = player_pos
        rows, cols = matrix.shape
        
        # 1. Detectar si hay fantasmas peligrosos cerca (distancia <= 4)
        close_ghosts = []
        for gc, gr in ghost_positions:
            dist = abs(gc - pc) + abs(gr - pr)
            if dist <= 4:
                close_ghosts.append((gc, gr))
                
        # Acciones válidas (no ir contra paredes)
        valid_actions = []
        # En la matriz de estado: 0 = vacío/galleta, -1 = fantasma/muro
        # Para verificar si un movimiento es válido, miramos los vecinos en el mapa
        # O podemos usar una simplificación: si la celda no es una pared.
        # En la matriz de estado del juego, las paredes tienen valores >= 16 en map_matrix,
        # pero en state_matrix de Map (que se pasa en `matrix` aquí):
        # 0 = vacío, 1 = galleta, 15 = power pellet, -1 = fantasma, 1000 = pared/obstáculo.
        # Vamos a comprobar las celdas adyacentes:
        
        directions = {
            Action.LEFT: (pc - 1, pr),
            Action.RIGHT: (pc + 1, pr),
            Action.UP: (pc, pr - 1),
            Action.DOWN: (pc, pr + 1)
        }
        
        for act, (c, r) in directions.items():
            if 0 <= c < cols and 0 <= r < rows:
                val = matrix[r][c]
                # Si no es pared (las paredes suelen representarse por un valor alto o por mapeo, en state_matrix las paredes son >= 16 o 1000)
                # En el código original de Map, STATE_LOOKUP_TABLE mapea paredes a 1000 o similar.
                if val != 1000:
                    valid_actions.append((act, c, r))
                    
        if not valid_actions:
            return Action.UP.value # Fallback
            
        # 2. Si hay fantasmas cerca, priorizar huida
        if close_ghosts:
            best_action = None
            max_dist_sum = -1
            
            for act, c, r in valid_actions:
                # Calcular la suma de distancias a los fantasmas cercanos si tomamos esta acción
                dist_sum = sum(abs(gc - c) + abs(gr - r) for gc, gr in close_ghosts)
                if dist_sum > max_dist_sum:
                    max_dist_sum = dist_sum
                    best_action = act
            if best_action is not None:
                return best_action.value

        # 3. Buscar la galleta (pellet) o fruta más cercana
        # En state_matrix: 1 = galleta, 15 = power pellet
        targets = np.argwhere((matrix == 1) | (matrix == 15))
        if len(targets) > 0:
            min_dist = float('inf')
            best_target = None
            for r, c in targets:
                dist = abs(c - pc) + abs(r - pr)
                if dist < min_dist:
                    min_dist = dist
                    best_target = (c, r)
            
            if best_target:
                tc, tr = best_target
                best_action = None
                min_step_dist = float('inf')
                
                for act, c, r in valid_actions:
                    dist = abs(tc - c) + abs(tr - r)
                    if dist < min_step_dist:
                        min_step_dist = dist
                        best_action = act
                        
                if best_action is not None:
                    return best_action.value
                    
        # 4. Fallback: elegir una acción válida aleatoria
        return valid_actions[0][0].value

def print_intro():
    print("\n" + "="*55)
    print("      PAC-MAN INTELLIGENT GHOSTS DEMOSTRACIÓN")
    print("="*55)
    print("Este script ejecuta el juego de Pac-Man con los 4 fantasmas")
    print("utilizando inteligencias artificiales diferenciadas:\n")
    print("  🔴 Blinky (Rojo):   Persecución directa (A*)")
    print("  🌸 Pinky (Rosa):    Predicción de ruta (4 celdas adelante)")
    print("  🔵 Inky (Cyan):     Emboscada coordinada con Blinky")
    print("  🍊 Clyde (Naranja): Toma de decisiones con Q-Learning Tabular\n")
    print("Modos de Ejecución:")
    print("  1. MANUAL:  Tú juegas como Pac-Man (flechas del teclado)")
    print("  2. AUTO:    Pac-Man juega solo usando un agente heurístico\n")
    print("="*55 + "\n")

def main():
    print_intro()
    
    choice = input("Elige el modo de ejecución (1: Manual, 2: Auto) [default: 1]: ").strip()
    if choice == '2':
        print("\nIniciando en modo AUTOMÁTICO. ¡Siéntate y observa!")
        agent = HeuristicPacmanAgent()
    else:
        print("\nIniciando en modo MANUAL. ¡Usa las flechas del teclado!")
        agent = None
        
    # Inicializar el controlador del juego
    controller = Controller(
        layout_name='classic',
        act_sound=False, # Desactivado por defecto para evitar problemas de audio en terminales
        act_state=True,  # Muestra la matriz de estado a la derecha
        ai_agent=agent
    )
    
    # Cargar el juego directamente sin pasar por el menú
    controller.load_level()

if __name__ == '__main__':
    main()
