"""
Unblur Vía · Descarga y guarda entradas GFS de ejemplo para el modo sin conexión.

- ejemplos/gfs_actual.npz   : pronóstico GFS actual (72 h).
- ejemplos/gfs_invierno.npz : GFS histórico del 19 al 21 de julio de 2024 (noches frías).

Fuente: Open-Meteo (gfs_forecast.py). Solo para el producto, no para entrenar.
"""
from pathlib import Path

import numpy as np

from gfs_forecast import get_gfs_forecast

DIR = Path(__file__).resolve().parent / "ejemplos"
DIR.mkdir(exist_ok=True)

X, t = get_gfs_forecast(forecast_hours=72)
np.savez_compressed(DIR / "gfs_actual.npz", X=X, times=t)
print("gfs_actual.npz:", X.shape, t[0], "→", t[-1])

X, t = get_gfs_forecast(start_date="2024-07-19", end_date="2024-07-21")
np.savez_compressed(DIR / "gfs_invierno.npz", X=X, times=t)
print("gfs_invierno.npz:", X.shape, t[0], "→", t[-1])
