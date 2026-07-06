import pygame
import sys
import os

class VisualizadorLaberinto:
    def __init__(self, laberinto, fps=10):
        pygame.init()
        self.laberinto = laberinto
        self.fps = fps
        
        # Configuraciones de ventana
        info = pygame.display.Info()
        self.max_width = info.current_w - 100
        self.max_height = info.current_h - 100
        
        # Calcular tamaño de celda para que encaje
        self.cell_size = min(self.max_width // laberinto.columnas, self.max_height // laberinto.filas)
        self.cell_size = max(20, min(self.cell_size, 60))  # Limitar entre 20 y 60 px
        
        self.width = laberinto.columnas * self.cell_size
        self.height = laberinto.filas * self.cell_size
        
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Visualización del Algoritmo Genético")
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 28)
        
        # Cargar imágenes
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.img_suelo = self._cargar_y_escalar(os.path.join(base_dir, "img", "Suelo.png"), self.cell_size)
        self.img_muro = self._cargar_y_escalar(os.path.join(base_dir, "img", "Muro.png"), self.cell_size)
        self.img_robot = self._cargar_y_escalar(os.path.join(base_dir, "img", "Robot.png"), self.cell_size)
        
    def _cargar_y_escalar(self, ruta, size):
        try:
            img = pygame.image.load(ruta).convert_alpha()
            return pygame.transform.scale(img, (size, size))
        except Exception as e:
            print(f"Advertencia: No se pudo cargar {ruta}. Usando cuadrados de color.")
            surf = pygame.Surface((size, size))
            if "Muro" in ruta:
                surf.fill((100, 100, 100))
            elif "Robot" in ruta:
                surf.fill((255, 0, 0))
            else:
                surf.fill((200, 200, 200))
            return surf

    def _dibujar_laberinto(self):
        for i in range(self.laberinto.filas):
            for j in range(self.laberinto.columnas):
                x = j * self.cell_size
                y = i * self.cell_size
                
                if self.laberinto.matriz[i][j] == "X":
                    self.screen.blit(self.img_muro, (x, y))
                else:
                    self.screen.blit(self.img_suelo, (x, y))
                    
                    if self.laberinto.matriz[i][j] == "1":
                        s = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                        s.fill((0, 255, 0, 80))
                        self.screen.blit(s, (x, y))
                    elif self.laberinto.matriz[i][j] == "2":
                        s = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                        s.fill((0, 0, 255, 80))
                        self.screen.blit(s, (x, y))

    def _obtener_rotacion(self, direccion):
        # Asumimos que la imagen del Robot.png mira al Sur por defecto (como el agente inicial)
        # rotate rota en sentido antihorario
        rotaciones = {
            "S": 0,
            "E": 90,
            "N": 180,
            "O": -90
        }
        return rotaciones.get(direccion, 0)

    def animar_generacion(self, poblacion, generacion, mejor_funcion_objetivo):
        """
        Anima la ejecución de todos los individuos de la población a la vez.
        """
        longitud_cromosoma = poblacion.longitud_cromosoma 
        
        # Procesar eventos para evitar que la ventana se congele
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.cerrar()

        # Dibujamos en orden inverso para que el mejor se dibuje último (encima)
        individuos_ordenados = sorted(poblacion.individuos, key=lambda ind: ind.resultado["funcion_objetivo_total"], reverse=True)
        mejor_ind = individuos_ordenados[-1] if individuos_ordenados else None

        for t in range(longitud_cromosoma + 1):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.cerrar()

            self.screen.fill((0, 0, 0))
            self._dibujar_laberinto()
            
            for ind in individuos_ordenados:
                trayectoria = ind.resultado.get("trayectoria_matriz", [])
                direcciones = ind.resultado.get("direcciones_visitadas", [])
                
                if not trayectoria:
                    continue
                    
                if t < len(trayectoria):
                    fila, col = trayectoria[t]
                    direccion = direcciones[t] if t < len(direcciones) else "S"
                else:
                    fila, col = trayectoria[-1]
                    direccion = direcciones[-1] if direcciones else "S"
                
                x = col * self.cell_size
                y = fila * self.cell_size
                
                img_rotada = pygame.transform.rotate(self.img_robot, self._obtener_rotacion(direccion))
                
                # Si no es el mejor, podemos darle un poco de transparencia para no sobrecargar
                if ind != mejor_ind:
                    img_rotada.set_alpha(150)
                else:
                    img_rotada.set_alpha(255)
                    
                rect = img_rotada.get_rect(center=(x + self.cell_size//2, y + self.cell_size//2))
                self.screen.blit(img_rotada, rect.topleft)

            # Overlay de texto
            texto_gen = self.font.render(f"Generacion: {generacion}", True, (255, 255, 255))
            texto_fit = self.font.render(f"Mejor Objetivo: {mejor_funcion_objetivo}", True, (255, 255, 255))
            
            # Fondo oscuro semitransparente para el texto
            overlay = pygame.Surface((200, 70), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.screen.blit(overlay, (5, 5))
            
            self.screen.blit(texto_gen, (15, 15))
            self.screen.blit(texto_fit, (15, 45))

            pygame.display.flip()
            self.clock.tick(self.fps)

    def mantener_abierto(self):
        """Mantiene la ventana abierta al finalizar hasta que el usuario la cierre."""
        texto = self.font.render("Evolucion Terminada. Cierra la ventana para salir.", True, (255, 255, 255))
        overlay = pygame.Surface((self.width, 50), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.cerrar()
            
            self.screen.blit(overlay, (0, self.height - 50))
            self.screen.blit(texto, (20, self.height - 35))
            pygame.display.flip()
            self.clock.tick(5)

    def cerrar(self):
        pygame.quit()
        sys.exit()
