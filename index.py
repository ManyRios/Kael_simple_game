import pygame
import sys
import random
import math

# Levels
LEVELS = {
  1: "111011121110321133011115",
  2: "1104011211003300330401115",
  3: "112004300330233003300441115",
  4: "1020330403304033020330405",
  5: "1104411033233044110332335"
}

pygame.init()
ANCHO_PANTALLA, ALTO_PANTALLA = 800, 600
PANTALLA = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("Ecos de la Oscuridad - Nivel 1")

AZUL_OSCURO = (10, 10, 25)
GRIS_HUESO = (160, 160, 145)
AZUL_NOSTALGIA = (50, 100, 255)
DORADO_FELICIDAD = (255, 200, 50)
ROJO_VIDA = (200, 30, 30)
MORADO_ENEMIGO = (60, 20, 80)

# Fonts
fuente_botones = pygame.font.SysFont(None, 35, bold=True)
fuente_titulo = pygame.font.SysFont(None, 60, bold=True)
fuente_pau = pygame.font.SysFont(None, 28, bold=True)

def dibujar_texto_centrado(texto, fuente, color, superficie, rect_destino):
    img = fuente.render(texto, True, color)
    superficie.blit(img, img.get_rect(center=rect_destino.center))

def dibujar_kael(superficie, x, y, vida):
    s = pygame.Surface((60, 85), pygame.SRCALPHA)
    pygame.draw.rect(s, (30, 30, 30), (5, 0, 50, 35)) 
    pygame.draw.rect(s, (180, 170, 150), (10, 10, 40, 25)) 
    pygame.draw.rect(s, (10, 10, 10), (15, 22, 10, 2)) 
    pygame.draw.rect(s, (10, 10, 10), (35, 22, 10, 2))
    pygame.draw.rect(s, (15, 15, 15), (10, 35, 40, 30)) 
    superficie.blit(s, (x, y))
    
    pygame.draw.rect(superficie, (40, 40, 40), (x, y - 15, 60, 8))
    ancho_v = max(0, (vida / 100) * 60) # Evita anchos negativos
    pygame.draw.rect(superficie, ROJO_VIDA, (x, y - 15, ancho_v, 8))

class Enemigo:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 55, 55)
        self.direccion = 1
        self.velocidad = 2
        self.activo = True

    def actualizar(self):
        if self.activo:
            self.rect.x += self.velocidad * self.direccion
            # Límites de patrulla
            if self.rect.x > 1800 or self.rect.x < 800:
                self.direccion *= -1

    def dibujar(self, superficie, offset_x):
        if self.activo:
            rx = self.rect.x - offset_x
            pygame.draw.rect(superficie, MORADO_ENEMIGO, (rx, self.rect.y, 55, 55), border_radius=8)
            pygame.draw.circle(superficie, (255, 0, 0), (rx + 15, self.rect.y + 20), 4)
            pygame.draw.circle(superficie, (255, 0, 0), (rx + 40, self.rect.y + 20), 4)

class Vela:
    def __init__(self, x, y=510):
        self.rect = pygame.Rect(x, y, 15, 40)
        self.activo = True
        self.timer_llama = random.uniform(0, 5)
        self.tipo = random.choices([0, 1, 2], weights=[40, 40, 20])[0]
        self.color = AZUL_NOSTALGIA if self.tipo == 0 else (GRIS_HUESO if self.tipo == 1 else DORADO_FELICIDAD)

    def dibujar(self, superficie, offset_x):
        if self.activo:
            rx = self.rect.x - offset_x
            pygame.draw.rect(superficie, (200, 200, 190), (rx, self.rect.y, 15, 40))
            self.timer_llama += 0.2
            osc = math.sin(self.timer_llama) * 3
            pygame.draw.ellipse(superficie, self.color, (rx + 1, self.rect.y - 12 + osc, 13, 16))

class Puerta:
    def __init__(self, x):
        self.rect = pygame.Rect(x, 400, 80, 150)
        self.abierta = False
    def dibujar(self, superficie, offset_x):
        color = GRIS_HUESO if self.abierta else (40, 40, 45)
        pygame.draw.rect(superficie, color, (self.rect.x - offset_x, self.rect.y, 80, 150))

MENU, SELECCION_PARTIDA, SELECCION_DIFICULTAD, JUGANDO, PAUSA, COMPLETADO = "menu", "partida", "dif", "jugando", "pausa", "completado"
estado_actual = MENU
dedos_activos = {}
vida_kael = 100
nivel_actual = 1
estado_emocional = 'normal'

def cargar_nivel(id_n):
    global pos_x, pos_y, recuerdos, esta_saltando, vel_y, velas, puerta, camara_x, fondo, enemigos, vida_kael, estado_emocional
    pos_x, pos_y, recuerdos, esta_saltando, vel_y, camara_x, vida_kael = 100, 465, 0, False, 0, 0, 100
    velas, enemigos, fondo = [], [], []
    estado_emocional = 'normal'

    if id_n not in LEVELS:
        print("¡Juego Completado!") 
        estado_actual = MENU

    mapa = LEVELS[id_n]
    ancho_bloque = 150

    for i, char in enumerate(mapa):
        x = i * ancho_bloque
        
        if char == "1":
            fondo.append({"rect": pygame.Rect(x, 550, ancho_bloque, 50), "color": (30, 30, 50)})
        
        elif char == "2":
            velas.append(Vela(x, 510))
            fondo.append({"rect": pygame.Rect(x, 550, ancho_bloque, 50), "color": (30, 30, 50)})
            
        elif char == "3":
            fondo.append({"rect": pygame.Rect(x, 400, ancho_bloque, 20), "color": (60, 60, 80)})
            
        elif char == "4":
            enemigos.append(Enemigo(x, 495))
            fondo.append({"rect": pygame.Rect(x, 550, ancho_bloque, 50), "color": (30, 30, 50)})
            
        elif char == "5":
            puerta = Puerta(x)
            fondo.append({"rect": pygame.Rect(x, 550, ancho_bloque, 50), "color": (30, 30, 50)})

        enemigos = [Enemigo(900, 495), Enemigo(1700, 495)]

btn_izq = pygame.Rect(30, 450, 100, 100)
btn_der = pygame.Rect(150, 450, 100, 100)
btn_salto = pygame.Rect(670, 450, 100, 100)
btn_pausa_trigger = pygame.Rect(680, 20, 100, 40)

btn_centrado = pygame.Rect(300, 250, 200, 60)
btn_inferior = pygame.Rect(300, 350, 200, 60)
btn_partida_1 = pygame.Rect(300, 200, 200, 60)
btn_dif_facil = pygame.Rect(300, 200, 200, 60)
btn_dif_normal = pygame.Rect(300, 300, 200, 60)
btn_abrir = pygame.Rect(320, 460, 160, 80)

cargar_nivel(nivel_actual)
reloj = pygame.time.Clock()

while True:
    PANTALLA.fill(AZUL_OSCURO)
    pos_mouse = pygame.mouse.get_pos()
    evento_click = False
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        
        if evento.type == pygame.MOUSEBUTTONDOWN:
            evento_click = True

    if estado_actual == MENU:
        color_filtro = None
        mult_vel, mult_salto = 1.0, 1.0

        dibujar_texto_centrado("ECOS DE LA OSCURIDAD", fuente_titulo, GRIS_HUESO, PANTALLA, pygame.Rect(0, 100, 800, 100))
        pygame.draw.rect(PANTALLA, (40, 40, 50), btn_centrado, border_radius=10)
        dibujar_texto_centrado("INICIAR", fuente_botones, GRIS_HUESO, PANTALLA, btn_centrado)
        pygame.draw.rect(PANTALLA, (60, 40, 40), btn_inferior, border_radius=10)
        dibujar_texto_centrado("SALIR", fuente_botones, GRIS_HUESO, PANTALLA, btn_inferior)
        if pygame.mouse.get_pressed()[0]:
            if btn_centrado.collidepoint(pos_mouse):
                cargar_nivel(nivel_actual)
                estado_actual = JUGANDO
                pygame.time.delay(200)
        if evento_click:
            if btn_centrado.collidepoint(pos_mouse): estado_actual = SELECCION_DIFICULTAD
            if btn_inferior.collidepoint(pos_mouse): pygame.quit(); sys.exit()

    elif estado_actual == SELECCION_PARTIDA:
        dibujar_texto_centrado("SELECCIONAR PARTIDA", fuente_botones, GRIS_HUESO, PANTALLA, pygame.Rect(0, 100, 800, 100))
        pygame.draw.rect(PANTALLA, (50, 50, 70), btn_partida_1, border_radius=10)
        dibujar_texto_centrado("PARTIDA 1", fuente_botones, GRIS_HUESO, PANTALLA, btn_partida_1)
        if evento_click and btn_partida_1.collidepoint(pos_mouse): estado_actual = SELECCION_DIFICULTAD

    elif estado_actual == SELECCION_DIFICULTAD:
        dibujar_texto_centrado("NIVEL " + str(nivel_actual), fuente_botones, GRIS_HUESO, PANTALLA, pygame.Rect(0, 100, 800, 100))

        pygame.draw.rect(PANTALLA, (60, 40, 40), btn_dif_normal, border_radius=10)
        dibujar_texto_centrado("COMENZAR", fuente_botones, GRIS_HUESO, PANTALLA, btn_dif_normal)
        """dibujar_texto_centrado("DIFICULTAD", fuente_botones, GRIS_HUESO, PANTALLA, pygame.Rect(0, 100, 800, 100))
        pygame.draw.rect(PANTALLA, (40, 60, 40), btn_dif_facil, border_radius=10)
        dibujar_texto_centrado("FÁCIL", fuente_botones, GRIS_HUESO, PANTALLA, btn_dif_facil)
        pygame.draw.rect(PANTALLA, (60, 40, 40), btn_dif_normal, border_radius=10)
        dibujar_texto_centrado("NORMAL", fuente_botones, GRIS_HUESO, PANTALLA, btn_dif_normal)"""
    
        if evento_click and (btn_dif_facil.collidepoint(pos_mouse) or btn_dif_normal.collidepoint(pos_mouse)):
            cargar_nivel(nivel_actual)
            estado_actual = JUGANDO 
    
    elif estado_actual == COMPLETADO:
        dibujar_texto_centrado("FELICIDADES JUEGO COMPLETADO!", fuente_titulo, GRIS_HUESO, PANTALLA, pygame.Rect(0, 100, 800, 100))
        pygame.draw.rect(PANTALLA, (60, 40, 40), btn_dif_normal, border_radius=10)
        dibujar_texto_centrado("VOLVER A JUGAR", fuente_botones, GRIS_HUESO, PANTALLA, btn_dif_normal)
        if evento_click and (btn_dif_facil.collidepoint(pos_mouse) or btn_dif_normal.collidepoint(pos_mouse)):
            estado_actual = MENU 
  

    elif estado_actual == JUGANDO:
        color_filtro = None
        mult_vel, mult_salto = 1.0, 1.0
        
        if estado_emocional == 'nostalgia':
            color_filtro = (0, 50, 150, 60)
            mult_salto = 0.6
        elif estado_emocional == 'culpa':
            color_filtro = (50, 50, 50, 100)
            mult_vel = 0.5
            mult_salto = 1.1
        elif estado_emocional == 'felicidad':
            color_filtro = (255, 255, 100, 40)
            mult_vel = 1.6
            mult_salto = 1.5

        m_izq = pygame.key.get_pressed()[pygame.K_LEFT] or (pygame.mouse.get_pressed()[0] and btn_izq.collidepoint(pos_mouse))
        m_der = pygame.key.get_pressed()[pygame.K_RIGHT] or (pygame.mouse.get_pressed()[0] and btn_der.collidepoint(pos_mouse))
        m_salto = pygame.key.get_pressed()[pygame.K_SPACE] or pygame.key.get_pressed()[pygame.K_UP] or (pygame.mouse.get_pressed()[0] and btn_salto.collidepoint(pos_mouse))

        if m_izq: pos_x -= 6
        if m_der: pos_x += 6
        
        kael_rect = pygame.Rect(pos_x, pos_y, 60, 85)
        cabeza_rect = pygame.Rect(pos_x + 10, pos_y, 40, 10)
        pies_rect = pygame.Rect(pos_x + 15, pos_y + 75, 30, 15)
        toca_plataforma = False
        en_suelo = False
        toca_piso_base = pos_y >= 465

        toca_suelo_esta_vez = False

        if vel_y >= 0:
            for p in fondo:
                if pies_rect.colliderect(p["rect"]):
                    if pos_y + 70 <= p["rect"].top:
                        pos_y = p["rect"].top - 85
                        vel_y = 0
                        esta_saltando = False
                        toca_suelo_esta_vez = True
                        break

        en_suelo = toca_suelo_esta_vez

        if not en_suelo:
            pos_y += vel_y
            vel_y += 1
        elif m_salto and not esta_saltando:
            esta_saltando = True
            vel_y = -18 * mult_salto

        if vel_y < 0:
            for p in fondo:
                if cabeza_rect.colliderect(p["rect"]):
                    vel_y = 0
                    pos_y = p["rect"].bottom
                    break

        if pos_y > ALTO_PANTALLA:
            cargar_nivel(nivel_actual)

        camara_x += (pos_x - camara_x - 400) * 0.05

        pygame.draw.rect(PANTALLA, (5, 5, 10), (0 - camara_x, 550, 4000, 50))
        for p in fondo:
            if kael_rect.colliderect(p["rect"]) and pos_y + 85 <= p["rect"].top + 20:
                pos_y = p["rect"].top - 85
                esta_saltando = False
                vel_y = 0
            rd = p["rect"].copy(); rd.x -= camara_x
            pygame.draw.rect(PANTALLA, p["color"], rd, border_radius=5)
        
        puerta.dibujar(PANTALLA, camara_x)
             
        for e in enemigos:
            if e.activo:
                e.actualizar()
                e.dibujar(PANTALLA, camara_x)
                if kael_rect.colliderect(e.rect):
                    if vel_y > 0 and (kael_rect.bottom < e.rect.centery + 10):
                        e.activo = False; vel_y = -12
                    else:
                        vida_kael -= 2
                        if vida_kael < 0: cargar_nivel(nivel_actual)

        dibujar_kael(PANTALLA, pos_x - camara_x, pos_y, vida_kael)

        for v in velas:
            v.dibujar(PANTALLA, camara_x)
            if v.activo and kael_rect.colliderect(v.rect):
                v.activo = False; recuerdos += 1
                if v.tipo == 0: estado_emocional = 'nostalgia'
                elif v.tipo == 1: estado_emocional = 'culpa'
                else: estado_emocional = 'felicidad'

        if color_filtro:
            filtro = pygame.Surface((ANCHO_PANTALLA, ALTO_PANTALLA), pygame.SRCALPHA)
            filtro.fill(color_filtro)
            PANTALLA.blit(filtro, (0,0))


        for b, t, act in [(btn_izq, "<", m_izq), (btn_der, ">", m_der), (btn_salto, "UP", m_salto)]:
            col = (255, 255, 255, 80) if act else (255, 255, 255, 30)
            pygame.draw.rect(PANTALLA, col, b, border_radius=50, width=2)
            dibujar_texto_centrado(t, fuente_botones, GRIS_HUESO, PANTALLA, b)

        distancia_puerta = abs(pos_x - puerta.rect.x)
        if distancia_puerta < 100 and recuerdos > 0:
            pygame.draw.rect(PANTALLA, ROJO_VIDA, btn_abrir, border_radius=20)
            dibujar_texto_centrado("SIGUIENTE", fuente_botones, GRIS_HUESO, PANTALLA, btn_abrir)
            if evento_click and btn_abrir.collidepoint(pos_mouse):
                puerta.abierta = True 
                if nivel_actual == 5: 
                    nivel_actual = 1
                    estado_actual = COMPLETADO
                else: 
                    nivel_actual += 1
                    cargar_nivel(nivel_actual)
                    estado_actual = SELECCION_DIFICULTAD

        pygame.draw.rect(PANTALLA, (40, 40, 50), btn_pausa_trigger, border_radius=8)
        dibujar_texto_centrado("MENU", fuente_pau, GRIS_HUESO, PANTALLA, btn_pausa_trigger)
        if evento_click and btn_pausa_trigger.collidepoint(pos_mouse): estado_actual = MENU

    pygame.display.flip()
    reloj.tick(60)