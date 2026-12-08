"""
Unblur Vía · Capa de riesgo por ruta.

Convierte los mapas de 3 km del modelo en niveles de riesgo (hielo, neblina y viento)
para cada punto crítico de las carreteras, y en un planificador de hora de salida.

Entrada: Y (N, 70, 35, 4) con RH (%), T (K), U y V (m/s), fila 0 = sur; times 'YYYYMMDDHH' en UTC.
Salida : tabla de riesgo por punto y hora, plan de salidas y mensaje para WhatsApp.
"""
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

APP = Path(__file__).resolve().parent
NIVELES = ["BAJO", "MEDIO", "ALTO"]
DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]


def _fecha(d):
    return f"{DIAS[d.weekday()]} {d:%d/%m %H:%M}"


def cargar_config():
    rutas = pd.read_csv(APP / "rutas.csv")
    with open(APP / "thresholds.yaml") as f:
        th = yaml.safe_load(f)
    return rutas, th


def ubicar_puntos(rutas, static, radio=2):
    """Asigna a cada punto de ruta una celda de la grilla de 3 km.

    Una celda de 3 km puede mezclar cumbres y valles, por eso se busca, entre las celdas
    cercanas, la de altitud más parecida a la de la carretera en ese punto."""
    lats, lons, dem = static["wrf_lats"], static["wrf_lons"], static["dem"]
    filas, cols = [], []
    for _, p in rutas.iterrows():
        i0, j0 = np.abs(lats - p.lat).argmin(), np.abs(lons - p.lon).argmin()
        mejor = None
        for i in range(max(i0 - radio, 0), min(i0 + radio + 1, len(lats))):
            for j in range(max(j0 - radio, 0), min(j0 + radio + 1, len(lons))):
                d = abs(dem[i, j] - p.altitud_m) + 50 * np.hypot(i - i0, j - j0)  # penaliza las celdas más lejanas
                if mejor is None or d < mejor[0]:
                    mejor = (d, i, j)
        filas.append(mejor[1]); cols.append(mejor[2])
    rutas = rutas.copy()
    rutas["fila"], rutas["col"] = filas, cols
    rutas["altitud_celda"] = dem[filas, cols].round()
    return rutas


def punto_rocio(t_c, rh):
    a, b = 17.62, 243.12
    g = np.log(np.clip(rh, 1, 100) / 100) + a * t_c / (b + t_c)
    return b * g / (a - g)


def nivel_peligros(t_c, rh, viento, th):
    """Niveles de peligro (0 = bajo, 1 = medio, 2 = alto) de hielo, escarcha en calzada,
    neblina y viento, y el nivel total."""
    dif = t_c - punto_rocio(t_c, rh)
    h, c, n, v = th["hielo"], th["calzada"], th["neblina"], th["viento"]
    calzada = np.where((t_c >= c["t_min"]) & (t_c <= c["t_max"]) & (rh >= c["hr_min"]) & (viento < c["viento_max"]),
                       c["nivel"], 0)
    hielo = np.where((t_c <= h["t_helada"]) | ((t_c <= h["alto"]["t_max"]) & (dif <= h["alto"]["dif_rocio_max"])), 2,
             np.where((t_c <= h["medio"]["t_max"]) & (dif <= h["medio"]["dif_rocio_max"]), 1, 0))
    neb = np.where((rh >= n["alto"]["hr_min"]) & (viento <= n["alto"]["viento_max"]), 2,
           np.where(rh >= n["medio"]["hr_min"], 1, 0))
    vie = np.where(viento >= v["alto"], 2, np.where(viento >= v["medio"], 1, 0))
    return hielo, calzada, neb, vie, np.maximum.reduce([hielo, calzada, neb, vie])


def riesgo_por_punto(Y, times, rutas, th):
    """Tabla con una fila por punto de ruta y hora pronosticada."""
    filas = []
    for _, p in rutas.iterrows():
        y = Y[:, p.fila, p.col]
        t_c, rh, w = y[:, 1] - 273.15, np.clip(y[:, 0], 0, 100), np.hypot(y[:, 2], y[:, 3])
        hi, ca, ne, vi, tot = nivel_peligros(t_c, rh, w, th)
        if p.tipo not in ("paso", "tramo"):      # en los pueblos, el viento de la celda es viento de valle y no se usa para alertar
            vi = np.zeros_like(vi); tot = np.maximum.reduce([hi, ca, ne])
        for k, t in enumerate(times):
            filas.append(dict(ruta=p.ruta, orden=p.orden, punto=p.punto, time_utc=str(t),
                              T_C=round(float(t_c[k]), 1), HR=round(float(rh[k])), viento_ms=round(float(w[k]), 1),
                              hielo=NIVELES[hi[k]], calzada=NIVELES[ca[k]], neblina=NIVELES[ne[k]], viento=NIVELES[vi[k]],
                              nivel=NIVELES[tot[k]], nivel_num=int(tot[k])))
    return pd.DataFrame(filas)


def _a_utc(dt_lima):
    return dt_lima + timedelta(hours=5)


def planificar(tabla, rutas, ruta, salidas_lima):
    """Planificador de salida.

    Para cada hora de salida (hora de Lima) estima a qué hora el vehículo pasa por cada punto
    de la ruta y toma el riesgo pronosticado para esa hora. Devuelve una fila por salida
    con el nivel del punto más crítico."""
    r = rutas[rutas.ruta == ruta].sort_values("orden")
    tab = tabla[tabla.ruta == ruta].copy()
    tab["dt"] = pd.to_datetime(tab.time_utc, format="%Y%m%d%H")
    out = []
    for s in salidas_lima:
        peor, detalle = -1, []
        for _, p in r.iterrows():
            paso_utc = _a_utc(s + timedelta(minutes=int(p.min_desde_origen)))
            fila = tab[tab.punto == p.punto]
            if fila.empty:
                continue
            k = (fila.dt - paso_utc).abs().idxmin()
            if abs((fila.dt[k] - paso_utc).total_seconds()) > 3 * 3600:   # hora fuera del periodo pronosticado
                continue
            f = fila.loc[k]
            hora_lima = (paso_utc - timedelta(hours=5)).strftime("%H:%M")
            detalle.append(f"{p.punto} {hora_lima}: {f.nivel}")
            if f.nivel_num > peor:
                peor, peor_txt = f.nivel_num, f"{p.punto} a las {hora_lima} ({f.T_C} C, HR {f.HR}%, viento {f.viento_ms} m/s)"
        if peor >= 0:
            out.append(dict(salida_lima=_fecha(s), nivel=NIVELES[peor], nivel_num=peor,
                            punto_critico=peor_txt, detalle=" | ".join(detalle)))
    return pd.DataFrame(out)


def mensaje_whatsapp(plan, ruta):
    """Mensaje listo para copiar en WhatsApp. Solo usa cifras de la tabla de riesgo."""
    mejor = plan.sort_values(["nivel_num"]).iloc[0]
    peor = plan.sort_values(["nivel_num"], ascending=False).iloc[0]
    if mejor.nivel_num == peor.nivel_num:
        return (f"Unblur Vía · {ruta}\n"
                f"Todas las salidas analizadas tienen riesgo {peor.nivel}.\n"
                f"Punto crítico: {peor.punto_critico}.\n"
                f"Pronóstico a 3 km con IA sobre GFS. Es una ayuda para decidir, no una garantía.")
    return (f"Unblur Vía · {ruta}\n"
            f"Peor salida: {peor.salida_lima} -> riesgo {peor.nivel} en {peor.punto_critico}.\n"
            f"Mejor salida: {mejor.salida_lima} -> riesgo {mejor.nivel}.\n"
            f"Pronóstico a 3 km con IA sobre GFS. Es una ayuda para decidir, no una garantía.")


MOTIVOS = {"hielo": "hielo", "calzada": "posible escarcha en calzada", "neblina": "neblina", "viento": "viento fuerte"}


def plan_offline(tabla, rutas, ruta, salida_lima, th):
    """Plan de viaje para leer sin conexión.

    Se genera antes de salir (en el terminal, con señal) y lista cada punto de la ruta con
    su hora estimada de cruce, el nivel de riesgo, los motivos y una acción. Está pensado
    para los tramos de puna sin cobertura celular."""
    r = rutas[rutas.ruta == ruta].sort_values("orden")
    tab = tabla[tabla.ruta == ruta].copy()
    tab["dt"] = pd.to_datetime(tab.time_utc, format="%Y%m%d%H")
    lineas = [f"Unblur Vía · Plan de viaje {ruta}",
              f"Salida: {_fecha(salida_lima)} (hora de Lima)",
              "Guardar este mensaje: en la puna puede no haber señal.", ""]
    peor = 0
    for _, p in r.iterrows():
        paso_utc = _a_utc(salida_lima + timedelta(minutes=int(p.min_desde_origen)))
        fila = tab[tab.punto == p.punto]
        if fila.empty:
            continue
        k = (fila.dt - paso_utc).abs().idxmin()
        hora = (paso_utc - timedelta(hours=5)).strftime("%H:%M")
        if abs((fila.dt[k] - paso_utc).total_seconds()) > 3 * 3600:   # hora fuera del periodo pronosticado
            lineas.append(f"{hora}  {p.punto}: sin pronóstico")
            continue
        f = fila.loc[k]
        motivos = [MOTIVOS[m] for m in MOTIVOS if f[m] != "BAJO"]
        icono = {"BAJO": "🟢", "MEDIO": "🟡", "ALTO": "🔴"}[f.nivel]
        lineas.append(f"{icono} {hora}  {p.punto} ({int(p.altitud_m)} m): {f.nivel}"
                      + (f" por {', '.join(motivos)}" if motivos else ""))
        lineas.append(f"      {f.T_C} °C, HR {f.HR} %, viento {f.viento_ms} m/s. {th['acciones'][f.nivel]}")
        peor = max(peor, f.nivel_num)
    lineas += ["", f"Riesgo máximo del viaje: {NIVELES[peor]}.",
               "Pronóstico a 3 km con IA sobre GFS. Es una ayuda para decidir, no una garantía."]
    return "\n".join(lineas)
