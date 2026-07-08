import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
import argparse
import sys
import time
import random
from typing import Dict, Any
from laberinto import Laberinto
from genetico import Poblacion
from reportes import graficar_evolucion, imprimir_mejores_unicos
from visualizacion import VisualizadorLaberinto

def ejecutar_algoritmo_genetico(
    laberinto: Laberinto,
    tamano_poblacion: int,
    longitud_cromosoma: int,
    total_generaciones: int,
    prob_mutacion: float,
    presion_selectiva: float,
    seed: int,
    usar_paralelo: bool = False
) -> Dict[str, Any]:

    random.seed(seed)
    
    start_time = time.time()
    
    # Inicializar población aleatoria de tamaño tamano_poblacion con cromosomas de longitud longitud_cromosoma
    poblacion = Poblacion(tamano_poblacion, longitud_cromosoma, laberinto)
    
    # Inicializar ProcessPoolExecutor si se requiere procesamiento paralelo
    executor = None
    if usar_paralelo:
        from concurrent.futures import ProcessPoolExecutor
        executor = ProcessPoolExecutor()
        
    try:
        poblacion.evaluar_todos(executor=executor)
        mejor_global = poblacion.individuos[0]
        
        # Historial de mejor fitness y proporción de válidos
        historial_mejor_objetivo = [mejor_global.resultado["funcion_objetivo_total"]]
        prop_v_inicial = sum(1 for ind in poblacion.individuos if ind.resultado["es_valido"]) / tamano_poblacion
        historial_prop_validas = [prop_v_inicial]
        
        # Historial de poblaciones para la simulación (Diccionario para optimizar RAM)
        historial_poblaciones = {0: poblacion}
        
        # Registro acumulado de cromosomas únicos evaluados
        cromosomas_evaluados = {}
        for ind in poblacion.individuos:
            cromosomas_evaluados[tuple(ind.cromosoma)] = ind.resultado
            
        # Ciclo evolutivo por total_generaciones generaciones
        for gen in range(1, total_generaciones + 1):
            # Generar la siguiente generación usando elitismo con el mejor global
            poblacion = poblacion.generar_siguiente_generacion(presion_selectiva, prob_mutacion, mejor_global)
            
            # Evaluar la nueva población
            poblacion.evaluar_todos(executor=executor)
            
            # Registrar cromosomas únicos evaluados en esta generación
            for ind in poblacion.individuos:
                cromosomas_evaluados[tuple(ind.cromosoma)] = ind.resultado
                
            # Obtener el mejor individuo de la generación actual
            mejor_generacion = poblacion.individuos[0]
            
            # Actualizar el mejor global usando ordenamiento lexicográfico estricto
            from fitness import obtener_clave_ordenamiento
            if obtener_clave_ordenamiento(mejor_generacion.resultado) < obtener_clave_ordenamiento(mejor_global.resultado):
                mejor_global = mejor_generacion
                
            # Guardar registros históricos de esta generación
            historial_mejor_objetivo.append(mejor_global.resultado["funcion_objetivo_total"])
            prop_v = sum(1 for ind in poblacion.individuos if ind.resultado["es_valido"]) / tamano_poblacion
            historial_prop_validas.append(prop_v)
            
            # Guardar en el historial de poblaciones SOLO si es un hito
            if prop_v > 0 and historial_prop_validas[-2] == 0:
                historial_poblaciones[gen] = poblacion
            elif gen == total_generaciones:
                historial_poblaciones[gen] = poblacion
            
    finally:
        if executor is not None:
            executor.shutdown()
            
    elapsed = time.time() - start_time
    
    return {
        "tiempo": elapsed,
        "mejor_global": mejor_global,
        "historial_mejor_objetivo": historial_mejor_objetivo,
        "historial_prop_validas": historial_prop_validas,
        "cromosomas_evaluados": cromosomas_evaluados,
        "historial_poblaciones": historial_poblaciones
    }


def main():
    parser = argparse.ArgumentParser(
        description="Algoritmo Genético para la Resolución de Laberintos (INFO-1159)."
    )
    parser.add_argument(
        "--csv",
        type=str,
        default="laberinto.csv",
        help="Ruta al archivo CSV del laberinto (por defecto: 'laberinto.csv')."
    )
    parser.add_argument(
        "--longitud_cromosoma",
        type=int,
        default=50,
        help="Longitud del cromosoma / número de acciones (por defecto: 25)."
    )
    parser.add_argument(
        "--prob_mutacion",
        type=float,
        default=0.1,
        help="Probabilidad de mutación independiente por gen (por defecto: 0.1)."
    )
    parser.add_argument(
        "--tamano_poblacion",
        type=int,
        default=51,
        help="Tamaño de la población, debe ser impar y >= 3 (por defecto: 51)."
    )
    parser.add_argument(
        "--total_generaciones",
        type=int,
        default=100,
        help="Número total de generaciones a evolucionar (por defecto: 100)."
    )
    parser.add_argument(
        "--presion_selectiva",
        type=float,
        default=0.15,
        help="Presión selectiva p_s para el Ranking Geométrico (por defecto: 0.15)."
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Semilla aleatoria para asegurar reproducibilidad (por defecto: 42)."
    )
    parser.add_argument(
        "--visualizar",
        action="store_true",
        help="Muestra la animación en tiempo real con Pygame."
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=15,
        help="Velocidad (FPS) de la animación de Pygame (por defecto: 15)."
    )
    
    args = parser.parse_args()
    
    if args.tamano_poblacion < 3 or args.tamano_poblacion % 2 == 0:
        print(f"Error: El tamaño de población ({args.tamano_poblacion}) debe ser impar y >= 3.", file=sys.stderr)
        sys.exit(1)
        
    if args.longitud_cromosoma < 1:
        print(f"Error: La longitud de cromosoma ({args.longitud_cromosoma}) debe ser al menos 1.", file=sys.stderr)
        sys.exit(1)
        
    if not (0.0 < args.presion_selectiva < 1.0):
        print(f"Error: El parámetro de presión selectiva ({args.presion_selectiva}) debe estar en el intervalo abierto (0, 1).", file=sys.stderr)
        sys.exit(1)
        
    # Cargar y validar laberinto
    try:
        laberinto = Laberinto(args.csv)
    except Exception as e:
        print(f"Error al cargar el laberinto: {e}", file=sys.stderr)
        sys.exit(1)
        
    print("\n" + "=" * 50)
    print(" INICIANDO EJECUCIÓN DEL ALGORITMO GENÉTICO ")
    print("=" * 50)
    print(f"Laberinto:             {args.csv} ({laberinto.filas}x{laberinto.columnas})")
    print(f"Población:             {args.tamano_poblacion}")
    print(f"Longitud Cromosoma:    {args.longitud_cromosoma}")
    print(f"Generaciones:          {args.total_generaciones}")
    print(f"Prob. Mutación:        {args.prob_mutacion}")
    print(f"Presión Selectiva:     {args.presion_selectiva}")
    print(f"Semilla:               {args.seed}")
    print("-" * 50)
    
    # -------------------------------------------------------------
    # Ejecución Secuencial
    # -------------------------------------------------------------
    tiempo_secuencial = 0.0
    if not args.visualizar:
        print("\n[Ejecución] Iniciando evaluación SECUENCIAL...")
        res_seq = ejecutar_algoritmo_genetico(
            laberinto=laberinto,
            tamano_poblacion=args.tamano_poblacion,
            longitud_cromosoma=args.longitud_cromosoma,
            total_generaciones=args.total_generaciones,
            prob_mutacion=args.prob_mutacion,
            presion_selectiva=args.presion_selectiva,
            seed=args.seed,
            usar_paralelo=False
        )
        tiempo_secuencial = res_seq["tiempo"]
        print(f"  -> Tiempo Secuencial: {tiempo_secuencial:.4f} segundos.")
    else:
        print("\n[Ejecución] Saltando ejecución secuencial porque --visualizar está activo.")
    
    # -------------------------------------------------------------
    # Ejecución Paralela (Multiprocesamiento)
    # -------------------------------------------------------------
    print("\n[Ejecución] Iniciando evaluación PARALELA (Multiprocesamiento)...")
    res_para = ejecutar_algoritmo_genetico(
        laberinto=laberinto,
        tamano_poblacion=args.tamano_poblacion,
        longitud_cromosoma=args.longitud_cromosoma,
        total_generaciones=args.total_generaciones,
        prob_mutacion=args.prob_mutacion,
        presion_selectiva=args.presion_selectiva,
        seed=args.seed,
        usar_paralelo=True
    )
    tiempo_acelerado = res_para["tiempo"]
    print(f"  -> Tiempo Acelerado:  {tiempo_acelerado:.4f} segundos.")
    
    # Calcular e informar factor de aceleración
    factor_aceleracion = tiempo_secuencial / tiempo_acelerado if tiempo_acelerado > 0 else 1.0
    print(f"\n[Aceleración] Factor de aceleración = {factor_aceleracion:.4f}")
    if factor_aceleracion > 1.0:
        print(f"  -> ¡La versión acelerada fue {factor_aceleracion:.2f}x más rápida que la secuencial!")
    else:
        print("  -> Nota: En problemas muy pequeños, la sobrecarga de crear procesos puede hacer que el factor sea <= 1.")
        
    # -------------------------------------------------------------
    # Procesar resultados y generar reportes
    # -------------------------------------------------------------
    # Usaremos los resultados de la ejecución paralela para auditar y graficar
    mejor_global = res_para["mejor_global"]
    historial_mejor_objetivo = res_para["historial_mejor_objetivo"]
    historial_prop_validas = res_para["historial_prop_validas"]
    cromosomas_evaluados = res_para["cromosomas_evaluados"]
    
    # Filtrar el conjunto de mejores cromosomas únicos que empatan
    mejor_funcion_objetivo = mejor_global.resultado["funcion_objetivo_total"]
    mejores_unicos = {
        cromo: res for cromo, res in cromosomas_evaluados.items()
        if res["funcion_objetivo_total"] == mejor_funcion_objetivo
    }
    
    # Graficar curvas solicitadas
    graficar_evolucion(historial_mejor_objetivo, historial_prop_validas)
    
    # Imprimir en consola el conjunto de mejores cromosomas únicos
    imprimir_mejores_unicos(mejores_unicos)
    
    # -------------------------------------------------------------
    # Visualización / Simulación Interactiva
    # -------------------------------------------------------------
    if args.visualizar:
        print("\n[Simulación] Iniciando modo presentación interactiva con Pygame...")
        visualizador = VisualizadorLaberinto(laberinto, fps=args.fps)
        historial_poblaciones = res_para["historial_poblaciones"]
        
        # Identificar Hitos compatibles con el diccionario historial_poblaciones
        hito_1 = 0
        hito_2 = next((g for g, prop in enumerate(historial_prop_validas) if prop > 0), None)
        hito_3 = args.total_generaciones
        
        hitos = [{"nombre": "HITO 1: Caos (Gen 0)", "gen": hito_1}]
        
        if hito_2 is not None and hito_2 != hito_1:
            hitos.append({"nombre": f"HITO 2: Descubrimiento (Gen {hito_2})", "gen": hito_2})
            
        if hito_3 != hito_1 and hito_3 != hito_2:
            hitos.append({"nombre": f"HITO 3: Evolución Final (Gen {hito_3})", "gen": hito_3})
        elif hito_3 == hito_2 and hito_2 is not None:
            hitos[-1]["nombre"] = f"HITO 2/3: Descubrimiento y Evolución Final (Gen {hito_3})"
            
        hitos.append({"nombre": f"HITO 4: Recorrido Limpio del Campeón (Gen {hito_3})", "gen": hito_3, "solo_campeon": True})
            
        visualizador.iniciar_presentacion(historial_poblaciones, historial_mejor_objetivo, hitos)


if __name__ == "__main__":
    main()
