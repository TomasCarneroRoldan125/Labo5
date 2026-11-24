"""Carga la calibración en energía guardada por `notebooks/02_calibracion.ipynb`.

Uso:
    from src.calibracion import Calibracion
    cal = Calibracion.cargar()   # resultados/calibracion_fg079.json
    E = cal.energia(canal)               # canal -> keV
    c = cal.canal(1460.8)                # keV -> canal
    E, dE = cal.energia_con_error(mu, dmu)
    cal.eje_energia(ax)                  # eje superior en keV
"""
import json

import numpy as np

from .rutas import RESULTADOS

ARCHIVO_POR_DEFECTO = RESULTADOS / 'calibracion_fg079.json'


class Calibracion:
  """Calibración cuadrática E(c) = a0 + a1 c + a2 c^2, con su covarianza."""

  def __init__(self, coeficientes, covarianza, info=None):
    self.a = np.asarray(coeficientes, dtype=float)
    self.cov = np.asarray(covarianza, dtype=float)
    self.info = info or {}

  @classmethod
  def cargar(cls, ruta=ARCHIVO_POR_DEFECTO):
    with open(ruta, encoding='utf-8') as f:
      d = json.load(f)
    return cls(d['coeficientes'], d['covarianza'], d)

  # --- Conversiones -----------------------------------------------------------
  def energia(self, c):
    """Canal -> energía [keV]."""
    c = np.asarray(c, dtype=float)
    a0, a1, a2 = self.a
    return a0 + a1 * c + a2 * c**2

  def canal(self, E):
    """Energía [keV] -> canal (inversa de la cuadrática)."""
    E = np.asarray(E, dtype=float)
    a0, a1, a2 = self.a
    return (-a1 + np.sqrt(a1**2 - 4 * a2 * (a0 - E))) / (2 * a2)

  def dE_dc(self, c):
    """Ancho de un canal en keV (ganancia local)."""
    c = np.asarray(c, dtype=float)
    return self.a[1] + 2 * self.a[2] * c

  # --- Incertezas -------------------------------------------------------------
  def error_curva(self, c):
    """Incerteza de la propia curva en c: sqrt(J^T Cov J), J = (1, c, c^2)."""
    c = np.atleast_1d(np.asarray(c, dtype=float))
    J = np.stack([np.ones_like(c), c, c**2], axis=-1)
    err = np.sqrt(np.einsum('ni,ij,nj->n', J, self.cov, J))
    return err if err.size > 1 else err[0]

  def energia_con_error(self, mu, dmu=0.0):
    """Centroide en canales (mu ± dmu) -> (E, error total en keV)."""
    E = self.energia(mu)
    err = np.hypot(self.dE_dc(mu) * dmu, self.error_curva(mu))
    return E, err

  def sigma_energia(self, sigma_c, mu):
    """Ancho gaussiano en canales -> ancho en keV, evaluado en el centroide."""
    return self.dE_dc(mu) * sigma_c

  # --- Utilidades -------------------------------------------------------------
  def en_rango(self, c):
    """True si el canal está dentro del rango calibrado (sin extrapolar)."""
    c_min, c_max = self.info.get('rango_canales', (-np.inf, np.inf))
    c = np.asarray(c, dtype=float)
    return (c >= c_min) & (c <= c_max)

  def eje_energia(self, ax, etiqueta='Energía [keV]'):
    """Agrega un eje superior en keV a un gráfico en canales."""
    c_min = -self.a[1] / (2 * self.a[2]) + 1e-6  # vértice: la inversa es válida a la derecha
    sec = ax.secondary_xaxis(
        'top',
        functions=(self.energia, lambda E: self.canal(np.maximum(E, self.energia(c_min)))),
    )
    sec.set_xlabel(etiqueta)
    return sec

  def __repr__(self):
    a0, a1, a2 = self.a
    return f'Calibracion(E = {a0:.3f} + {a1:.5f} c + {a2:.4e} c^2)'
