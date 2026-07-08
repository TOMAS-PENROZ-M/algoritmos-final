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
        rotaciones = {
            "S": 0,
            "E": 90,
            "N": 180,
            "O": -90
        }
        return rotaciones.get(direccion, 0)

    def iniciar_presentacion(self, historial_poblaciones, historial_mejor_objetivo, hitos):
        if not hitos:
            return

        indice_hito_actual = 0
        pausado = False
        t_frame = 0
        corriendo = True
        font_pequena = pygame.font.SysFont(None, 24)
        
        while corriendo:
            hito_actual = hitos[indice_hito_actual]
            gen = hito_actual["gen"]
            nombre_hito = hito_actual["nombre"]
            solo_campeon = hito_actual.get("solo_campeon", False)
            
            # Recuperar la población desde el diccionario de hitos clave
            poblacion = historial_poblaciones.get(gen)
            if not poblacion:
                print(f"Error: La generación {gen} no está en el historial.")
                break
                
            mejor_objetivo = historial_mejor_objetivo[gen]
            longitud_cromosoma = poblacion.longitud_cromosoma
            
            # 1. Manejo de Eventos
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    corriendo = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        pausado = not pausado
                    elif event.key == pygame.K_RIGHT:
                        indice_hito_actual = min(len(hitos) - 1, indice_hito_actual + 1)
                        t_frame = 0
                    elif event.key == pygame.K_LEFT:
                        indice_hito_actual = max(0, indice_hito_actual - 1)
                        t_frame = 0
                    elif event.key == pygame.K_UP:
                        self.fps = min(60, self.fps + 5)
                    elif event.key == pygame.K_DOWN:
                        self.fps = max(5, self.fps - 5)
                    elif event.key == pygame.K_r:
                        t_frame = 0
                    elif event.key == pygame.K_ESCAPE:
                        corriendo = False

            if not corriendo:
                break
                
            # 2. Renderizado de Gráficos
            self.screen.fill((0, 0, 0))
            self._dibujar_laberinto()
            
            individuos_ordenados = sorted(poblacion.individuos, key=lambda ind: ind.resultado["funcion_objetivo_total"], reverse=True)
            mejor_ind = individuos_ordenados[-1] if individuos_ordenados else None
            
            for ind in individuos_ordenados:
                if solo_campeon and ind != mejor_ind:
                    continue
                    
                trayectoria = ind.resultado.get("trayectoria_matriz", [])
                direcciones = ind.resultado.get("direcciones_visitadas", [])
                
                if not trayectoria:
                    continue
                    
                t_idx = min(t_frame, len(trayectoria) - 1)
                fila, col = trayectoria[t_idx]
                direccion = direcciones[t_idx] if t_idx < len(direcciones) else "S"
                
                x = col * self.cell_size
                y = fila * self.cell_size
                
                img_rotada = pygame.transform.rotate(self.img_robot, self._obtener_rotacion(direccion))
                
                if ind != mejor_ind:
                    img_rotada.set_alpha(150)
                else:
                    img_rotada.set_alpha(255)
                    
                rect = img_rotada.get_rect(center=(x + self.cell_size//2, y + self.cell_size//2))
                self.screen.blit(img_rotada, rect.topleft)

            # 3. Interfaz de Texto (Overlay)
            overlay = pygame.Surface((self.width, 100), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (0, 0))
            
            texto_hito = self.font.render(nombre_hito, True, (255, 255, 0))
            texto_obj = self.font.render(f"Mejor Objetivo Global: {mejor_objetivo}", True, (255, 255, 255))
            
            estado = f"Velocidad: {self.fps} FPS"
            if pausado:
                estado += " [EN PAUSA]"
                texto_estado = self.font.render(estado, True, (255, 100, 100))
            else:
                texto_estado = self.font.render(estado, True, (100, 255, 100))
                
            self.screen.blit(texto_hito, (15, 10))
            self.screen.blit(texto_obj, (15, 40))
            self.screen.blit(texto_estado, (15, 70))
            
            # Barra inferior de controles
            controles = "ESPACIO: Pausa | IZQ/DER: Cambiar Hito | ARRIBA/ABAJO: FPS | R: Repetir | ESC: Salir"
            texto_ctrl = font_pequena.render(controles, True, (200, 200, 200))
            
            overlay_ctrl = pygame.Surface((self.width, 30), pygame.SRCALPHA)
            overlay_ctrl.fill((0, 0, 0, 220))
            self.screen.blit(overlay_ctrl, (0, self.height - 30))
            self.screen.blit(texto_ctrl, (10, self.height - 25))

            pygame.display.flip()
            
            # 4. Lógica de avance de tiempo
            if not pausado and t_frame < longitud_cromosoma:
                t_frame += 1
                
            self.clock.tick(self.fps)
            
        self.cerrar()

    def cerrar(self):
        pygame.quit()
        sys.exit()
