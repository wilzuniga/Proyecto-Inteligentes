import sys
import os
import time
import pygame as pg
import matplotlib.pyplot as plt
import json

# Añadir directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.controller import Controller
from run_ai_demo import HeuristicPacmanAgent

def run_metrics_evaluation():
    print("\n" + "="*55)
    print("      EVALUACIÓN DE MÉTRICAS DE DESEMPEÑO DE IA")
    print("="*55)
    print("Este script ejecutará 3 partidas completas en modo automático")
    print("para evaluar la eficiencia de captura de cada fantasma.")
    print("Al finalizar, generará un reporte de texto y un gráfico de barras.")
    print("="*55 + "\n")
    
    num_runs = 3
    final_scores = []
    
    # Asegurar que el archivo de métricas esté limpio antes de empezar
    metrics_file = "ghost_metrics.json"
    if os.path.exists(metrics_file):
        try:
            os.remove(metrics_file)
        except:
            pass
            
    for run in range(1, num_runs + 1):
        print(f"Ejecutando partida {run}/{num_runs}...")
        
        # Inicializar el controlador del juego
        # act_sound=False para evitar problemas de audio y habilitamos rendering para ver el avance
        controller = Controller(
            layout_name='classic',
            act_sound=False,
            act_state=False, # No necesitamos la pantalla dividida de depuración
            ai_agent=HeuristicPacmanAgent()
        )
        
        # Ejecutar el juego
        try:
            controller.load_level()
        except SystemExit:
            # sys.exit es llamado cuando el juego se cierra o termina
            pass
        except Exception as e:
            print(f"Error en partida {run}: {e}")
            
        print(f"Partida {run} completada.\n")
        time.sleep(1) # Pequeña pausa entre partidas
        
    # Leer métricas generadas
    if os.path.exists(metrics_file):
        try:
            with open(metrics_file, 'r') as f:
                data = json.load(f)
                
            # Procesar métricas acumuladas
            total_captures = {
                "Blinky (A*)": 0,
                "Pinky (Prediccion)": 0,
                "Inky (Emboscada)": 0,
                "Clyde (Q-Learning)": 0
            }
            
            total_eaten = {
                "Blinky (A*)": 0,
                "Pinky (Prediccion)": 0,
                "Inky (Emboscada)": 0,
                "Clyde (Q-Learning)": 0
            }
            
            total_games = len(data)
            scores = []
            total_time = 0
            total_steps = 0
            levels = 0
            
            for entry in data:
                scores.append(entry.get("puntaje_promedio", 0))
                total_time += entry.get("tiempo_juego_segundos", 0)
                total_steps += entry.get("total_pasos_frames", 0)
                levels += entry.get("niveles_completados", 0)
                
                # Acumular capturas
                caps = entry.get("capturas_por_fantasma", {})
                for k, v in caps.items():
                    if "Blinky" in k:
                        total_captures["Blinky (A*)"] += v
                    elif "Pinky" in k:
                        total_captures["Pinky (Prediccion)"] += v
                    elif "Inky" in k:
                        total_captures["Inky (Emboscada)"] += v
                    elif "Clyde" in k:
                        total_captures["Clyde (Q-Learning)"] += v
                        
                # Acumular veces comidos
                eaten = entry.get("fantasmas_comidos_detalle", {})
                for k, v in eaten.items():
                    if "Blinky" in k:
                        total_eaten["Blinky (A*)"] += v
                    elif "Pinky" in k:
                        total_eaten["Pinky (Prediccion)"] += v
                    elif "Inky" in k:
                        total_eaten["Inky (Emboscada)"] += v
                    elif "Clyde" in k:
                        total_eaten["Clyde (Q-Learning)"] += v
            
            # Imprimir Resumen Consolidado
            print("\n" + "="*50)
            print("   REPORTE CONSOLIDADO DE DESEMPEÑO DE IA (3 PARTIDAS)")
            print("="*50)
            print(f"Partidas evaluadas:      {total_games}")
            print(f"Puntaje promedio:        {round(sum(scores)/len(scores), 2) if scores else 0}")
            print(f"Tiempo acumulado:        {round(total_time, 2)}s")
            print(f"Niveles superados:       {levels}")
            print("\nCapturas totales:")
            for ghost, caps in total_captures.items():
                print(f"  - {ghost}: {caps} capturas")
            print("\nVeces que fueron comidos:")
            for ghost, eat in total_eaten.items():
                print(f"  - {ghost}: {eat} veces comido")
                
            # Determinar fantasma más efectivo
            best_ghost = max(total_captures, key=total_captures.get)
            print(f"\nFantasma más eficiente:  {best_ghost} ({total_captures[best_ghost]} capturas)")
            print("="*50 + "\n")
            
            # Generar gráfico de barras
            plt.figure(figsize=(10, 5))
            ghosts = list(total_captures.keys())
            caps_values = list(total_captures.values())
            eaten_values = list(total_eaten.values())
            
            x = range(len(ghosts))
            width = 0.35
            
            plt.bar([i - width/2 for i in x], caps_values, width, label='Capturas realizadas (Letalidad)', color='crimson')
            plt.bar([i + width/2 for i in x], eaten_values, width, label='Veces comido (Vulnerabilidad)', color='royalblue')
            
            plt.xlabel('Fantasmas / Estrategias de IA')
            plt.ylabel('Cantidad de Eventos')
            plt.title('Evaluación de Desempeño: Letalidad vs Vulnerabilidad')
            plt.xticks(x, ghosts)
            plt.legend()
            plt.grid(axis='y', linestyle='--', alpha=0.7)
            
            # Guardar el gráfico
            graph_path = "ghost_performance.png"
            plt.savefig(graph_path, dpi=300, bbox_inches='tight')
            print(f"¡Gráfico de barras guardado en '{graph_path}'!")
            
        except Exception as e:
            print(f"Error al generar reporte de métricas: {e}")
    else:
        print("No se encontraron archivos de métricas generados.")

if __name__ == '__main__':
    run_metrics_evaluation()
