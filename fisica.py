"""Ecuaciones de cada módulo (unidades SI internamente)."""
import math
from datos import P_ATM


def area(d_cm):
    """Área de un círculo a partir de su diámetro en cm, en m²."""
    return math.pi * (d_cm / 200) ** 2


def bernoulli(d1, d2, v1, P1, rho, **_):
    Q = area(d1) * v1                       # caudal (m³/s)
    v2 = Q / area(d2)                       # continuidad
    P2 = P1 * 1000 + 0.5 * rho * (v1 ** 2 - v2 ** 2)   # Bernoulli (Pa)
    return dict(Q=Q * 1000, v2=v2, P2=P2 / 1000, dP=(P2 - P1 * 1000) / 1000)


def hidrostatica(h, rho, g, **_):
    Pman = rho * g * h
    return dict(Pman=Pman / 1000, Pabs=(P_ATM + Pman) / 1000)


def arquimedes(rhoO, V, rho, g, **_):
    volumen = V / 1000                      # L -> m³
    peso = rhoO * volumen * g
    fraccion = min(1, rhoO / rho)           # parte sumergida si flota
    empuje = rho * g * volumen * fraccion
    return dict(W=peso, E=empuje, f=fraccion * 100, aparente=peso - empuje)


def pascal(F1, d1, d2, x1, **_):
    A1, A2 = area(d1), area(d2)
    return dict(P=F1 / A1 / 1000, F2=F1 * A2 / A1, ventaja=A2 / A1, x2=x1 * A1 / A2)


CALCULAR = dict(bernoulli=bernoulli, hidrostatica=hidrostatica,
                arquimedes=arquimedes, pascal=pascal)
