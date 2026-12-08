"""
Unblur Vía · Aplicación.

GFS (Open-Meteo, 27 km) → modelo Unblur (3 km) → riesgo de hielo, neblina y viento
en los pasos de altura de Áncash → hora de salida recomendada y plan de viaje sin conexión.

Ejecutar desde la raíz del repositorio:  streamlit run app/app.py
"""
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from gfs_forecast import get_gfs_forecast, make_windows
from modelo import Modelo, gfs_a_3km
from riesgo_ruta import (NIVELES, cargar_config, plan_offline, planificar,
                         riesgo_por_punto, ubicar_puntos)

APP = Path(__file__).resolve().parent
RAIZ = APP.parent
ICONO = {"BAJO": "🟢", "MEDIO": "🟡", "ALTO": "🔴"}
FUENTES = {
    "Pronóstico actual (GFS en vivo)": "vivo",
    "Ejemplo guardado: pronóstico actual": APP / "ejemplos" / "gfs_actual.npz",
    "Caso de invierno: 19–21 jul 2024": APP / "ejemplos" / "gfs_invierno.npz",
}

st.set_page_config(page_title="Unblur Vía", page_icon="🛣️", layout="wide")


@st.cache_resource
def recursos():
    static = dict(np.load(RAIZ / "data" / "static.npz"))
    rutas, th = cargar_config()
    return static, Modelo(static), ubicar_puntos(rutas, static), th


@st.cache_data(ttl=3 * 3600, show_spinner="Descargando el pronóstico GFS…")
def gfs_en_vivo():
    return get_gfs_forecast(forecast_hours=72, cache_path=str(APP / "gfs_cache.npz"), cache_max_age_h=3)


@st.cache_data(show_spinner="Bajando la resolución a 3 km…")
def correr(fuente_key):
    static, modelo, rutas, th = recursos()
    fuente = FUENTES[fuente_key]
    aviso = None
    if fuente == "vivo":
        try:
            X, times = gfs_en_vivo()
        except Exception as e:  # sin internet o límite de la API
            fuente, aviso = FUENTES["Ejemplo guardado: pronóstico actual"], f"No se pudo descargar el GFS ({e}). Se usa el ejemplo guardado."
    if fuente != "vivo":
        d = np.load(fuente)
        X, times = d["X"], d["times"]
    times = np.asarray(times).astype(str)
    Xw, _ = make_windows(X, times)
    Y = modelo.predecir(Xw, times)
    Yg = gfs_a_3km(X, static)
    return times, Y, Yg, riesgo_por_punto(Y, times, rutas, th), riesgo_por_punto(Yg, times, rutas, th), aviso


def a_lima(t):
    return datetime.strptime(str(t), "%Y%m%d%H") - timedelta(hours=5)


# --- Barra lateral -----------------------------------------------------------
static, modelo, rutas, th = recursos()
st.sidebar.title("🛣️ Unblur Vía")
st.sidebar.caption("El GFS ve borroso. Unblur Vía ve el paso.")
disponibles = [k for k, v in FUENTES.items() if v == "vivo" or Path(v).exists()]
fuente_key = st.sidebar.selectbox("Datos", disponibles)
ruta = st.sidebar.selectbox("Ruta", list(rutas.ruta.unique()))
vista_gfs = st.sidebar.toggle("Ver como lo ve el GFS (27 km)", value=False,
                              help="Misma regla de riesgo, pero con el GFS sin pasar por el modelo.")

times, Y, Yg, tabla_u, tabla_g, aviso = correr(fuente_key)
if aviso:
    st.warning(aviso)
tabla = tabla_g if vista_gfs else tabla_u
r_ruta = rutas[rutas.ruta == ruta].sort_values("orden")
duracion = int(r_ruta.min_desde_origen.max())

# Horas de salida posibles: el viaje completo debe caer dentro del pronóstico
t0, t1 = a_lima(times[0]), a_lima(times[-1])
salidas = [t0 + timedelta(hours=2 + k) for k in range(0, 200)]
salidas = [s for s in salidas if s + timedelta(minutes=duracion) <= t1]
plan = planificar(tabla, rutas, ruta, salidas)

# --- Encabezado ----------------------------------------------------------------
st.title(f"{ruta}: ¿a qué hora salir?")
st.caption(f"Pronóstico desde {t0:%a %d/%m %H:%M} hasta {t1:%a %d/%m %H:%M} (hora de Lima) · "
           f"{'GFS 27 km (sin modelo)' if vista_gfs else 'Unblur 3 km (modelo de IA sobre GFS)'}")
if vista_gfs:
    st.info("Vista GFS: el pronóstico global promedia el paso con los valles. Compárala con la vista Unblur.")

if plan.empty:
    st.error("El pronóstico disponible no cubre un viaje completo por esta ruta.")
    st.stop()

# --- 1. Planificador -----------------------------------------------------------
c1, c2, c3 = st.columns(3)
mejor = plan.sort_values(["nivel_num"], kind="stable").iloc[0]
c1.metric("Mejor salida", mejor.salida_lima, f"riesgo {mejor.nivel}", delta_color="off")
c2.metric("Salidas con riesgo ALTO", int((plan.nivel == "ALTO").sum()), f"de {len(plan)}", delta_color="off")
paso = r_ruta[r_ruta.tipo == "paso"].iloc[0].punto if (r_ruta.tipo == "paso").any() else r_ruta.iloc[0].punto
c3.metric("Paso crítico de la ruta", paso)

vista = plan[["salida_lima", "nivel", "punto_critico"]].copy()
vista.insert(1, " ", vista.nivel.map(ICONO))
vista.columns = ["Salida (Lima)", " ", "Riesgo", "Punto más crítico"]
st.subheader("1. Riesgo según la hora de salida")
st.dataframe(vista, hide_index=True, width="stretch", height=300)

# --- 2. Plan de viaje sin conexión ---------------------------------------------
st.subheader("2. Plan de viaje sin conexión")
st.caption("Se genera antes de salir. En la puna puede no haber señal: el conductor lo guarda en su celular.")
opciones = list(plan.salida_lima)
elegida = st.selectbox("Hora de salida", opciones, index=opciones.index(mejor.salida_lima))
s_dt = salidas[opciones.index(elegida)]
texto = plan_offline(tabla, rutas, ruta, s_dt, th)
st.code(texto, language=None)
st.download_button("Descargar plan (.txt)", texto, file_name=f"plan_{ruta}_{s_dt:%Y%m%d_%H%M}.txt")

# --- 3. Unblur frente a GFS en el paso ----------------------------------------
st.subheader(f"3. {paso}: Unblur (3 km) frente a GFS (27 km)")
p = rutas[(rutas.ruta == ruta) & (rutas.punto == paso)].iloc[0]
serie = pd.DataFrame({
    "Unblur 3 km": Y[:, p.fila, p.col, 1] - 273.15,
    "GFS 27 km": Yg[:, p.fila, p.col, 1] - 273.15,
}, index=[a_lima(t) for t in times])
st.line_chart(serie, y_label="Temperatura (°C)")
dif = (serie["GFS 27 km"] - serie["Unblur 3 km"]).mean()
st.caption(f"Altitud del paso: {int(p.altitud_m)} m. Diferencia media GFS − Unblur: {dif:+.1f} °C.")

k = int(np.argmin(Y[:, p.fila, p.col, 1]))
fig, ax = plt.subplots(1, 2, figsize=(9, 6), constrained_layout=True)
ext = [static["wrf_lons"].min(), static["wrf_lons"].max(), static["wrf_lats"].min(), static["wrf_lats"].max()]
vmin, vmax = np.percentile(Y[k, ..., 1] - 273.15, [2, 98])
for a, (nombre, M) in zip(ax, [("GFS 27 km", Yg), ("Unblur 3 km", Y)]):
    im = a.imshow(M[k, ..., 1] - 273.15, origin="lower", extent=ext, cmap="coolwarm", vmin=vmin, vmax=vmax)
    a.plot(r_ruta.lon, r_ruta.lat, "k.-", lw=1)
    a.plot(p.lon, p.lat, "k^", ms=9)
    a.set_title(nombre); a.set_xlabel("Longitud")
ax[0].set_ylabel("Latitud")
fig.colorbar(im, ax=ax, shrink=0.6, label="°C")
fig.suptitle(f"Temperatura a las {a_lima(times[k]):%a %d/%m %H:%M} (hora más fría en el paso)")
st.pyplot(fig)

# --- 4. Dónde alerta cada uno ----------------------------------------------
st.subheader("4. Horas con riesgo ALTO en cada punto: Unblur frente a GFS")
st.caption("El GFS mezcla valles y cumbres en celdas de 27 km: puede alertar donde no hay riesgo "
           "y no ver el riesgo en los pasos más altos.")
comp = (pd.DataFrame({
    "Punto": r_ruta.punto.values,
    "Altitud (m)": r_ruta.altitud_m.astype(int).values,
    "Unblur 3 km": [int((tabla_u[(tabla_u.ruta == ruta) & (tabla_u.punto == q)].nivel == "ALTO").sum()) for q in r_ruta.punto],
    "GFS 27 km": [int((tabla_g[(tabla_g.ruta == ruta) & (tabla_g.punto == q)].nivel == "ALTO").sum()) for q in r_ruta.punto],
}))
st.dataframe(comp, hide_index=True, width="stretch")

st.divider()
st.caption("Unblur Vía pronostica condiciones del tiempo, no accidentes. No incluye lluvia ni nubosidad: "
           "el riesgo de hielo es una aproximación. Es una ayuda para decidir, no una garantía.")
