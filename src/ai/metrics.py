import json
import time
import os
from typing import Dict

class MetricsCollector:
    """
    Registra y evalúa métricas de desempeño de los agentes de IA de los fantasmas.
    """
    def __init__(self, filename="ghost_metrics.json"):
        self.filename = filename
        self.start_time = time.time()
        self.game_time = 0
        self.scores = []
        self.pacman_deaths = 0
        
        # Veces que cada fantasma captura a Pacman
        self.captures_by_ghost = {0: 0, 1: 0, 2: 0, 3: 0}
        
        # Veces que Pacman come cada fantasma (cuando están vulnerables)
        self.eaten_ghosts = {0: 0, 1: 0, 2: 0, 3: 0}
        
        self.levels_completed = 0
        self.total_steps = 0

    def record_capture(self, ghost_id: int):
        if ghost_id in self.captures_by_ghost:
            self.captures_by_ghost[ghost_id] += 1
        self.pacman_deaths += 1

    def record_ghost_eaten(self, ghost_id: int):
        if ghost_id in self.eaten_ghosts:
            self.eaten_ghosts[ghost_id] += 1

    def record_level_complete(self):
        self.levels_completed += 1

    def record_step(self):
        self.total_steps += 1

    def record_game_end(self, final_score: int):
        self.scores.append(final_score)
        self.game_time = time.time() - self.start_time
        self.save_metrics()

    def get_summary(self) -> Dict:
        avg_score = sum(self.scores) / len(self.scores) if self.scores else 0
        max_score = max(self.scores) if self.scores else 0
        
        # Nombres de fantasmas para mayor legibilidad
        ghost_names = {0: "Blinky (Rojo/Directo)", 1: "Pinky (Rosa/Prediccion)", 2: "Inky (Cyan/Emboscada)", 3: "Clyde (Naranja/Q-Learning)"}
        
        captures_named = {ghost_names[k]: v for k, v in self.captures_by_ghost.items()}
        eaten_named = {ghost_names[k]: v for k, v in self.eaten_ghosts.items()}
        
        # Determinar el fantasma más eficiente
        most_efficient = "Ninguno"
        max_captures = -1
        for gid, caps in self.captures_by_ghost.items():
            if caps > max_captures:
                max_captures = caps
                most_efficient = ghost_names[gid]
                
        return {
            "tiempo_juego_segundos": round(self.game_time, 2),
            "total_pasos_frames": self.total_steps,
            "pacman_muertes_totales": self.pacman_deaths,
            "fantasmas_comidos_totales": sum(self.eaten_ghosts.values()),
            "capturas_por_fantasma": captures_named,
            "fantasmas_comidos_detalle": eaten_named,
            "niveles_completados": self.levels_completed,
            "partidas_jugadas": len(self.scores),
            "puntaje_promedio": round(avg_score, 2),
            "puntaje_maximo": max_score,
            "fantasma_mas_eficiente": most_efficient
        }

    def save_metrics(self):
        summary = self.get_summary()
        try:
            # Si ya existe, podemos anexar o sobrescribir con historia
            history = []
            if os.path.exists(self.filename):
                with open(self.filename, 'r') as f:
                    try:
                        history = json.load(f)
                        if not isinstance(history, list):
                            history = [history]
                    except:
                        pass
            
            history.append(summary)
            with open(self.filename, 'w') as f:
                json.dump(history, f, indent=4)
        except Exception as e:
            print(f"Error al guardar métricas: {e}")
            
    def print_terminal_summary(self):
        summary = self.get_summary()
        print("\n" + "="*45)
        print("   RESUMEN DE MÉTRICAS DE DESEMPEÑO DE IA")
        print("="*45)
        print(f"Tiempo de juego:         {summary['tiempo_juego_segundos']}s")
        print(f"Partidas jugadas:        {summary['partidas_jugadas']}")
        print(f"Puntaje promedio:        {summary['puntaje_promedio']}")
        print(f"Puntaje máximo:          {summary['puntaje_maximo']}")
        print(f"Niveles completados:     {summary['niveles_completados']}")
        print(f"Muertes de Pac-Man:      {summary['pacman_muertes_totales']}")
        print("\nCapturas realizadas por cada fantasma:")
        for name, caps in summary['capturas_por_fantasma'].items():
            print(f"  - {name}: {caps}")
        print("\nVeces que Pac-Man comió a cada fantasma:")
        for name, eaten in summary['fantasmas_comidos_detalle'].items():
            print(f"  - {name}: {eaten}")
        print(f"\nFantasma más letal:      {summary['fantasma_mas_eficiente']}")
        print("="*45 + "\n")
