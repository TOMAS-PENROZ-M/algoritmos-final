from typing import List, Tuple, Dict, Any
import matplotlib.pyplot as plt

def graficar_evolucion(historial_mejor_objetivo: List[float], historial_prop_validas: List[float]) -> None:

    generaciones = list(range(len(historial_mejor_objetivo)))
    
    # Gráfico 1: Evolución del mejor objetivo
    plt.figure(figsize=(10, 5))
    plt.plot(
        generaciones, 
        historial_mejor_objetivo, 
        marker='o', 
        color='blue', 
        linestyle='-', 
        linewidth=1.5, 
        markersize=3, 
        label='Mejor Objetivo'
    )
    plt.yscale('log')
    plt.title('Evolución del Mejor Valor de la Función Objetivo (Escala Logarítmica)')
    plt.xlabel('Generación')
    plt.ylabel('Función Objetivo')
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig('mejor_objetivo_evolucion.png', dpi=300)
    plt.close()
    
    # Gráfico 2: Proporción de soluciones válidas
    plt.figure(figsize=(10, 5))
    plt.plot(
        generaciones, 
        historial_prop_validas, 
        marker='s', 
        color='green', 
        linestyle='-', 
        linewidth=1.5, 
        markersize=3, 
        label='Proporción Válidas'
    )
    plt.title('Proporción de Soluciones Válidas por Generación')
    plt.xlabel('Generación')
    plt.ylabel('Proporción (0.0 a 1.0)')
    plt.ylim(-0.05, 1.05)
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig('proporcion_validez_evolucion.png', dpi=300)
    plt.close()
    
    print("\n[Reportes] Gráficos guardados exitosamente:")
    print("  - 'mejor_objetivo_evolucion.png'")
    print("  - 'proporcion_validez_evolucion.png'")


def imprimir_mejores_unicos(mejores_unicos: Dict[Tuple[str, ...], Dict[str, Any]]) -> None:
    if not mejores_unicos:
        print("\n[Reportes] No hay mejores individuos únicos registrados.")
        return
        
    mejor_funcion_objetivo = min(res['funcion_objetivo_total'] for res in mejores_unicos.values())
    
    print("\n" + "=" * 65)
    print(f" CONJUNTO DE MEJORES CROMOSOMAS ÚNICOS ENCONTRADOS (Objetivo = {mejor_funcion_objetivo})")
    print("=" * 65)
    print(f"Total de cromosomas únicos que empatan: {len(mejores_unicos)}")
    
    for idx, (cromo, res) in enumerate(mejores_unicos.items(), 1):
        print(f"\n--- [Mejor Cromosoma Único #{idx}] ---")
        print(f"Genotipo (Cromosoma): {' '.join(cromo)}")
        print(f"Longitud: {len(cromo)} acciones.")
        print(f"Factibilidad: {res['prioridad_factibilidad']} ({'VÁLIDO' if res['es_valido'] else 'INVÁLIDO'})")
        print(f"Distancia Manhattan final: {res['distancia_final']}")
        print(f"Tiempo de llegada: {res['tiempo_llegada']}")
        print(f"Cantidad de choques: {res['choques']}")
        
        # Penalizaciones detalladas
        print(f"Desglose de penalidades:")
        print(f"{'  - Pausas intermedias:':<25}{res['penalidad_pausas']:>5} pts")
        print(f"{'  - Choques:':<25}{res['penalidad_choques']:>5} pts")
        print(f"{'  - Bloques de giros:':<25}{res['penalidad_giros_redundantes']:>5} pts")
        print(f"{'  - Post-meta activos:':<25}{res['penalidad_acciones_post_meta']:>5} pts")
        print(f"{'  - Detención prematura:':<25}{res['penalidad_paradas_prematuras']:>5} pts")
        print(f"{'  - Invalidez global:':<25}{res['penalidad_invalidez']:>5} pts")
        
        # Trayectoria
        print(f"Trayectoria de auditoría (Coordenadas X=Columna, Y=Fila, 1-indexado):")
        tray = res['trayectoria_auditoria']
        tray_str = " -> ".join(f"({x},{y})" for x, y in tray)
        print(f"  {tray_str}")
    print("=" * 65)
