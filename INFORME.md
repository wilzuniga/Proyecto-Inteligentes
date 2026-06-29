# INFORME TÉCNICO: AGENTES INTELIGENTES PARA FANTASMAS EN PAC-MAN

**Institución:** UNITEC  
**Asignatura:** Inteligencia Artificial  
**Proyecto:** Sistema de IA para Fantasmas de Pac-Man  
**Repositorio Base:** [paolodelia99/py-pacman](https://github.com/paolodelia99/py-pacman)

---

## 1. INTRODUCCIÓN

Este informe documenta el diseño e implementación de un sistema de inteligencia artificial para los cuatro fantasmas del juego Pac-Man, utilizando el motor de juego `py-pacman` (Python + Pygame). El objetivo principal es dotar a cada fantasma de un comportamiento diferenciado y estratégico, superando el seguimiento simple hacia Pac-Man que el repositorio base ofrecía por defecto.

El sistema implementado incorpora múltiples paradigmas de IA: búsqueda heurística (A*), predicción de trayectorias, coordinación multi-agente, y aprendizaje por refuerzo (Q-Learning tabular).

---

## 2. ARQUITECTURA DEL SISTEMA

El sistema se estructura en un módulo `src/ai/` con los siguientes componentes:

```
src/
├── ai/
│   ├── __init__.py
│   ├── ghost_ai_manager.py     ← Coordinador central
│   ├── q_learning.py           ← Motor de Q-Learning tabular
│   ├── metrics.py              ← Colector de métricas de desempeño
│   └── strategies/
│       ├── __init__.py
│       ├── base_strategy.py    ← Interfaz abstracta GhostStrategy
│       ├── blinky_strategy.py  ← Persecución directa (A*)
│       ├── pinky_strategy.py   ← Predicción de movimiento
│       ├── inky_strategy.py    ← Emboscada coordinada
│       └── clyde_strategy.py   ← Q-Learning adaptativo
```

### 2.1 Patrón de Diseño

Se utiliza el **Patrón Estrategia (Strategy Pattern)** de la programación orientada a objetos. La clase abstracta `GhostStrategy` define la interfaz común, y cada fantasma implementa su propia variante concreta. El `GhostAIManager` actúa como contexto que selecciona y aplica la estrategia apropiada.

El `GhostAIManager` también implementa los **ciclos clásicos Chase/Scatter** del Pac-Man original, alternando entre persecución activa y dispersión hacia esquinas asignadas.

---

## 3. COMPORTAMIENTOS DIFERENCIADOS POR FANTASMA

### 3.1 Blinky — Persecución Directa

**Color:** Rojo | **ID:** 0 | **Algoritmo:** A* mejorado

Blinky implementa la persecución más directa: siempre se dirige hacia la celda exacta donde se encuentra Pac-Man. Utiliza el algoritmo A* del `PathFinder` nativo del juego para calcular la ruta óptima.

**Comportamiento especial — Cruise Elroy:**
Cuando el número de galletas restantes cae por debajo de 20, Blinky aumenta su velocidad de 2 a 3 píxeles por frame, volviéndose progresivamente más peligroso conforme avanza el nivel. Este comportamiento replica fielmente el Pac-Man arcade original.

```python
# BlinkyStrategy.get_target()
if total_pellets < 20:
    ghost.speed = 3  # Modo Cruise Elroy
else:
    ghost.speed = 2
target_col, target_row = player.nearest_col, player.nearest_row
```

### 3.2 Pinky — Predicción de Movimiento

**Color:** Rosa | **ID:** 1 | **Algoritmo:** A* + Extrapolación lineal

Pinky no persigue la posición actual de Pac-Man, sino que **anticipa su posición futura** calculando 4 celdas por delante en la dirección de movimiento actual del jugador.

La dirección se determina tanto por la velocidad actual (`vel_x`, `vel_y`) como por la acción registrada (`current_action`), garantizando robustez ante momentos de inmovilidad.

```python
# PinkyStrategy.get_target()
target_col = player.nearest_col + dir_x * 4
target_row = player.nearest_row + dir_y * 4
```

Esto permite que Pinky "espere" a Pac-Man en su destino, dificultando los movimientos lineales del jugador.

### 3.3 Inky — Emboscada Coordinada

**Color:** Cyan | **ID:** 2 | **Algoritmo:** Triangulación vectorial con Blinky

Inky implementa la lógica de emboscada más sofisticada del sistema. Su objetivo se calcula mediante una **triangulación entre la posición de Blinky y un punto intermedio** 2 celdas por delante de Pac-Man:

1. Se calcula el punto intermedio `P = posición_pacman + 2 * dirección`
2. Se construye el vector `V = P - posición_Blinky`
3. El destino de Inky es `posición_Blinky + 2 * V`

```python
# InkyStrategy.get_target()
inter_col = player.nearest_col + dir_x * 2
inter_row = player.nearest_row + dir_y * 2
vec_x = inter_col - blinky.nearest_col
vec_y = inter_row - blinky.nearest_row
target_col = blinky.nearest_col + 2 * vec_x
target_row = blinky.nearest_row + 2 * vec_y
```

Esta mecánica genera situaciones de **flanqueo**: mientras Blinky presiona desde un lado, Inky se posiciona del lado opuesto, acorralando a Pac-Man.

### 3.4 Clyde — Q-Learning Adaptativo

**Color:** Naranja | **ID:** 3 | **Algoritmo:** Q-Learning tabular (ε-greedy)

Clyde es el único fantasma que **aprende** de la experiencia. Utiliza Q-Learning tabular con una política de exploración epsilon-greedy para elegir entre 3 macroacciones de alto nivel:

| Acción | Descripción |
|--------|-------------|
| 0 — Chase | Ir directamente hacia Pac-Man |
| 1 — Scatter | Huir a la esquina inferior izquierda |
| 2 — Patrol | Ir a una posición aleatoria permitida |

**Espacio de estados** (discretizado):
- **Distancia a Pac-Man:** 0 (≤4), 1 (5-8), 2 (>8)
- **Estado de vulnerabilidad:** 0 (normal), 1 (vulnerable/azul)
- **Zona del mapa (cuadrante):** 0 a 3 (4 cuadrantes)

Total: 3 × 2 × 4 = **24 estados** | **72 Q-values**

**Actualización de Q-values (ecuación de Bellman):**
```
Q(s,a) ← Q(s,a) + α × [r + γ × max_a'Q(s',a') - Q(s,a)]
```

- α (tasa de aprendizaje) = 0.2  
- γ (factor de descuento) = 0.9  
- ε (exploración) = 0.1

**Sistema de recompensas:**
- Capturar a Pac-Man: +15 (implícito en la distancia)
- Acercarse en chase: +0.8
- Ser comido: -15.0
- Huir estando vulnerable: +1.0
- Perseguir estando vulnerable: -1.0

La Q-table se persiste en `clyde_qtable.pkl` entre sesiones, permitiendo que Clyde mejore con el tiempo.

---

## 4. COORDINACIÓN ENTRE AGENTES (GhostAIManager)

El `GhostAIManager` cumple tres roles fundamentales:

### 4.1 Ciclos Globales Chase/Scatter

Implementa el comportamiento clásico de alternancia entre modos, fiel al diseño original arcade de 1980:

| Ciclo | Modo | Duración |
|-------|------|----------|
| 1 | Scatter | 7 seg |
| 2 | Chase | 20 seg |
| 3 | Scatter | 7 seg |
| 4 | Chase | 20 seg |
| 5 | Scatter | 5 seg |
| 6 | Chase | 20 seg |
| 7 | Scatter | 5 seg |
| 8 | Chase | Permanente |

### 4.2 Esquinas de Dispersión

Cada fantasma tiene asignada una esquina específica para el modo Scatter:
- **Blinky:** Esquina superior derecha
- **Pinky:** Esquina superior izquierda
- **Inky:** Esquina inferior derecha
- **Clyde:** Esquina inferior izquierda

### 4.3 Gestión de Vulnerabilidad

Cuando Pac-Man consume un Power Pellet, todos los fantasmas en estado normal pasan a modo vulnerable (`GhostState.vulnerable`). El AI Manager detecta este estado y automáticamente dirige a los fantasmas hacia sus esquinas de dispersión, simulando conducta de huida.

---

## 5. SISTEMA DE MÉTRICAS

El `MetricsCollector` registra los siguientes indicadores durante el juego:

| Métrica | Descripción |
|---------|-------------|
| Capturas por fantasma | Cuántas veces cada fantasma capturó a Pac-Man |
| Veces comido | Cuántas veces cada fantasma fue eliminado en modo vulnerable |
| Tiempo total de juego | Duración de la sesión en segundos |
| Total de pasos | Frames ejecutados |
| Niveles completados | Veces que se agotaron todas las galletas |
| Puntaje promedio/máximo | Estadísticas de score del jugador |
| Fantasma más eficiente | El de mayor tasa de capturas |

Los datos se exportan en formato JSON (`ghost_metrics.json`) y pueden visualizarse como gráfico de barras usando `run_metrics.py`.

---

## 6. MODIFICACIONES AL CÓDIGO BASE

### 6.1 `src/ghost.py`

- Adición de atributos `ai_manager`, `all_ghosts_ref`, `maze_ref`, `strategy`
- Modificación de `find_path()` para delegar la elección del destino al AI Manager cuando está disponible, con fallback al comportamiento original en caso de error

### 6.2 `src/game.py`

- Importación del `GhostAIManager` y `MetricsCollector`
- Inicialización del AI Manager al crear el juego
- Asignación de referencias cruzadas a cada fantasma
- Llamada a `ai_manager.update()` en cada frame de `move_players()`
- Registro de capturas y muertes de fantasmas en `check_collision_with_ghosts()`
- Guardado de métricas y Q-table al salir del juego

### 6.3 `src/map.py`

- Corrección de `np.int` → `int` para compatibilidad con NumPy 2.x / Python 3.13
- Cambio de `np.ndarray()` no inicializado a `np.zeros()` para evitar datos basura

### 6.4 `src/env/pacman_env.py` y `src/env/__init__.py`

- Migración de `gym` a `gymnasium` para compatibilidad con versiones modernas

---

## 7. SCRIPTS DE EJECUCIÓN

### 7.1 Juego con IA (interactivo)

```bash
python run_ai_demo.py
```

Opciones:
- **Modo 1 (Manual):** El jugador controla a Pac-Man con las flechas del teclado
- **Modo 2 (Auto):** Un agente heurístico controla a Pac-Man automáticamente

### 7.2 Evaluación de Métricas

```bash
python run_metrics.py
```

Ejecuta 3 partidas automáticas y genera:
- Reporte en consola
- Gráfico `ghost_performance.png`
- Archivo `ghost_metrics.json`

### 7.3 Juego Original con Menú

```bash
python main.py -lay classic
```

---

## 8. EVALUACIÓN DE DESEMPEÑO

### 8.1 Criterios de Eficiencia

| Fantasma | Fortaleza | Debilidad |
|----------|-----------|-----------|
| Blinky | Máxima presión, siempre activo | Predecible, fácil de esquivar |
| Pinky | Corta rutas de escape | Ineficiente con movimientos irregulares |
| Inky | Flanqueo letal cuando coordina | Depende de Blinky; débil en solitario |
| Clyde | Adaptativo, impredecible | Requiere entrenamiento para óptimo |

### 8.2 Resultados del Test Headless

El test de 200 frames headless confirma:
- Los 4 fantasmas activan sus estrategias de IA
- Los fantasmas se distribuyen por zonas diferentes del mapa
- El AI Manager alterna correctamente entre modos scatter/chase
- La Q-table de Clyde se genera y actualiza en tiempo real

---

## 9. CONCLUSIONES

1. **Modularidad:** El patrón Strategy permite agregar nuevos comportamientos de fantasma sin modificar el código base, simplemente implementando `GhostStrategy`.

2. **Escalabilidad:** El Q-Learning de Clyde mejora con cada partida jugada gracias a la persistencia de la Q-table. Más entrenamiento = comportamiento más sofisticado.

3. **Coordinación emergente:** La combinación de Blinky (perseguidor directo) e Inky (emboscador) genera situaciones de flanqueo que no fueron programadas explícitamente, sino que emergen de la interacción entre estrategias.

4. **Compatibilidad:** Las correcciones de compatibilidad (numpy, gymnasium) aseguran que el proyecto funcione con Python 3.13 y bibliotecas modernas sin necesidad de entornos virtuales especiales.

5. **Extensibilidad:** El sistema puede expandirse incorporando redes neuronales (DQN) para Clyde, reemplazando la Q-table tabular por un modelo de aprendizaje profundo si se desea mayor sofisticación.

---

## 10. REFERENCIAS

- Pittman, J. (2011). *The Pac-Man Dossier*. Retrieved from: https://www.gamedeveloper.com/design/the-pac-man-dossier
- Sutton, R.S. & Barto, A.G. (2018). *Reinforcement Learning: An Introduction*. 2nd Edition. MIT Press.
- paolodelia99. (2021). *py-pacman*. GitHub: https://github.com/paolodelia99/py-pacman
- Watkins, C.J.C.H. & Dayan, P. (1992). Q-learning. *Machine Learning*, 8(3), 279–292.
