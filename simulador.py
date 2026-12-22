"""Simulador de Mecánica de Fluidos.  Ejecutar:  python simulador.py"""
import time
import tkinter as tk
from tkinter import ttk

import escenas
from datos import C, FLUIDOS, MODULOS, MUNDOS
from fisica import CALCULAR

FUENTE = 'Segoe UI'


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Simulador de Mecánica de Fluidos')
        self.geometry('1100x720')
        self.minsize(950, 650)
        self.config(bg=C['fondo'])

        self.modulo = 'hidrostatica'
        self.rho, self.color = FLUIDOS['Agua dulce']
        self.g = MUNDOS['Tierra']
        self.valores = {}        # valor actual de cada control
        self.resultado = {}
        self.t0 = self.anterior = time.perf_counter()

        self.crear_cabecera()
        self.crear_pestanas()
        self.crear_cuerpo()
        self.cambiar_modulo(self.modulo)
        self.animar()

    # ---------- interfaz ----------
    def crear_cabecera(self):
        cab = tk.Frame(self, bg=C['azul'], padx=20, pady=10)
        cab.pack(fill='x')
        tk.Label(cab, text='Simulador de Mecánica de Fluidos', bg=C['azul'], fg='white',
                 font=(FUENTE, 15, 'bold')).pack(side='left')
        self.selector(cab, 'Gravedad', list(MUNDOS), 'Tierra', self.elegir_mundo)
        self.selector(cab, 'Fluido', list(FLUIDOS), 'Agua dulce', self.elegir_fluido)

    def selector(self, master, texto, opciones, inicial, accion):
        marco = tk.Frame(master, bg=C['azul'])
        marco.pack(side='right', padx=8)
        tk.Label(marco, text=texto, bg=C['azul'], fg='white', font=(FUENTE, 9)).pack(side='left')
        caja = ttk.Combobox(marco, values=opciones, state='readonly', width=13)
        caja.set(inicial)
        caja.pack(side='left', padx=4)
        caja.bind('<<ComboboxSelected>>', lambda e: accion(caja.get()))

    def crear_pestanas(self):
        nav = tk.Frame(self, bg=C['fondo'])
        nav.pack(fill='x', padx=20, pady=(12, 0))
        self.pestanas = {}
        for clave, m in MODULOS.items():
            b = tk.Button(nav, text=m['tab'], relief='flat', padx=12, pady=5, font=(FUENTE, 10),
                          command=lambda k=clave: self.cambiar_modulo(k))
            b.pack(side='left', padx=2)
            self.pestanas[clave] = b

    def tarjeta(self, master):
        return tk.Frame(master, bg=C['tarjeta'], padx=12, pady=8,
                        highlightbackground='#d8e1e8', highlightthickness=1)

    def titulo_tarjeta(self, master, texto):
        tk.Label(master, text=texto, bg=C['tarjeta'], fg=C['azul'],
                 font=(FUENTE, 10, 'bold')).pack(anchor='w', pady=(0, 4))

    def crear_cuerpo(self):
        cuerpo = tk.Frame(self, bg=C['fondo'])
        cuerpo.pack(fill='both', expand=True, padx=20, pady=12)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        # Izquierda: dibujo + explicación
        izq = self.tarjeta(cuerpo)
        izq.grid(row=0, column=0, sticky='nsew', padx=(0, 12))
        self.titulo = tk.Label(izq, bg=C['tarjeta'], fg=C['texto'], font=(FUENTE, 12, 'bold'))
        self.titulo.pack(anchor='w', pady=(0, 6))
        self.lienzo = escenas.Lienzo(izq)
        self.lienzo.pack(fill='both', expand=True)
        self.explicacion = tk.Text(izq, height=7, wrap='word', bg='#f1f7f4', fg=C['texto'], bd=0,
                                   padx=10, pady=6, font=(FUENTE, 10), state='disabled')
        self.explicacion.pack(fill='x', pady=(8, 0))

        # Derecha: controles, resultados y fórmula
        der = tk.Frame(cuerpo, bg=C['fondo'], width=340)
        der.grid(row=0, column=1, sticky='ns')
        der.pack_propagate(False)
        self.panel_controles = self.tarjeta(der)
        self.panel_controles.pack(fill='x', pady=(0, 10))
        self.panel_resultados = self.tarjeta(der)
        self.panel_resultados.pack(fill='x', pady=(0, 10))
        panel_formula = self.tarjeta(der)
        panel_formula.pack(fill='x')
        self.titulo_tarjeta(panel_formula, 'Fórmula')
        self.formula = tk.Label(panel_formula, bg=C['tarjeta'], fg=C['texto'], font=('Cambria', 13),
                                wraplength=300, justify='left')
        self.formula.pack(anchor='w')

    # ---------- cambio de módulo ----------
    def cambiar_modulo(self, clave):
        self.modulo = clave
        m = MODULOS[clave]
        escenas.reiniciar()
        self.titulo.config(text=m['titulo'])
        self.formula.config(text=m['formula'])
        for k, b in self.pestanas.items():
            activa = (k == clave)
            b.config(bg=C['azul'] if activa else C['tarjeta'], fg='white' if activa else C['texto'])
        self.explicacion.config(state='normal')
        self.explicacion.delete('1.0', 'end')
        self.explicacion.insert('end', m['texto'])
        self.explicacion.config(state='disabled')
        self.crear_controles(m)
        self.crear_resultados(m)
        self.actualizar()

    def crear_controles(self, m):
        for w in self.panel_controles.winfo_children():
            w.destroy()
        self.titulo_tarjeta(self.panel_controles, 'Controles')
        self.valores = {}
        for id_, nombre, unidad, minimo, maximo, paso, inicial in m['controles']:
            self.valores[id_] = inicial
            fila = tk.Frame(self.panel_controles, bg=C['tarjeta'])
            fila.pack(fill='x', pady=3)
            tk.Label(fila, text=nombre, bg=C['tarjeta'], fg=C['texto'], font=(FUENTE, 9)).pack(anchor='w')
            valor = tk.Label(fila, bg=C['tarjeta'], fg=C['suave'], font=(FUENTE, 9, 'bold'))
            valor.pack(side='right', padx=(6, 0))
            barra = tk.Scale(fila, from_=minimo, to=maximo, resolution=paso, orient='horizontal',
                             showvalue=False, bg=C['tarjeta'], troughcolor=C['agua_clara'],
                             highlightthickness=0, bd=0)
            barra.set(inicial)   # primero el valor y luego el callback: set() también lo dispara
            barra.config(command=lambda v, i=id_, u=unidad, lb=valor: self.mover(i, float(v), u, lb))
            barra.pack(side='left', fill='x', expand=True)
            valor.config(text=f'{inicial:g} {unidad}')

    def crear_resultados(self, m):
        for w in self.panel_resultados.winfo_children():
            w.destroy()
        self.titulo_tarjeta(self.panel_resultados, 'Resultados')
        rejilla = tk.Frame(self.panel_resultados, bg=C['tarjeta'])
        rejilla.pack(fill='x')
        rejilla.columnconfigure((0, 1), weight=1, uniform='r')
        self.etiquetas = []
        for i, (_, nombre, _, _) in enumerate(m['resultados']):
            caja = tk.Frame(rejilla, bg=C['agua_clara'], padx=6, pady=3)
            caja.grid(row=i // 2, column=i % 2, sticky='nsew', padx=2, pady=2)
            tk.Label(caja, text=nombre, bg=C['agua_clara'], fg=C['suave'], font=(FUENTE, 8),
                     wraplength=130, justify='left').pack(anchor='w')
            et = tk.Label(caja, bg=C['agua_clara'], fg=C['texto'], font=(FUENTE, 11, 'bold'))
            et.pack(anchor='w')
            self.etiquetas.append(et)
        self.aviso = tk.Label(self.panel_resultados, wraplength=300, justify='left',
                              fg=C['rojo'], bg='#f8e3dc', padx=6, pady=4)

    # ---------- eventos ----------
    def elegir_mundo(self, nombre):
        self.g = MUNDOS[nombre]
        self.actualizar()

    def elegir_fluido(self, nombre):
        self.rho, self.color = FLUIDOS[nombre]
        self.actualizar()

    def mover(self, id_, valor, unidad, etiqueta):
        self.valores[id_] = valor
        etiqueta.config(text=f'{valor:g} {unidad}')
        self.actualizar()

    def parametros(self):
        return dict(self.valores, rho=self.rho, g=self.g, color=self.color)

    def actualizar(self):
        """Recalcula la física y refresca resultados y aviso."""
        m = MODULOS[self.modulo]
        self.resultado = CALCULAR[self.modulo](**self.parametros())
        for et, (clave, _, unidad, dec) in zip(self.etiquetas, m['resultados']):
            et.config(text=f'{self.resultado[clave]:.{dec}f} {unidad}')
        aviso = m['aviso'](self.resultado) if 'aviso' in m else ''
        if aviso:
            self.aviso.config(text=aviso)
            self.aviso.pack(fill='x', pady=(8, 0))
        else:
            self.aviso.pack_forget()

    # ---------- animación (≈60 cuadros/s) ----------
    def animar(self):
        ahora = time.perf_counter()
        dt = min(ahora - self.anterior, .05)
        self.anterior = ahora
        self.lienzo.delete('f')
        escenas.ESCENAS[self.modulo](self.lienzo, self.parametros(), self.resultado, ahora - self.t0, dt)
        self.after(16, self.animar)


if __name__ == '__main__':
    App().mainloop()
