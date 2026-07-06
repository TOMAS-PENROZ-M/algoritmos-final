# - Proyecto Final de Algoritmos

Este proyecto implementa un algoritmo genético para resolver laberintos, permitiendo el procesamiento paralelo para mejorar la eficiencia. Incluye visualización del proceso evolutivo y generación automática de reportes gráficos.

## Requisitos

El proyecto requiere las siguientes librerías de Python:

*   **pygame-ce**: Para visualización gráfica y interacción con el usuario.
*   **matplotlib**: Para la generación de gráficos estadísticos sobre el rendimiento del algoritmo.

La instalación se puede realizar mediante `pip`:

```bash
pip install pygame-ce matplotlib
```

## Estructura del Proyecto

El proyecto se organiza en varios módulos:

*   `main.py`: Punto de entrada principal. Gestiona la configuración, ejecuta el algoritmo genético (en modo secuencial y/o paralelo) y genera los reportes.
*   `laberinto.py`: Define la clase `Laberinto`, encargada de cargar y validar laberintos desde archivos CSV.
*   `fitness.py`: Implementa la lógica de evaluación (`evaluar_genoma`, `evaluar_individuo`), cálculo de aptitud y las funciones de fitness requeridas (`f_1`, `f_2`, `f_3`, `f_4`, `f_5`).
*   `genetico.py`: Contiene la clase `Individuo` y `Poblacion`, gestionando la evolución, selección, cruce y mutación.
*   `reportes.py`: Genera los gráficos de evolución y muestra los mejores resultados.
*   `visualizacion.py`: Clase `VisualizadorLaberinto` que utiliza Pygame para mostrar el estado de la población en cada generación.
*   `laberinto.csv`: Archivo de ejemplo que define un laberinto (modificable para probar con diferentes diseños).

## Ejecución

El programa se ejecuta desde la línea de comandos con varios parámetros opcionales. A continuación se muestran ejemplos de uso:

### Ejemplo 1: Ejecución con visualización y parámetros personalizados

```bash
python main.py --visualizar --total_generaciones 30 --tamano_poblacion 31
```

Este comando:
*   Activa la visualización (`--visualizar`).
*   Ejecuta 30 generaciones (`--total_generaciones 30`).
*   Utiliza una población de 31 individuos (`--tamano_poblacion 31`).
*   Emplea los valores por defecto para el resto de parámetros (semilla 42, presión selectiva 0.15, mutación 0.1, longitud de cromosoma 25).

### Ejemplo 2: Ejecución sin visualización (solo procesamiento)

```bash
python main.py --total_generaciones 1000 --tamano_poblacion 51 --prob_mutacion 0.05
```

En este caso:
*   El algoritmo se ejecuta en modo secuencial y paralelo.
*   Se generan los reportes gráficos y estadísticos correspondientes.
*   La ejecución es más rápida al no tener la sobrecarga de renderizado gráfico.

## Parámetros Disponibles

| Opción | Descripción | Valor por Defecto |
|--------|-------------|-------------------|
| `--csv` | Ruta al archivo CSV del laberinto. | `laberinto.csv` |
| `--longitud_cromosoma` (`-n`) | Número de acciones en cada cromosoma. | `25` |
| `--prob_mutacion` (`-pm`) | Probabilidad de mutación por gen. | `0.1` |
| `--tamano_poblacion` (`-N`) | Tamaño de la población (debe ser impar y ≥ 3). | `51` |
| `--total_generaciones` (`-G`) | Número de generaciones a evolucionar. | `100` |
| `--presion_selectiva` (`-ps`) | Presión selectiva para el ranking geométrico. | `0.15` |
| `--seed` | Semilla para el generador de números aleatorios. | `42` |
| `--visualizar` | Activa la visualización del algoritmo en ejecución. | `False` |
| `--fps` | Fotogramas por segundo en la visualización. | `10` |

## Validación de Datos

El programa realiza validaciones automáticas de los parámetros de entrada:

*   El tamaño de población (`-N`) debe ser impar y mayor o igual a 3.
*   La longitud del cromosoma (`-n`) debe ser mayor o igual a 1.
*   La presión selectiva (`-ps`) debe estar en el rango abierto `(0, 1)`.

## Resultados

Al finalizar la ejecución, el programa:
1.  Muestra el factor de aceleración entre la ejecución secuencial y la paralela.
2.  Genera dos gráficos (abiertos en ventanas separadas):
    *   Evolución del mejor objetivo a lo largo de las generaciones.
    *   Evolución de la proporción de soluciones válidas.
3.  Imprime en la consola el conjunto de mejores cromosomas únicos que alcanzan la máxima aptitud encontrada.