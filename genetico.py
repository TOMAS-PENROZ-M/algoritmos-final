# -*- coding: utf-8 -*-
"""
Módulo genetico.py
Implementa las clases Individuo y Poblacion, operadores genéticos de cruzamiento,
mutación, selección por ranking geométrico y elitismo.
"""

import random
from typing import List, Tuple, Optional
from fitness import evaluar_cronograma

class Individuo:
    """
    Representa a un individuo en la población con su respectivo cromosoma (lista de acciones).
    Almacena los resultados de su evaluación en el laberinto.
    """
    
    def __init__(self, cromosoma: List[str]):
        self.cromosoma = list(cromosoma)
        self.resultado = {}

    def evaluar(self, laberinto) -> None:
        """
        Ejecuta el cromosoma del individuo y calcula su fitness y penalizaciones.
        """
        self.resultado = evaluar_cronograma(self.cromosoma, laberinto)

    @classmethod
    def crear_aleatorio(cls, longitud_cromosoma: int) -> 'Individuo':
        """
        Crea un individuo con un cromosoma generado aleatoriamente del alfabeto {H, A, M, Q}.
        """
        alfabeto = ["H", "A", "M", "Q"]
        cromosoma = [random.choice(alfabeto) for _ in range(longitud_cromosoma)]
        return cls(cromosoma)


def evaluar_individuo_helper(args) -> dict:
    """
    Función auxiliar a nivel de módulo para la evaluación paralela de un cromosoma.
    Debe estar a nivel de módulo para ser picklable por ProcessPoolExecutor.
    """
    cromosoma, laberinto = args
    return evaluar_cronograma(cromosoma, laberinto)


class Poblacion:
    """
    Representa la población de individuos en una generación específica.
    Permite evaluar, ordenar, seleccionar y reproducir individuos.
    """
    
    def __init__(self, tamano_poblacion: int, longitud_cromosoma: int, laberinto):
        """
        tamano_poblacion: Tamaño de la población (debe ser impar y >= 3)
        longitud_cromosoma: Longitud del cromosoma
        laberinto: Instancia del laberinto para evaluar los cromosomas
        """
        if tamano_poblacion < 3:
            raise ValueError("El tamaño de la población debe ser mayor o igual a 3.")
        if tamano_poblacion % 2 == 0:
            raise ValueError("El tamaño de la población debe ser un número impar para soportar elitismo y cruzamiento simétrico.")
            
        self.tamano_poblacion = tamano_poblacion
        self.longitud_cromosoma = longitud_cromosoma
        self.laberinto = laberinto
        self.individuos: List[Individuo] = [Individuo.crear_aleatorio(longitud_cromosoma) for _ in range(tamano_poblacion)]

    def evaluar_todos(self, executor=None) -> None:
        """
        Evalúa a todos los individuos de la población.
        Si se proporciona un executor (ProcessPoolExecutor), la evaluación se realiza en paralelo.
        """
        if executor is not None:
            cromosomas = [ind.cromosoma for ind in self.individuos]
            argumentos = [(c, self.laberinto) for c in cromosomas]
            resultados = list(executor.map(evaluar_individuo_helper, argumentos))
            for ind, res in zip(self.individuos, resultados):
                ind.resultado = res
        else:
            for ind in self.individuos:
                ind.evaluar(self.laberinto)
                
        self.ordenar_poblacion()

    def ordenar_poblacion(self) -> None:
        """
        Ordena la población de mejor a peor usando el ordenamiento lexicográfico estricto.
        """
        from fitness import obtener_clave_ordenamiento
        self.individuos.sort(key=lambda ind: obtener_clave_ordenamiento(ind.resultado))

    def seleccionar_por_ranking_geometrico(self, presion_selectiva: float) -> Individuo:
        """
        Selecciona un individuo usando la probabilidad acumulada de Ranking Geométrico.
        """
        denominador_ranking = 1.0 - (1.0 - presion_selectiva) ** self.tamano_poblacion
        probabilidad_aleatoria = random.random()
        
        for idx in range(self.tamano_poblacion):
            i = idx + 1
            probabilidad_acumulada = (1.0 - (1.0 - presion_selectiva) ** i) / denominador_ranking
            if probabilidad_aleatoria <= probabilidad_acumulada:
                return self.individuos[idx]
                
        return self.individuos[-1]  # Retorna el peor como salvaguarda

    def generar_siguiente_generacion(self, presion_selectiva: float, prob_mutacion: float, mejor_global_ind: Individuo) -> 'Poblacion':
        """
        Crea la población de la siguiente generación preservando al mejor_global_ind intacto (elitismo)
        y generando tamano_poblacion - 1 descendientes mediante selección, cruzamiento de un punto y mutación por gen.
        """
        # Elitismo: El mejor cromosoma global pasa intacto
        elite = Individuo(list(mejor_global_ind.cromosoma))
        nuevos_individuos: List[Individuo] = [elite]
        
        # Generar tamano_poblacion - 1 descendientes
        cant_descendientes = self.tamano_poblacion - 1
        parejas_necesarias = cant_descendientes // 2
        
        for _ in range(parejas_necesarias):
            padre1 = self.seleccionar_por_ranking_geometrico(presion_selectiva)
            padre2 = self.seleccionar_por_ranking_geometrico(presion_selectiva)
            
            # Cruzamiento
            hijo1, hijo2 = cruzar(padre1, padre2)
            
            # Mutación por gen
            hijo1 = mutar_individuo(hijo1, prob_mutacion)
            hijo2 = mutar_individuo(hijo2, prob_mutacion)
            
            nuevos_individuos.extend([hijo1, hijo2])
            
        nueva_pob = Poblacion(self.tamano_poblacion, self.longitud_cromosoma, self.laberinto)
        nueva_pob.individuos = nuevos_individuos
        return nueva_pob


def cruzar(padre1: Individuo, padre2: Individuo) -> Tuple[Individuo, Individuo]:
    """
    Realiza cruzamiento obligatorio de un punto en un corte aleatorio.
    """
    longitud = len(padre1.cromosoma)
    if longitud < 2:
        return Individuo(list(padre1.cromosoma)), Individuo(list(padre2.cromosoma))
        
    punto_cruce = random.randint(1, longitud - 1)
    cromo_hijo1 = padre1.cromosoma[:punto_cruce] + padre2.cromosoma[punto_cruce:]
    cromo_hijo2 = padre2.cromosoma[:punto_cruce] + padre1.cromosoma[punto_cruce:]
    
    return Individuo(cromo_hijo1), Individuo(cromo_hijo2)


def mutar_individuo(individuo: Individuo, prob_mutacion: float) -> Individuo:
    """
    Aplica mutación independiente por gen con probabilidad prob_mutacion.
    Si un gen muta, se reemplaza obligatoriamente por una de las otras tres acciones restantes de forma uniforme.
    """
    alfabeto = {"H", "A", "M", "Q"}
    nuevo_cromosoma = []
    
    for gen_actual in individuo.cromosoma:
        if random.random() < prob_mutacion:
            opciones = list(alfabeto - {gen_actual})
            nuevo_g = random.choice(opciones)
            nuevo_cromosoma.append(nuevo_g)
        else:
            nuevo_cromosoma.append(gen_actual)
            
    return Individuo(nuevo_cromosoma)
