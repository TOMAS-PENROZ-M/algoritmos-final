import csv

class Laberinto:

    SIMBOLOS_VALIDOS = {"0", "1", "2", "X"}

    def __init__(self, ruta_csv):

        self.matriz = self._cargar_csv(ruta_csv)
        if not self.matriz or not self.matriz[0]:
            raise ValueError("El archivo CSV está vacío o corrupto.")

        self.filas = len(self.matriz)
        self.columnas = len(self.matriz[0])
        self.inicio = None
        self.meta = None
        self._validar()

    def _cargar_csv(self, ruta_csv):
        matriz = []

        with open(ruta_csv, newline='', encoding='utf-8') as archivo:

            lector = csv.reader(archivo)

            for fila in lector:
                matriz.append([celda.strip() for celda in fila])

        return matriz
    
    def _validar(self):

        self._validar_rectangular()
        self._validar_simbolos()
        self._validar_bordes()
        self._buscar_inicio_meta()
        self._validar_posiciones()
        self._validar_zona_despejada()

    def _validar_rectangular(self):

        largo = len(self.matriz[0])

        for fila in self.matriz:
            if len(fila) != largo:
                raise ValueError("El laberinto no es rectangular.")
            
    def _validar_simbolos(self):

        for fila in self.matriz:

            for celda in fila:

                if celda not in self.SIMBOLOS_VALIDOS:
                    raise ValueError(f"Sibolo invalido: {celda}")
                
    def _validar_bordes(self):

        for j in range(self.columnas):

            if self.matriz[0][j] != "X":
                raise ValueError("La primera fila debe ser completamente muro.")
            
            if self.matriz[self.filas - 1][j] != "X":
                raise ValueError("La última fila debe ser completamente muro.")
            
        for i in range(self.filas):

            if self.matriz[i][0] != "X":
                raise ValueError("La primera columna debe ser completamente muro.")
            
            if self.matriz[i][self.columnas - 1] != "X":
                raise ValueError("La última columna debe ser completamente muro.")
            
    def _buscar_inicio_meta(self):

        inicios = []
        metas = []

        for i in range(self.filas):

            for j in range(self.columnas):

                if self.matriz[i][j] == "1":
                    inicios.append((i, j))

                elif self.matriz[i][j] == "2":
                    metas.append((i, j))

        if len(inicios) != 1:
            raise ValueError("Debe existir exactamente una salida")
        
        if len(metas) != 1:
            raise ValueError("Debe existir exactamente una meta")
        
        self.inicio = inicios[0]
        self.meta = metas[0]

    def _validar_posiciones(self):

        if self.inicio[0] != 1:
            raise ValueError(
                "La salida debe estar en la primera fila interior."
            )

        if self.meta[0] != self.filas - 2:
            raise ValueError(
                "La meta debe estar en la última fila interior."
            )
        
    def _validar_zona_despejada(self):

        for punto in [self.inicio, self.meta]:

            i, j = punto

            for di in (-1, 0, 1):

                for dj in (-1, 0, 1):

                    if di == 0 and dj == 0:
                        continue

                    ni = i + di
                    nj = j + dj

                    if 1 <= ni < self.filas - 1 and 1 <= nj < self.columnas - 1:

                        if self.matriz[ni][nj] == "X":
                            raise ValueError("La salida y la meta deben tener sus vecinos interiores libres")
    
    def es_muro(self, fila, columna):
        return self.matriz[fila][columna] == "X"
    
    def dentro_limites(self, fila, columna):
        return 0 <= fila < self.filas and 0 <= columna < self.columnas
    
    def mostrar(self):
        for fila in self.matriz:
            print(" ".join(fila))