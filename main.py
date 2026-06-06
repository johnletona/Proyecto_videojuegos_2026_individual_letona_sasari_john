import pygame
import sys

pygame.init()

ANCHO_PANTALLA = 800
ALTO_PANTALLA = 450
pantalla = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
pygame.display.set_caption("Cursed Katana")
reloj = pygame.time.Clock()

fuente_titulo = pygame.font.SysFont("comicsansms", 50, bold=True)
fuente_botones = pygame.font.SysFont("comicsansms", 25)
fuente_hud = pygame.font.SysFont("comicsansms", 20, bold=True)
fuente_controles = pygame.font.SysFont("comicsansms", 14, bold=True)

COLOR_EFECTO = (14, 165, 233)
COLOR_ENEMIGO = (239, 68, 68)
COLOR_META = (34, 197, 94)
COLOR_TEXTO = (241, 245, 249)
COLOR_BOTON = (30, 41, 59)
COLOR_HOVER = (51, 65, 85)
COLOR_GRIS_CONTROLES = (148, 163, 184)

GRAVEDAD = 0.8

try:
    imagen_menu = pygame.image.load("menu_fondo.png").convert()
    imagen_menu = pygame.transform.scale(imagen_menu, (ANCHO_PANTALLA, ALTO_PANTALLA))

    imagen_fondo = pygame.image.load("fondo.png").convert()
    imagen_fondo = pygame.transform.scale(imagen_fondo, (ANCHO_PANTALLA, ALTO_PANTALLA))

    imagen_suelo = pygame.image.load("piso.png").convert_alpha()
except pygame.error as e:
    print(f"Error cargando las imágenes de escenario: {e}")
    imagen_menu = None
    imagen_fondo = None
    imagen_suelo = None


class Jugador:
    def __init__(self):
        self.ancho = 32
        self.alto = 50

        self.x = 100
        self.y = 200
        self.vel_x = 0
        self.vel_y = 0
        self.velocidad = 6
        self.fuerza_salto = -14
        self.en_suelo = False
        self.mirando_derecha = True
        self.atacando = False
        self.tiempo_ataque = 0
        self.duracion_ataque = 10
        self.recibiendo_dano = False
        self.tiempo_dano = 0

        self.vidas = 3

        self.lista_sprites_idle = []
        self.indice_sprite = 0
        self.velocidad_animacion = 0.15

        try:
            for i in range(1, 11):
                ruta = f"idle/spr_idle_{i}.png"
                img = pygame.image.load(ruta).convert_alpha()
                img_escalada = pygame.transform.scale(img, (self.ancho, self.alto))
                self.lista_sprites_idle.append(img_escalada)
        except pygame.error as e:
            print(f"Error cargando la secuencia de sprites en 'idle/': {e}")

    def manejar_input(self):
        teclas = pygame.key.get_pressed()
        if not self.recibiendo_dano:
            self.vel_x = 0
            if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
                self.vel_x = -self.velocidad
                self.mirando_derecha = False
            if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
                self.vel_x = self.velocidad
                self.mirando_derecha = True
            if (teclas[pygame.K_w] or teclas[pygame.K_UP]) and self.en_suelo:
                self.vel_y = self.fuerza_salto
                self.en_suelo = False
            if teclas[pygame.K_j] and not self.atacando:
                self.atacando = True
                self.tiempo_ataque = self.duracion_ataque

    def actualizar(self, plataformas, ancho_mundo):
        self.vel_y += GRAVEDAD

        self.x += self.vel_x
        rect_futuro_x = pygame.Rect(self.x, self.y, self.ancho, self.alto)
        for plat in plataformas:
            if rect_futuro_x.colliderect(plat):
                if self.vel_x > 0: self.x = plat.left - self.ancho
                if self.vel_x < 0: self.x = plat.right

        self.y += self.vel_y
        self.en_suelo = False
        rect_futuro_y = pygame.Rect(self.x, self.y, self.ancho, self.alto)
        for plat in plataformas:
            if rect_futuro_y.colliderect(plat):
                if self.vel_y > 0:
                    self.y = plat.top - self.alto
                    self.vel_y = 0
                    self.en_suelo = True
                elif self.vel_y < 0:
                    self.y = plat.bottom
                    self.vel_y = 0

        if self.atacando:
            self.tiempo_ataque -= 1
            if self.tiempo_ataque <= 0: self.atacando = False
        if self.recibiendo_dano:
            self.tiempo_dano -= 1
            if self.tiempo_dano <= 0: self.recibiendo_dano = False

        if self.x < 0: self.x = 0
        if self.x > ancho_mundo - self.ancho: self.x = ancho_mundo - self.ancho

        if len(self.lista_sprites_idle) > 0:
            self.indice_sprite += self.velocidad_animacion
            if self.indice_sprite >= 10:
                self.indice_sprite = 0

    def recibir_dano(self, origen_x):
        if not self.recibiendo_dano:
            self.recibiendo_dano = True
            self.vidas -= 1
            self.tiempo_dano = 15
            direccion = 1 if self.x > origen_x else -1
            self.vel_x = direccion * 8
            self.vel_y = -6

    def obtener_rect(self):
        return pygame.Rect(self.x, self.y, self.ancho, self.alto)

    def dibujar(self, superficie, camara_x):
        if len(self.lista_sprites_idle) > 0:
            frame_actual = self.lista_sprites_idle[int(self.indice_sprite)]
            if not self.mirando_derecha:
                sprite_volteado = pygame.transform.flip(frame_actual, True, False)
                superficie.blit(sprite_volteado, (self.x - camara_x, self.y))
            else:
                superficie.blit(frame_actual, (self.x - camara_x, self.y))
        else:
            pygame.draw.rect(superficie, (241, 245, 249), pygame.Rect(self.x - camara_x, self.y, self.ancho, self.alto))

        if self.atacando:
            ancho_espada = 40
            alto_espada = 15
            espada_x = self.x + self.ancho + 5 if self.mirando_derecha else self.x - ancho_espada - 5
            espada_y = self.y + self.alto // 3

            rect_espada_real = pygame.Rect(espada_x, espada_y, ancho_espada, alto_espada)
            rect_espada_pantalla = pygame.Rect(espada_x - camara_x, espada_y, ancho_espada, alto_espada)
            pygame.draw.rect(superficie, COLOR_EFECTO, rect_espada_pantalla, border_radius=8)
            return rect_espada_real
        return None


class Enemigo:
    def __init__(self, x, y):
        self.ancho = 32
        self.alto = 50
        self.x = x
        self.y = y - self.alto
        self.vel_x = 0
        self.vel_y = 0
        self.velocidad = 2.5
        self.recibiendo_dano = False
        self.tiempo_dano = 0
        self.vidas = 2

    def perseguir(self, jugador_x):
        if not self.recibiendo_dano:
            distancia = jugador_x - self.x
            if abs(distancia) < 300:
                self.vel_x = self.velocidad if distancia > 0 else -self.velocidad
            else:
                self.vel_x = 0

    def actualizar(self, plataformas):
        self.vel_y += GRAVEDAD
        self.x += self.vel_x
        self.y += self.vel_y

        if self.recibiendo_dano:
            self.tiempo_dano -= 1
            if self.tiempo_dano <= 0: self.recibiendo_dano = False

        rect_actual = pygame.Rect(self.x, self.y, self.ancho, self.alto)
        for plat in plataformas:
            if rect_actual.colliderect(plat):
                if self.vel_y > 0:
                    self.y = plat.top - self.alto
                    self.vel_y = 0

    def recibir_dano(self, origen_x):
        if not self.recibiendo_dano:
            self.recibiendo_dano = True
            self.vidas -= 1
            self.tiempo_dano = 18
            direccion = 1 if self.x > origen_x else -1
            self.vel_x = direccion * 10
            self.vel_y = -5

    def obtener_rect(self):
        return pygame.Rect(self.x, self.y, self.ancho, self.alto)

    def dibujar(self, superficie, camara_x):
        rect_pantalla = pygame.Rect(self.x - camara_x, self.y, self.ancho, self.alto)
        pygame.draw.rect(superficie, COLOR_ENEMIGO, rect_pantalla, border_radius=4)


def cargar_nivel(numero_nivel):
    plataformas = []
    enemigos = []
    meta = None
    ancho_mundo = 2500

    if numero_nivel == 1:
        plataformas.append(pygame.Rect(0, 400, 800, 50))
        plataformas.append(pygame.Rect(950, 400, 600, 50))
        plataformas.append(pygame.Rect(1200, 300, 200, 20))
        plataformas.append(pygame.Rect(1700, 400, 800, 50))
        enemigos.append(Enemigo(600, 400))
        enemigos.append(Enemigo(1300, 300))
        enemigos.append(Enemigo(1900, 400))
        meta = pygame.Rect(2400, 320, 40, 80)

    elif numero_nivel == 2:
        ancho_mundo = 3000
        plataformas.append(pygame.Rect(0, 400, 500, 50))
        plataformas.append(pygame.Rect(600, 320, 150, 20))
        plataformas.append(pygame.Rect(850, 250, 150, 20))
        plataformas.append(pygame.Rect(1100, 350, 800, 100))
        plataformas.append(pygame.Rect(2000, 400, 1000, 50))
        enemigos.append(Enemigo(1200, 350))
        enemigos.append(Enemigo(1500, 350))
        enemigos.append(Enemigo(2300, 400))
        meta = pygame.Rect(2900, 320, 40, 80)

    elif numero_nivel == 3:
        ancho_mundo = 3200
        plataformas.append(pygame.Rect(0, 400, 400, 50))
        plataformas.append(pygame.Rect(500, 300, 120, 20))
        plataformas.append(pygame.Rect(700, 220, 120, 20))
        plataformas.append(pygame.Rect(900, 150, 120, 20))
        plataformas.append(pygame.Rect(1100, 250, 250, 20))
        plataformas.append(pygame.Rect(1450, 350, 600, 100))
        plataformas.append(pygame.Rect(2200, 280, 200, 20))
        plataformas.append(pygame.Rect(2500, 400, 700, 50))
        enemigos.append(Enemigo(1150, 250))
        enemigos.append(Enemigo(1500, 350))
        enemigos.append(Enemigo(1800, 350))
        enemigos.append(Enemigo(2600, 400))
        enemigos.append(Enemigo(2800, 400))
        meta = pygame.Rect(3100, 320, 40, 80)

    return plataformas, enemigos, meta, ancho_mundo


estado_juego = "MENU"
nivel_actual = 1
plataformas, enemigos, meta, ANCHO_MUNDO = cargar_nivel(nivel_actual)
jugador = Jugador()
camara_x = 0

rect_btn_iniciar = pygame.Rect(ANCHO_PANTALLA // 2 - 100, 220, 200, 50)
rect_btn_salir = pygame.Rect(ANCHO_PANTALLA // 2 - 100, 300, 200, 50)

ejecutando = True
while ejecutando:
    pos_mouse = pygame.mouse.get_pos()
    click_detectado = False

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
        if evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                click_detectado = True

    if estado_juego == "MENU":
        if imagen_menu:
            pantalla.blit(imagen_menu, (0, 0))
        else:
            pantalla.fill((15, 23, 42))

        texto_tit = fuente_titulo.render("CURSED KATANA", True, COLOR_TEXTO)
        pantalla.blit(texto_tit, (ANCHO_PANTALLA // 2 - texto_tit.get_width() // 2, 70))

        if rect_btn_iniciar.collidepoint(pos_mouse):
            pygame.draw.rect(pantalla, COLOR_HOVER, rect_btn_iniciar, border_radius=8)
            if click_detectado:
                jugador = Jugador()
                nivel_actual = 1
                plataformas, enemigos, meta, ANCHO_MUNDO = cargar_nivel(nivel_actual)
                estado_juego = "JUEGO"
        else:
            pygame.draw.rect(pantalla, COLOR_BOTON, rect_btn_iniciar, border_radius=8)

        if rect_btn_salir.collidepoint(pos_mouse):
            pygame.draw.rect(pantalla, COLOR_HOVER, rect_btn_salir, border_radius=8)
            if click_detectado:
                ejecutando = False
        else:
            pygame.draw.rect(pantalla, COLOR_BOTON, rect_btn_salir, border_radius=8)

        txt_iniciar = fuente_botones.render("Iniciar Juego", True, COLOR_TEXTO)
        pantalla.blit(txt_iniciar, (
        rect_btn_iniciar.x + rect_btn_iniciar.width // 2 - txt_iniciar.get_width() // 2, rect_btn_iniciar.y + 8))

        txt_salir = fuente_botones.render("Salir", True, COLOR_TEXTO)
        pantalla.blit(txt_salir,
                      (rect_btn_salir.x + rect_btn_salir.width // 2 - txt_salir.get_width() // 2, rect_btn_salir.y + 8))

    elif estado_juego == "JUEGO":
        jugador.manejar_input()
        jugador.actualizar(plataformas, ANCHO_MUNDO)

        for ene in enemigos[:]:
            ene.perseguir(jugador.x)
            ene.actualizar(plataformas)
            if ene.vidas <= 0:
                enemigos.remove(ene)

        camara_x = jugador.x - ANCHO_PANTALLA // 2
        if camara_x < 0: camara_x = 0
        if camara_x > ANCHO_MUNDO - ANCHO_PANTALLA: camara_x = ANCHO_MUNDO - ANCHO_PANTALLA

        rect_jugador = jugador.obtener_rect()
        if rect_jugador.colliderect(meta):
            nivel_actual += 1
            if nivel_actual <= 3:
                plataformas, enemigos, meta, ANCHO_MUNDO = cargar_nivel(numero_nivel=nivel_actual)
                jugador.x, jugador.y, jugador.vel_x, jugador.vel_y = 100, 200, 0, 0
            else:
                print("¡Felicidades! Has completado todos los niveles.")
                estado_juego = "MENU"

        if jugador.y > ALTO_PANTALLA + 100:
            jugador.vidas -= 1
            jugador.x, jugador.y, jugador.vel_y = 100, 200, 0

        if jugador.vidas <= 0:
            print("GAME OVER - Te has quedado sin vidas.")
            estado_juego = "MENU"

        if imagen_fondo:
            pantalla.blit(imagen_fondo, (0, 0))
        else:
            pantalla.fill((15, 23, 42))

        for plat in plataformas:
            if imagen_suelo:
                suelo_escalado = pygame.transform.scale(imagen_suelo, (plat.width, plat.height))
                pantalla.blit(suelo_escalado, (plat.x - camara_x, plat.y))
            else:
                pygame.draw.rect(pantalla, (30, 41, 59),
                                 pygame.Rect(plat.x - camara_x, plat.y, plat.width, plat.height))

        pygame.draw.rect(pantalla, COLOR_META, pygame.Rect(meta.x - camara_x, meta.y, meta.width, meta.height),
                         border_radius=6)

        rect_hitbox_espada = jugador.dibujar(pantalla, camara_x)
        for ene in enemigos:
            ene.dibujar(pantalla, camara_x)
            if rect_hitbox_espada and rect_hitbox_espada.colliderect(ene.obtener_rect()):
                ene.recibir_dano(jugador.x)
            if rect_jugador.colliderect(ene.obtener_rect()) and not ene.recibiendo_dano:
                jugador.recibir_dano(ene.x)

        texto_vidas = fuente_hud.render(f"VIDAS: {jugador.vidas}", True, (239, 68, 68))
        pantalla.blit(texto_vidas, (20, 20))

        texto_nivel = fuente_hud.render(f"NIVEL: {nivel_actual}", True, (241, 245, 249))
        pantalla.blit(texto_nivel, (680, 20))

        txt_mov = fuente_controles.render("A / D  : Moverse", True, COLOR_GRIS_CONTROLES)
        txt_salto = fuente_controles.render("W  : Saltar", True, COLOR_GRIS_CONTROLES)
        txt_atq = fuente_controles.render("J : Atacar", True, COLOR_GRIS_CONTROLES)

        pantalla.blit(txt_mov, (630, 50))
        pantalla.blit(txt_salto, (630, 70))
        pantalla.blit(txt_atq, (630, 90))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()
sys.exit()