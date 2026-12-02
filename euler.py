from collections.abc import Callable
from dataclasses import dataclass

import numpy as np


def euler_explicito(f, t0, tf, y0, n_pasos):
    """Devuelve los nodos y estados de Euler en un intervalo creciente."""
    if not isinstance(n_pasos, (int, np.integer)) or n_pasos < 1:
        raise ValueError("n_pasos debe ser un entero positivo.")
    if not np.isfinite(t0) or not np.isfinite(tf) or tf <= t0:
        raise ValueError("Se requiere t0 < tf con ambos extremos finitos.")

    h = (tf - t0) / n_pasos
    t = np.linspace(t0, tf, n_pasos + 1)
    estado_inicial = np.asarray(y0, dtype=float)
    y = np.empty((n_pasos + 1,) + estado_inicial.shape, dtype=float)
    y[0] = estado_inicial
    for n in range(n_pasos):
        pendiente = np.asarray(f(t[n], y[n]), dtype=float)
        if pendiente.shape != estado_inicial.shape:
            raise ValueError("f debe devolver la misma forma que y0.")
        y[n + 1] = y[n] + h * pendiente
    return t, y


@dataclass(frozen=True)
class Problema:
    titulo: str
    f: Callable
    exacta: Callable
    inicial: float | tuple[float, float]
    tf: float
    pasos: int
    eje_t: str
    magnitudes: tuple[str, ...]
    simbolos: tuple[str, ...]
    unidad_paso: str = ""

    def resolver(self, pasos):
        return euler_explicito(self.f, 0.0, self.tf, self.inicial, pasos)


def f_lineal(t, y):
    return t + y


def exacta_lineal(t):
    return 2 * np.exp(t) - t - 1


def f_temperatura(t, temperatura):
    return -0.12 * (temperatura - 22)


def exacta_temperatura(t):
    return 22 + 63 * np.exp(-0.12 * t)


def f_poblacion(t, poblacion):
    return 0.45 * poblacion * (1 - poblacion / 1000)


def exacta_poblacion(t):
    return 1000 / (1 + 9 * np.exp(-0.45 * t))


def f_oscilador(t, estado):
    x, v = estado
    return np.array([v, -4 * x])


def exacta_oscilador(t):
    return np.stack((np.cos(2 * t), -2 * np.sin(2 * t)), axis=-1)


def energia_oscilador(estados):
    return 0.5 * estados[..., 1] ** 2 + 2 * estados[..., 0] ** 2


def f_decaimiento(t, y):
    return -15 * y


def exacta_decaimiento(t):
    return np.exp(-15 * t)


PROBLEMAS = {
    "lineal": Problema(
        "Ecuación lineal y convergencia", f_lineal, exacta_lineal, 1.0,
        0.5, 5, "Variable t", ("Solución y(t)",), ("y",),
    ),
    "enfriamiento": Problema(
        "Enfriamiento de Newton", f_temperatura, exacta_temperatura, 85.0,
        10.0, 10, "Tiempo (min)", ("Temperatura (°C)",), ("T",), "min",
    ),
    "poblacion": Problema(
        "Crecimiento logístico", f_poblacion, exacta_poblacion, 100.0,
        10.0, 20, "Tiempo (días)", ("Población (individuos)",), ("P",), "días",
    ),
    "oscilador": Problema(
        "Oscilador masa–resorte", f_oscilador, exacta_oscilador, (1.0, 0.0),
        4.0, 40, "Tiempo (s)", ("Posición (m)", "Velocidad (m/s)"), ("x", "v"), "s",
    ),
    "estabilidad": Problema(
        "Estabilidad en el decaimiento", f_decaimiento, exacta_decaimiento, 1.0,
        1.0, 10, "Variable t", ("Solución y(t)",), ("y",),
    ),
}


def refinamiento_lineal():
    """Devuelve los cuatro refinamientos del informe y el orden entre pares."""
    problema = PROBLEMAS["lineal"]
    referencia = problema.exacta(problema.tf)
    filas = []
    for pasos in (5, 10, 20, 40):
        _, y = problema.resolver(pasos)
        error = abs(y[-1] - referencia)
        orden = np.log2(filas[-1]["Error final"] / error) if filas else None
        filas.append({
            "Pasos N": pasos, "Paso h": problema.tf / pasos, "Euler final": y[-1],
            "Error final": error, "Orden observado": orden,
        })
    return filas


def factor_decaimiento(h):
    return 1 - 15 * h


def interpretar_factor(factor):
    if np.isclose(factor, 0, atol=1e-12):
        return "Llega a cero en un paso"
    if np.isclose(factor, -1, atol=1e-12, rtol=0):
        return "Alterna con magnitud constante"
    if factor < -1:
        return "Crece en magnitud y alterna"
    if factor < 0:
        return "Decae en magnitud y alterna"
    return "Decae sin alternar"
