# -*- coding: utf-8 -*-
"""
Módulo fitness.py
Implementa la función objetivo, cálculo de penalizaciones, distancia final,
tiempo de llegada, prioridad de factibilidad y el ordenamiento lexicográfico estricto.
"""

from typing import List, Tuple, Dict, Any
from agente import Agente

def calcular_distancia_manhattan(posicion_final: Tuple[int, int], posicion_meta: Tuple[int, int]) -> int:
    """
    Calcula la distancia de Manhattan entre la posición final y la meta.
    """
    return abs(posicion_final[0] - posicion_meta[0]) + abs(posicion_final[1] - posicion_meta[1])

def calcular_penalidad_bloque_giros(bloque_giros: int) -> int:
    """
    Función de penalización por longitud de bloque de giros en la misma celda.
    """
    if bloque_giros <= 1:
        return 0
    elif bloque_giros == 2:
        return 10
    elif bloque_giros == 3:
        return 30
    else:
        return 120 * (bloque_giros - 3)

def evaluar_cronograma(cromosoma: List[str], laberinto) -> Dict[str, Any]:
    """
    Evalúa un cromosoma ejecutándolo con un Agente en el laberinto.
    Calcula todas las métricas de la función objetivo, prioridad de factibilidad, etc.
    Retorna un diccionario con todas las métricas calculadas.
    """
    longitud_cromosoma = len(cromosoma)
    agente = Agente(laberinto.inicio)
    trayectoria_auditoria = agente.ejecutar_cromosoma(cromosoma, laberinto)
    trayectoria_matriz = agente.trayectoria_matriz
    
    posicion_meta = laberinto.meta
    
    # 1. Distancia de Manhattan final
    posicion_final = trayectoria_matriz[-1]
    distancia_final = calcular_distancia_manhattan(posicion_final, posicion_meta)
    
    # 2. Llegadas efectivas a la meta
    llegadas_meta = []
    for t in range(1, len(trayectoria_matriz)):
        p_prev = trayectoria_matriz[t - 1]
        p_curr = trayectoria_matriz[t]
        if p_prev != posicion_meta and p_curr == posicion_meta:
            llegadas_meta.append(t)
            
    # 3. Última llegada efectiva y tiempo de llegada
    if len(llegadas_meta) > 0:
        ultima_llegada = max(llegadas_meta)
        # Verificar que todos los genes desde ultima_llegada+1 hasta longitud_cromosoma sean Q
        if ultima_llegada < longitud_cromosoma and all(cromosoma[k - 1] == "Q" for k in range(ultima_llegada + 1, longitud_cromosoma + 1)):
            tiempo_llegada = ultima_llegada
        else:
            tiempo_llegada = longitud_cromosoma + 1
    else:
        tiempo_llegada = longitud_cromosoma + 1
        
    # 4. Condición de validez de la solución
    es_valido = (len(llegadas_meta) > 0) and (tiempo_llegada <= longitud_cromosoma)
    
    # 5. Prioridad de factibilidad
    if es_valido:
        prioridad_factibilidad = 0
    elif len(llegadas_meta) > 0:
        prioridad_factibilidad = 1
    else:
        prioridad_factibilidad = 2
        
    # --- Penalizaciones ---
    
    # Penalización por pausas intermedias
    cantidad_pausas_intermedias = 0
    for idx in range(longitud_cromosoma - 1):
        if cromosoma[idx] == "Q":
            if any(g != "Q" for g in cromosoma[idx + 1:]):
                cantidad_pausas_intermedias += 1
    penalidad_pausas = 10 * cantidad_pausas_intermedias
    
    # Penalización por choques (30 pts cada choque)
    penalidad_choques = 30 * agente.choques
    
    # Penalización por bloques de giros en la misma celda
    lista_bloques = []
    bloque_giros = 0
    for t in range(1, len(trayectoria_matriz)):
        gen = cromosoma[t - 1]
        p_prev = trayectoria_matriz[t - 1]
        p_curr = trayectoria_matriz[t]
        
        if gen in ("H", "A"):
            bloque_giros += 1
        elif gen == "M":
            if p_curr != p_prev:  # Movimiento efectivo
                if bloque_giros > 0:
                    lista_bloques.append(bloque_giros)
                bloque_giros = 0
            # Si fue bloqueado, no se reinicia el contador de giros
        # Si gen es "Q", no se reinicia el contador de giros
        
    if bloque_giros > 0:
        lista_bloques.append(bloque_giros)
        
    penalidad_giros_redundantes = sum(calcular_penalidad_bloque_giros(blk) for blk in lista_bloques)
    
    # Penalización por acciones activas post-meta
    cantidad_acciones_post_meta = 0
    for t in range(1, len(trayectoria_matriz)):
        gen = cromosoma[t - 1]
        p_prev = trayectoria_matriz[t - 1]
        
        if p_prev == posicion_meta and gen in ("H", "A", "M"):
            cantidad_acciones_post_meta += 1
    penalidad_acciones_post_meta = 100 * cantidad_acciones_post_meta
    
    # Penalización por detención prematura
    cantidad_pausas_prematuras = 0
    if not es_valido:
        for gen in reversed(cromosoma):
            if gen == "Q":
                cantidad_pausas_prematuras += 1
            else:
                break
    penalidad_paradas_prematuras = 10 * cantidad_pausas_prematuras
    
    # Penalización global por invalidez
    penalidad_invalidez = 0 if es_valido else 10000
    
    # --- Función Objetivo Total ---
    funcion_objetivo_total = distancia_final + tiempo_llegada + penalidad_pausas + penalidad_choques + penalidad_giros_redundantes + penalidad_acciones_post_meta + penalidad_paradas_prematuras + penalidad_invalidez
    
    # --- Fitness Total ---
    fitness_total = -float(funcion_objetivo_total)
    
    return {
        "cromosoma": cromosoma,
        "trayectoria_auditoria": trayectoria_auditoria,
        "trayectoria_matriz": trayectoria_matriz,
        "direcciones_visitadas": agente.direcciones_visitadas,
        "choques": agente.choques,
        "distancia_final": distancia_final,
        "llegadas_meta": llegadas_meta,
        "tiempo_llegada": tiempo_llegada,
        "es_valido": es_valido,
        "prioridad_factibilidad": prioridad_factibilidad,
        "penalidad_pausas": penalidad_pausas,
        "penalidad_choques": penalidad_choques,
        "penalidad_giros_redundantes": penalidad_giros_redundantes,
        "penalidad_acciones_post_meta": penalidad_acciones_post_meta,
        "penalidad_paradas_prematuras": penalidad_paradas_prematuras,
        "penalidad_invalidez": penalidad_invalidez,
        "funcion_objetivo_total": funcion_objetivo_total,
        "fitness_total": fitness_total
    }

def obtener_clave_ordenamiento(resultado_evaluacion: Dict[str, Any]) -> Tuple[int, float, int, int]:
    """
    Retorna la tupla de prioridad para el ordenamiento lexicográfico estricto.
    """
    return (
        resultado_evaluacion["prioridad_factibilidad"],
        resultado_evaluacion["funcion_objetivo_total"],
        resultado_evaluacion["distancia_final"],
        resultado_evaluacion["tiempo_llegada"]
    )
