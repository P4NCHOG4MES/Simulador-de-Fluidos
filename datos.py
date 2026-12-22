"""Datos del simulador: colores, fluidos, gravedades y descripción de cada módulo."""

# Colores
C = dict(fondo='#eef2f5', tarjeta='#ffffff', texto='#25384a', suave='#6b7f90',
         azul='#1f5f8b', agua='#5ea6cc', agua_clara='#dcecf5', verde='#4f9a78',
         ambar='#d9a441', rojo='#c2553f')

P_ATM = 101325  # presión atmosférica (Pa)

# Fluidos: nombre -> (densidad en kg/m³, color)
FLUIDOS = {
    'Agua dulce': (1000, '#5ea6cc'),
    'Agua de mar': (1025, '#4a9aa6'),
    'Aceite': (920, '#d9a441'),
    'Alcohol': (790, '#a9c7de'),
    'Glicerina': (1260, '#7fb8a4'),
    'Mercurio': (13600, '#8c9aa6'),
}

# Gravedad (m/s²)
MUNDOS = {'Tierra': 9.81, 'Luna': 1.62, 'Marte': 3.71, 'Júpiter': 24.79}

# Módulos. Controles: (id, nombre, unidad, mínimo, máximo, paso, valor inicial)
# Resultados: (clave, nombre, unidad, decimales)
MODULOS = {
    'hidrostatica': dict(
        tab='Presión hidrostática',
        titulo='Presión a distintas profundidades',
        formula='P = P₀ + ρ·g·h',
        controles=[('h', 'Profundidad (h)', 'm', 0, 12, .1, 4)],
        resultados=[('Pman', 'Presión del fluido (ρgh)', 'kPa', 1),
                    ('Pabs', 'Presión absoluta', 'kPa', 1)],
        texto=('Cada metro que bajas suma el peso de una columna de agua encima de ti: '
               'P = P₀ + ρ·g·h. Solo importa la profundidad, no la forma del recipiente, '
               'y la presión empuja en todas direcciones.\n\n'
               'Pruébalo: cambia la gravedad a Luna y verás mucha menos presión con la misma agua.')),
    'pascal': dict(
        tab='Principio de Pascal',
        titulo='Prensa hidráulica',
        formula='P = F₁/A₁ = F₂/A₂   ·   F₁·x₁ = F₂·x₂',
        controles=[('F1', 'Fuerza de entrada (F₁)', 'N', 10, 500, 10, 100),
                   ('d1', 'Diámetro pistón chico (d₁)', 'cm', 2, 10, .5, 3),
                   ('d2', 'Diámetro pistón grande (d₂)', 'cm', 10, 40, 1, 30),
                   ('x1', 'Recorrido del pistón chico', 'cm', 5, 40, 1, 20)],
        resultados=[('P', 'Presión transmitida', 'kPa', 1),
                    ('F2', 'Fuerza de salida F₂', 'N', 0),
                    ('ventaja', 'Ventaja mecánica', '×', 1),
                    ('x2', 'Recorrido pistón grande', 'cm', 2)],
        texto=('La presión aplicada a un fluido encerrado se transmite sin pérdida. '
               'Por eso F₂ = F₁·(A₂/A₁): un empujón pequeño en el pistón chico se vuelve '
               'una fuerza grande en el pistón grande.\n\n'
               'No hay energía gratis: el pistón grande se mueve menos (F₁·x₁ = F₂·x₂). '
               'Ganas fuerza, pagas distancia.')),
    'arquimedes': dict(
        tab='Arquímedes y flotación',
        titulo='Flotación: ¿flota o se hunde?',
        formula='E = ρ_fluido · g · V_sumergido',
        controles=[('rhoO', 'Densidad del objeto (ρ)', 'kg/m³', 200, 8000, 10, 600),
                   ('V', 'Volumen del objeto', 'L', 1, 20, 1, 8)],
        resultados=[('W', 'Peso (P)', 'N', 1),
                    ('E', 'Empuje (E)', 'N', 1),
                    ('f', 'Parte sumergida', '%', 0),
                    ('aparente', 'Peso aparente', 'N', 1)],
        texto=('Todo cuerpo sumergido recibe un empuje hacia arriba igual al peso del fluido que '
               'desplaza. Si el objeto es menos denso que el fluido, flota y se sumerge la fracción '
               'ρ_objeto / ρ_fluido.\n\n'
               'Pruébalo: pon densidad de hierro (7870) y cambia el fluido a mercurio. ¡Flota!')),
    'bernoulli': dict(
        tab='Bernoulli y continuidad',
        titulo='Flujo en un tubo con estrechamiento (Venturi)',
        formula='A₁v₁ = A₂v₂   ·   P₁ + ½ρv₁² = P₂ + ½ρv₂²',
        controles=[('d1', 'Diámetro entrada (d₁)', 'cm', 6, 20, .5, 12),
                   ('d2', 'Diámetro garganta (d₂)', 'cm', 3, 20, .5, 6),
                   ('v1', 'Velocidad entrada (v₁)', 'm/s', .5, 6, .1, 2),
                   ('P1', 'Presión entrada (P₁)', 'kPa', 50, 400, 5, 200)],
        resultados=[('v2', 'Velocidad v₂', 'm/s', 2),
                    ('P2', 'Presión P₂', 'kPa', 1),
                    ('Q', 'Caudal Q', 'L/s', 2),
                    ('dP', 'Cambio de presión', 'kPa', 1)],
        aviso=lambda r: ('P₂ negativa: el modelo deja de ser válido (habría cavitación). '
                         'Reduce v₁ o aumenta d₂.') if r['P2'] < 0 else '',
        texto=('Si el tubo se estrecha, el fluido acelera para que pase el mismo caudal: Q = A·v. '
               'Para acelerar hace falta una diferencia de presión, así que donde el fluido va '
               'rápido la presión baja (Bernoulli).\n\n'
               'Pruébalo: reduce d₂ y sube v₁. Si P₂ llega a cero aparece la alerta de cavitación.')),
}
