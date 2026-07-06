# -*- coding: utf-8 -*-
"""
Módulo agente.py
Implementa la clase Agente que simula el movimiento de un individuo dentro del laberinto.
"""

from typing import List, Tuple

class Agente:
    """
    Clase que representa al agente explorador del laberinto.
    Mantiene su posición actual (fila, columna) y dirección actual (N, E, S, O).
    """
    
    DIRECCIONES = ["N", "E", "S", "O"]
    VECTORES = {
        "N": (-1, 0),
        "E": (0, 1),
        "S": (1, 0),
        "O": (0, -1)
    }

    def __init__(self, inicio: Tuple[int, int]):
        """
        Inicializa al agente en la posición inicial mirando hacia el Sur (S).
        """
        if not isinstance(inicio, tuple) or len(inicio) != 2:
            raise ValueError("La posición de inicio debe ser una tupla (fila, columna)")
            
        self.fila, self.columna = inicio
        self.direccion = "S"
        self.choques = 0
        
        # Historial de posiciones en coordenadas de matriz (fila, columna) de Python (0-indexado)
        self.trayectoria_matriz: List[Tuple[int, int]] = [(self.fila, self.columna)]
        
        # Historial de posiciones en coordenadas de auditoría (X, Y) = (columna + 1, fila + 1)
        self.trayectoria_auditoria: List[Tuple[int, int]] = [(self.columna + 1, self.fila + 1)]
        
        # Historial de direcciones visitadas (dirección después de cada paso)
        self.direcciones_visitadas: List[str] = [self.direccion]

    def ejecutar_cromosoma(self, cromosoma: List[str], laberinto) -> List[Tuple[int, int]]:
        """
        Procesa la lista de acciones (H, A, M, Q) en el laberinto dado.
        Retorna y guarda la trayectoria completa en coordenadas (X, Y) de auditoría (1-indexadas).
        """
        for gen in cromosoma:
            if gen == "H":
                # Giro horario
                idx = self.DIRECCIONES.index(self.direccion)
                self.direccion = self.DIRECCIONES[(idx + 1) % 4]
            elif gen == "A":
                # Giro antihorario
                idx = self.DIRECCIONES.index(self.direccion)
                self.direccion = self.DIRECCIONES[(idx - 1) % 4]
            elif gen == "M":
                # Intento de avance en la dirección actual
                d_fila, d_columna = self.VECTORES[self.direccion]
                nueva_fila = self.fila + d_fila
                nueva_columna = self.columna + d_columna
                
                if laberinto.dentro_limites(nueva_fila, nueva_columna) and not laberinto.es_muro(nueva_fila, nueva_columna):
                    self.fila = nueva_fila
                    self.columna = nueva_columna
                else:
                    self.choques += 1
            elif gen == "Q":
                # Permanece quieto y conserva dirección
                pass
            else:
                raise ValueError(f"Gen no válido detectado en el cromosoma: {gen}")
                
            # Registrar estado en cada paso
            self.trayectoria_matriz.append((self.fila, self.columna))
            self.trayectoria_auditoria.append((self.columna + 1, self.fila + 1))
            self.direcciones_visitadas.append(self.direccion)
            
        return self.trayectoria_auditoria
