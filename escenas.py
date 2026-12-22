"""Dibujo de cada módulo sobre un lienzo de tkinter."""
import math
import random
import tkinter as tk

from datos import C, P_ATM

FUENTE = 'Segoe UI'


def mezcla(a, b, k):
    """Mezcla dos colores '#rrggbb': k=1 da a, k=0 da b."""
    x = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    y = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(k * i + (1 - k) * j) for i, j in zip(x, y))


class Lienzo(tk.Canvas):
    """Canvas con atajos de dibujo. Todo lo dibujado lleva la etiqueta 'f' para borrarlo por cuadro."""

    def __init__(self, master):
        super().__init__(master, bg=C['fondo'], highlightthickness=0, height=380)

    def ancho(self): return self.winfo_width()
    def alto(self): return self.winfo_height()

    def rect(self, x, y, w, h, relleno='', borde='', grosor=1):
        self.create_rectangle(x, y, x + w, y + h, fill=relleno, outline=borde, width=grosor, tags='f')

    def poligono(self, puntos, relleno='', borde='', grosor=1):
        self.create_polygon(puntos, fill=relleno, outline=borde, width=grosor, joinstyle='round', tags='f')

    def linea(self, puntos, color, grosor=1):
        self.create_line(puntos, fill=color, width=grosor, joinstyle='round', tags='f')

    def circulo(self, x, y, r, relleno, borde='', grosor=1):
        self.create_oval(x - r, y - r, x + r, y + r, fill=relleno, outline=borde, width=grosor, tags='f')

    def texto(self, s, x, y, color, alin='center', tam=13):
        ancla = dict(center='s', left='sw', right='se')[alin]
        self.create_text(x, y - 3, text=s, fill=color, font=(FUENTE, -tam, 'bold'), anchor=ancla, tags='f')

    def flecha(self, x1, y1, x2, y2, color):
        a = math.atan2(y2 - y1, x2 - x1)
        self.linea([(x1, y1), (x2, y2)], color, 3)
        self.poligono([(x2, y2),
                       (x2 - 10 * math.cos(a - .4), y2 - 10 * math.sin(a - .4)),
                       (x2 - 10 * math.cos(a + .4), y2 - 10 * math.sin(a + .4))], color)


# Partículas de la escena de Bernoulli: [posición 0..1 a lo largo del tubo, altura -0.9..0.9]
PARTICULAS = []


def reiniciar():
    PARTICULAS.clear()


def _suave(a, b, x):
    u = min(1, max(0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def bernoulli(c, p, r, t, dt):
    w, h = c.ancho(), c.alto()
    cy, rmax, x0, largo = h * .62, h * .19, 30, w - 60
    r1, r2 = rmax * p['d1'] / 20, rmax * p['d2'] / 20

    def radio(x):
        u = (x - x0) / largo
        return r1 + (r2 - r1) * (_suave(.28, .42, u) - _suave(.58, .72, u))

    # Tubo
    xs = list(range(x0, int(x0 + largo) + 1, 4))
    c.poligono([(x, cy - radio(x)) for x in xs] + [(x, cy + radio(x)) for x in reversed(xs)],
               C['agua_clara'], C['azul'], 3)

    # Partículas (más rápidas donde el tubo es más angosto)
    if not PARTICULAS:
        PARTICULAS.extend([random.random(), random.random() * 1.8 - .9] for _ in range(70))
    for q in PARTICULAS:
        x = x0 + q[0] * largo
        v = p['v1'] * (r1 / radio(x)) ** 2
        q[0] = (q[0] + min(v * 14, 600) * dt / largo) % 1
        c.circulo(x, cy + q[1] * radio(x), 3, C['azul'])

    # Manómetros en la entrada (1) y en la garganta (2)
    for u, presion, vel, n in ((.12, p['P1'], p['v1'], '1'), (.5, r['P2'], r['v2'], '2')):
        xm = x0 + u * largo
        rad = radio(xm)
        base = cy - rad
        alto = base - 44
        nivel = min(1, max(0, presion / 400))
        c.rect(xm - 9, base - alto, 18, alto, borde=C['suave'], grosor=2)
        c.rect(xm - 9, base - alto * nivel, 18, alto * nivel, C['rojo'] if presion < 0 else C['verde'])
        c.texto(f'P{n} = {presion:.1f} kPa', xm, base - alto - 10, C['texto'])
        c.texto(f'v{n} = {vel:.2f} m/s', xm, cy + rad + 24, C['azul'])


def hidrostatica(c, p, r, t, dt):
    w, h = c.ancho(), c.alto()
    D = max(12, p['h'])                                  # profundidad dibujada
    xi, xf, yt, yb = w * .14, w * .6, 50, h - 30
    escala = (yb - yt) / D
    Pmax = (P_ATM + p['rho'] * p['g'] * D) / 1000

    # Líquido: más intenso a mayor profundidad
    for i in range(24):
        y = yt + 3 + (yb - yt - 3) * i / 24
        c.rect(xi, y, xf - xi, (yb - yt - 3) / 24 + 1, mezcla(p['color'], C['fondo'], .6 + .4 * i / 24))
    ola = [(x, yt + math.sin(x / 22 + t * 2) * 2.5) for x in range(int(xi), int(xf) + 1, 6)]
    c.poligono([(xi, yt + 4)] + ola + [(xf, yt + 4)], mezcla(p['color'], C['fondo'], .6))
    c.linea([(xi, yt - 20), (xi, yb), (xf, yb), (xf, yt - 20)], C['azul'], 4)

    # Regla de profundidad
    for m in range(0, int(D) + 1, math.ceil(D / 6)):
        y = yt + m * escala
        c.linea([(xi - 14, y), (xi - 4, y)], C['suave'], 1.5)
        c.texto(f'{m} m', xi - 18, y + 4, C['suave'], 'right', 12)

    # Sonda con flechas de presión en las 4 direcciones
    px, py = (xi + xf) / 2, yt + p['h'] * escala
    largo = 14 + 60 * r['Pabs'] / Pmax
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):
        dx, dy = math.cos(a), math.sin(a)
        c.flecha(px + dx * (12 + largo), py + dy * (12 + largo), px + dx * 12, py + dy * 12, C['rojo'])
    c.circulo(px, py, 9, '#ffffff', C['azul'], 3)

    # Barra: atmósfera + fluido
    bx, bw, total = w * .68, 44, yb - yt
    h_atm = total * (P_ATM / 1000) / Pmax
    h_flu = total * r['Pman'] / Pmax
    c.rect(bx, yb - h_atm, bw, h_atm, C['ambar'])
    c.rect(bx, yb - h_atm - h_flu, bw, h_flu, C['azul'])
    c.texto('Presión (kPa)', bx + bw / 2, yt - 22, C['texto'])
    c.texto(f"Pabs {r['Pabs']:.1f}", bx + bw / 2, yb - h_atm - h_flu - 8, C['texto'], 'center', 12)
    c.texto('Patm 101.3', bx + bw + 8, yb - h_atm / 2, C['suave'], 'left', 12)
    c.texto(f"ρgh {r['Pman']:.1f}", bx + bw + 8, yb - h_atm - h_flu / 2, C['azul'], 'left', 12)


def pascal(c, p, r, t, dt):
    w, h = c.ancho(), c.alto()
    yt, yb, y_reposo = 60, h - 40, h * .38
    c1, c2, canal = w * .22, w * .66, 28
    w1, w2 = 12 + p['d1'] * 7, 20 + p['d2'] * 3.6        # anchos de los pistones
    fase = (math.sin(t * 1.6) + 1) / 2                   # 0..1, vaivén automático
    y1 = y_reposo + fase * min(p['x1'] * 2.2, yb - y_reposo - 60)   # baja el chico
    y2 = y_reposo - fase * min(r['x2'] * 2.2, y_reposo - yt - 20)   # sube el grande
    liquido = mezcla(p['color'], C['fondo'], .75)

    c.rect(c1 - w1 / 2, y1, w1, yb - canal - y1, liquido)
    c.rect(c2 - w2 / 2, y2, w2, yb - canal - y2, liquido)
    c.rect(c1 - w1 / 2, yb - canal, c2 + w2 / 2 - (c1 - w1 / 2), canal, liquido)
    c.linea([(c1 - w1 / 2, yt), (c1 - w1 / 2, yb), (c2 + w2 / 2, yb), (c2 + w2 / 2, yt)], C['azul'], 4)
    c.linea([(c1 + w1 / 2, yt), (c1 + w1 / 2, yb - canal), (c2 - w2 / 2, yb - canal), (c2 - w2 / 2, yt)], C['azul'], 4)
    c.rect(c1 - w1 / 2, y1 - 14, w1, 14, C['suave'])     # pistones
    c.rect(c2 - w2 / 2, y2 - 14, w2, 14, C['suave'])

    c.flecha(c1, y1 - 72, c1, y1 - 18, C['rojo'])
    c.flecha(c2, y2 - 18, c2, y2 - 72, C['verde'])
    c.texto(f"F₁ = {p['F1']:.0f} N", c1, y1 - 80, C['rojo'])
    c.texto(f"F₂ = {r['F2']:.0f} N", c2, max(16, y2 - 80), C['verde'])
    c.texto(f"d₁ = {p['d1']:g} cm", c1, yb + 22, C['suave'], 'center', 12)
    c.texto(f"d₂ = {p['d2']:g} cm", c2, yb + 22, C['suave'], 'center', 12)
    c.texto(f"×{r['ventaja']:.1f}", (c1 + c2) / 2, yb - 44, C['azul'], 'center', 16)


def arquimedes(c, p, r, t, dt):
    w, h = c.ancho(), c.alto()
    xi, xf, yt, yb, cx = w * .12, w * .88, h * .38, h - 30, w / 2    # yt = superficie del líquido
    lado = 34 * p['V'] ** (1 / 3)
    flota = p['rhoO'] < p['rho']
    sumergido = min(1, p['rhoO'] / p['rho'])
    top = yt - lado * (1 - sumergido) + math.sin(t * 2) * 2 if flota else yb - lado
    cy, x0 = top + lado / 2, cx - lado / 2
    linea_agua = min(top + lado, max(top, yt))           # y donde el agua corta al objeto

    c.rect(xi, yt, xf - xi, yb - yt, mezcla(p['color'], C['fondo'], .55))
    c.rect(x0, top, lado, linea_agua - top, C['ambar'])
    c.rect(x0, linea_agua, lado, top + lado - linea_agua, mezcla(p['color'], C['ambar'], .55))
    c.rect(x0, top, lado, lado, borde='#9c7425', grosor=3)
    c.linea([(xi, yt - 20), (xi, yb), (xf, yb), (xf, yt - 20)], C['azul'], 4)

    k = 90 / max(r['W'], r['E'], 1)                      # escala de las flechas
    c.flecha(cx, cy, cx, cy + 20 + r['W'] * k, C['rojo'])
    c.texto(f"P = {r['W']:.1f} N", cx + lado / 2 + 12, cy + 20 + r['W'] * k, C['rojo'], 'left')
    if r['E'] > 0:
        c.flecha(cx, cy, cx, cy - 20 - r['E'] * k, C['verde'])
        c.texto(f"E = {r['E']:.1f} N", cx + lado / 2 + 12, cy - 20 - r['E'] * k, C['verde'], 'left')
    c.texto(f"Flota · {r['f']:.0f} % sumergido" if flota else 'Se hunde', cx, 26, C['azul'], 'center', 16)


ESCENAS = dict(bernoulli=bernoulli, hidrostatica=hidrostatica, pascal=pascal, arquimedes=arquimedes)
