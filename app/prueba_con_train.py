"""Prueba de la capa de riesgo: usa el WRF de train en lugar de la salida del modelo para verificar que todo el flujo funciona."""
from datetime import datetime, timedelta
import numpy as np
from riesgo_ruta import cargar_config, ubicar_puntos, riesgo_por_punto, planificar, mensaje_whatsapp, plan_offline

tr = np.load("../data/train.npz"); st = dict(np.load("../data/static.npz"))
rutas, th = cargar_config()
rutas = ubicar_puntos(rutas, st)
print(rutas[["ruta", "punto", "altitud_m", "altitud_celda"]].to_string(index=False))

sel = (tr["times"] >= "2024061900") & (tr["times"] <= "2024062123")   # tres días de junio de 2024
Y, t = tr["Y"][sel], tr["times"][sel]
tabla = riesgo_por_punto(Y, t, rutas, th)
print("\nHoras por nivel en pasos:\n", tabla[tabla.punto.str.contains("paso")].groupby(["punto", "nivel"]).size().unstack(fill_value=0))

salidas = [datetime(2024, 6, 19, 18) + timedelta(hours=h) for h in range(0, 8)]   # salidas de 18:00 a 01:00, hora de Lima
plan = planificar(tabla, rutas, "Lima-Huaraz", salidas)
print("\n", plan[["salida_lima", "nivel", "punto_critico"]].to_string(index=False))
print("\n" + mensaje_whatsapp(plan, "Lima-Huaraz"))

# Plan de viaje sin conexión para una salida a las 22:00 (hora de Lima)
print("\n" + plan_offline(tabla, rutas, "Lima-Huaraz", datetime(2024, 6, 19, 22), th))
