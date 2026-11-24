"""Rutas del proyecto, independientes del directorio desde el que se ejecute.

Uso en un notebook:
    from src.rutas import DATOS, RESULTADOS
    archivo = DATOS / 'calibracion' / 'espectro_sol_de_noche_1.CNF'
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]  # carpeta Nuclear/
DATOS = RAIZ / 'datos'                      # mediciones crudas (no se modifican)
RESULTADOS = RAIZ / 'resultados'            # archivos generados por los notebooks
DOCS = RAIZ / 'docs'                        # guía y resúmenes
