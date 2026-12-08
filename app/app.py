"""
Unblur Vía · Aplicación.

GFS (Open-Meteo, 27 km) → modelo Unblur (3 km) → riesgo de hielo, escarcha en calzada, neblina y viento
en los pasos de altura de Áncash → hora de salida recomendada, mapa del viaje y plan para el conductor.

Ejecutar desde la raíz del repositorio:  streamlit run app/app.py
"""
import re
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

import relieve
import ui


def html(x):
    st.html(ui.imgs(x))

from gfs_forecast import get_gfs_forecast
from modelo import Modelo, gfs_a_3km
from riesgo_ruta import cargar_config, plan_offline, riesgo_por_punto, ubicar_puntos

APP = Path(__file__).resolve().parent
RAIZ = APP.parent
FUENTES = {
    "Pronóstico de hoy (en vivo)": "vivo",
    "Pronóstico guardado": APP / "ejemplos" / "gfs_actual.npz",
    "Noches frías · jul 2024": APP / "ejemplos" / "gfs_invierno.npz",
}
RUTAS_TXT = {"Lima-Huaraz": "Lima → Huaraz", "Huaraz-Chavin": "Huaraz → Chavín",
             "Huaraz-Chacas": "Huaraz → Chacas", "Huaraz-Casma": "Huaraz → Punta Callán"}
CORTO = {"Puente Collota / Sahuay": "Collota", "Catac": "Cátac", "Chavin de Huantar": "Chavín",
         "Tunel Kahuish (paso)": "Kahuish", "Tunel Punta Olimpica (paso)": "Punta Olímpica",
         "Punta Callan (paso)": "Punta Callán", "Laguna Querococha": "Querococha"}
DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"]
ORDEN_RIESGO = ["hielo", "calzada", "neblina", "viento"]

st.set_page_config(page_title="Unblur Vía", page_icon="🚌", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Inter:wght@400;600;700;800&display=swap');
[data-testid="stAppViewContainer"] {background: linear-gradient(180deg,#cfe5fb 0%,#e4f0fd 45%,#f3f8ff 100%);}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {display: none;}
.block-container {padding-top: 0.7rem; padding-bottom: 0.4rem; max-width: 1340px;}
[data-testid="stVerticalBlock"] {gap: 0.55rem;}
[data-testid="stButtonGroup"] button {min-height: 34px !important; padding: 2px 12px !important;}
html, body, p, span, div, label, button {font-family: Inter, -apple-system, system-ui, sans-serif;}
[data-testid="stButtonGroup"] button {border-radius: 12px !important; font-weight: 700 !important;}
[data-testid="stButtonGroup"] button[aria-checked="true"], [data-testid="stButtonGroup"] button[kind*="Active"]
  {background: #2f62c9 !important; color: #fff !important; border-color: #2f62c9 !important;}
div.stButton > button, .stDownloadButton > button {border-radius: 14px; font-weight: 700; min-height: 40px;}
div.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {background: #2f62c9; border-color: #2f62c9; box-shadow: 0 4px 0 #1f469b;}
div.stButton > button[kind="secondary"] {background: #fff; color: #2f62c9; border: 2px solid #2f62c9;}
.st-key-panel {background: rgba(255,255,255,0.62); border: 2px solid rgba(255,255,255,0.95); border-radius: 22px;
  box-shadow: 0 12px 28px rgba(47,98,201,0.14); padding: 0 14px 12px 14px; overflow: hidden;}
.pie {text-align: center; font-size: 11px; color: #6b80a8; margin-top: 2px;}
.etiqueta {font-size: 12.5px; font-weight: 700; color: #3d5a8a; letter-spacing: .3px; margin: 6px 0 -6px 0;}
</style>""", unsafe_allow_html=True)


# --- Datos y modelo --------------------------------------------------------------
@st.cache_resource
def recursos():
    static = dict(np.load(RAIZ / "data" / "static.npz"))
    rutas, th = cargar_config()
    return static, Modelo(static), ubicar_puntos(rutas, static), th


@st.cache_data(ttl=3 * 3600, show_spinner="Descargando el pronóstico GFS…")
def gfs_en_vivo():
    return get_gfs_forecast(forecast_hours=72, cache_path=str(APP / "gfs_cache.npz"), cache_max_age_h=3)


@st.cache_data(show_spinner="Bajando el pronóstico a 3 km…")
def correr(fuente_key):
    static, modelo, rutas, th = recursos()
    fuente, aviso = FUENTES[fuente_key], None
    if fuente == "vivo":
        try:
            X, times = gfs_en_vivo()
        except Exception:  # sin internet o límite de la API
            fuente = FUENTES["Pronóstico guardado"]
            aviso = "Sin conexión con Open-Meteo: se muestra el último pronóstico guardado."
    if fuente != "vivo":
        d = np.load(fuente)
        X, times = d["X"], d["times"]
    times = np.asarray(times).astype(str)
    Y, Yg = modelo.predecir(X, times), gfs_a_3km(X, static)
    temp = {"unblur": Y[..., 1] - 273.15, "gfs": Yg[..., 1] - 273.15}
    return times, riesgo_por_punto(Y, times, rutas, th), riesgo_por_punto(Yg, times, rutas, th), aviso, temp


def lima(t):
    return datetime.strptime(str(t), "%Y%m%d%H") - timedelta(hours=5)


def nombre(p):
    return CORTO.get(p, re.sub(r"\s*\(.*\)", "", p))


def fecha_txt(d):
    return f"{DIAS[d.weekday()]} {d.day} {MESES[d.month - 1]}"


class Viajes:
    """Condiciones en cada punto de la ruta a la hora estimada de paso."""

    def __init__(self, tabla, r_ruta):
        self.r = r_ruta
        self.idx = {(p, t): f for (p, t), f in tabla.set_index(["punto", "time_utc"]).iterrows()}

    def puntos(self, salida):
        out = []
        for _, p in self.r.iterrows():
            paso = salida + timedelta(minutes=int(p.min_desde_origen))
            t = (paso + timedelta(hours=5, minutes=30)).strftime("%Y%m%d%H")   # hora UTC más cercana
            f = self.idx.get((p.punto, t))
            if f is None:
                return None
            niveles = {k: ui.LETRA[f[k]] for k in ORDEN_RIESGO}
            n = ui.LETRA[f.nivel]
            principal = next((k for k in ORDEN_RIESGO if niveles[k] == n), None) if n != "B" else None
            out.append(dict(punto=nombre(p.punto), alt=int(p.altitud_m), paso=paso, hhmm=paso.strftime("%H:%M"),
                            lat=float(p.lat), lon=float(p.lon), tutc=t,
                            t=f.T_C, hr=f.HR, viento=f.viento_ms * 3.6, n=n, niveles=niveles, principal=principal))
        return out

    @staticmethod
    def peor(pts):
        return max(pts, key=lambda d: "BMA".index(d["n"]))


def estado(d):
    if d["n"] == "B":
        return "sin hielo" if d["t"] < 4 else "despejado"
    return ui.NOMBRE_RIESGO[d["principal"]]


# --- Estado ------------------------------------------------------------------------
if "vista" not in st.session_state:
    st.session_state.vista = "inicio"

static, modelo, rutas, th = recursos()

fuente_key = st.session_state.get("fuente", list(FUENTES)[0])
times, tabla_u, tabla_g, aviso, temp = correr(fuente_key)
ini, fin = lima(times[0]), lima(times[-1])
base = (ini + timedelta(hours=2)).replace(minute=0)
base = base.replace(hour=18) if base.hour <= 18 else (base + timedelta(days=1)).replace(hour=18)
actualizado = f"GFS {fecha_txt(ini)} {ini.strftime('%H:%M')}" + (" (guardado, sin conexión)" if aviso else "")

c0, c1, c2 = st.columns([1.05, 3.4, 1], vertical_alignment="center")
with c0:
    html(ui.marca())
with c2:
    with st.popover("Fuente de datos", use_container_width=True):
        st.radio("Pronóstico", list(FUENTES), key="fuente", label_visibility="collapsed")
with c1:
    ruta = st.segmented_control("Ruta", list(RUTAS_TXT), format_func=lambda r: RUTAS_TXT[r], default="Lima-Huaraz",
                                label_visibility="collapsed", key="ruta") or "Lima-Huaraz"
r_ruta = rutas[rutas.ruta == ruta].sort_values("orden")
paso_alto = r_ruta.loc[r_ruta.altitud_m.idxmax()]
V, Vg = Viajes(tabla_u, r_ruta), Viajes(tabla_g, r_ruta)

salidas = [base + timedelta(hours=k) for k in range(24)]
viajes = [(s, V.puntos(s)) for s in salidas]
viajes = [(s, v) for s, v in viajes if v]
if not viajes:
    st.error("El pronóstico cargado no cubre esta ruta. Elige otra fuente de datos.")
    st.stop()
nivel_sal = {s: V.peor(v)["n"] for s, v in viajes}

# ventana recomendada: el primer bloque con el menor riesgo (hasta 3 salidas seguidas)
mejor = min(nivel_sal.values(), key="BMA".index)
inicio_v = next(s for s, n in nivel_sal.items() if n == mejor)
ventana = [inicio_v]
while len(ventana) < 3 and nivel_sal.get(ventana[-1] + timedelta(hours=1)) == mejor:
    ventana.append(ventana[-1] + timedelta(hours=1))
if mejor == "B":
    titulo = (f"Sal entre las {ventana[0]:%H:%M} y las {ventana[-1]:%H:%M}." if len(ventana) > 1
              else f"Sal a las {ventana[0]:%H:%M}.")
else:
    titulo = f"No hay ventana sin riesgo. La menos riesgosa: {ventana[0]:%H:%M}."

# aviso: primer bloque de salidas con el mayor riesgo
peor_n = max(nivel_sal.values(), key="BMA".index)
if peor_n == "B":
    aviso_txt, aviso_n = "Todas las salidas analizadas tienen riesgo bajo en los pasos.", "B"
else:
    bloque = [s for s, n in nivel_sal.items() if n == peor_n]
    j = 1
    while j < len(bloque) and bloque[j] - bloque[j - 1] == timedelta(hours=1):
        j += 1
    bloque = bloque[:j]
    pts = [V.peor(dict(viajes)[s]) for s in bloque]
    p0 = pts[0]["punto"]
    horas = [d["paso"] for d in pts if d["punto"] == p0]
    motivo = ui.NOMBRE_RIESGO[pts[0]["principal"]]
    rango = (f"entre las {bloque[0]:%H:%M} y las {bloque[-1]:%H:%M}" if len(bloque) > 1 else f"a las {bloque[0]:%H:%M}")
    cruce = (f"de {horas[0]:%H:%M} a {horas[-1]:%H:%M}" if len(horas) > 1 else f"a las {horas[0]:%H:%M}")
    aviso_txt = f"Si sales {rango}, cruzarías {p0} {cruce}, con posible {motivo}."
    aviso_n = peor_n

BLOQUES = {"Noche · 18 a 00 h": 18, "Madrugada · 01 a 07 h": 1, "Día · 08 a 14 h": 8}
def bloque_de(s):
    return next(k for k, h in BLOQUES.items() if (s.hour - h) % 24 < 7)
horas_ok = [s for s, _ in viajes]
if st.session_state.get("ruta_prev") != ruta:      # al cambiar de ruta, mostrar el bloque de la ventana segura
    st.session_state.bloque = bloque_de(ventana[0]); st.session_state.ruta_prev = ruta


def horas_bloque(b):
    h0 = BLOQUES[b]
    return [s for s in horas_ok if (s.hour - h0) % 24 < 7]


def selector(clave, opciones, defecto):
    return st.segmented_control("Salida", opciones, format_func=lambda s: s.strftime("%H:%M"), default=defecto,
                                key=clave, label_visibility="collapsed") or defecto


# --- Pantallas ----------------------------------------------------------------------
if st.session_state.vista == "inicio":
    caras = [(s.strftime("%H:%M"), nivel_sal[s], s in ventana) for s, _ in viajes]
    izq, der = st.columns([2.05, 1], gap="medium")
    with izq:
        html(ui.hero(RUTAS_TXT[ruta], titulo, aviso_txt, aviso_n, caras,
                     ui.ilustracion(nombre(paso_alto.punto), int(paso_alto.altitud_m)),
                     f"Salidas desde {fecha_txt(base)} · {actualizado}"))
        cb, cs = st.columns([1.25, 2.6], vertical_alignment="center")
        with cb:
            b = st.selectbox("Salidas", list(BLOQUES), key="bloque", label_visibility="collapsed")
        tabla_horas = horas_bloque(b) or horas_ok[:7]
        defecto = ventana[0] if ventana[0] in tabla_horas else tabla_horas[0]
        with cs:
            sel = selector(f"sal_inicio_{b}", tabla_horas, defecto)
        filas = []
        for s in tabla_horas:
            v = dict(viajes)[s]
            dia = DIAS[s.weekday()] if s.date() != base.date() else ""
            filas.append((s.strftime("%H:%M"), dia, [(d["hhmm"], d["n"], d["principal"]) for d in v]))
        html(ui.tabla_salidas([d["punto"] for d in viajes[0][1]], filas, sel.strftime("%H:%M")))
    with der:
        v = dict(viajes)[sel]
        n = V.peor(v)["n"]
        p = V.peor(v)
        if n == "B":
            frio = min(v, key=lambda d: d["t"])
            ver = f"Buena hora para salir: {frio['punto']} a las {frio['hhmm']} con {frio['t']:.1f} °C."
        else:
            ver = f"{'Precaución' if n == 'M' else 'Mejor no salir a esta hora'}: {ui.NOMBRE_RIESGO[p['principal']]} en {p['punto']} a las {p['hhmm']}."
        llegada = v[-1]["paso"]
        lleg = f"a {v[-1]['punto']} {llegada:%H:%M}" + (f" ({DIAS[llegada.weekday()]})" if llegada.date() != sel.date() else "")
        html(ui.panel_salida(sel.strftime("%H:%M"), lleg, n, ver,
                                [(d["punto"], d["hhmm"], d["t"], estado(d), d["n"]) for d in v]))
        st.session_state.salida = sel
        if st.button("Ver el mapa del viaje", type="primary", use_container_width=True):
            st.session_state.vista = "mapa"; st.rerun()
        if st.button("Plan para el conductor (sin señal)", type="secondary", use_container_width=True):
            st.session_state.vista = "plan"; st.rerun()

elif st.session_state.vista == "mapa":
    izq, der = st.columns([2.6, 1], gap="medium")
    with der:
        with st.container(key="panel"):
            html(ui.TOLDO.replace("border-radius:20px 20px 0 0", "border-radius:0;margin:0 -16px"))
            modo = st.segmented_control("Mapa", ["Ilustrado", "Relieve 3D"], default="Ilustrado", key="modo_mapa",
                                        label_visibility="collapsed") or "Ilustrado"
            vista = st.segmented_control("Vista", ["unblur", "gfs"], default="unblur", key="vista_mapa",
                                         format_func={"unblur": "Unblur · 3 km", "gfs": "GFS · 27 km"}.get,
                                         label_visibility="collapsed") or "unblur"
            tabla_horas = horas_bloque(st.session_state.get("bloque", list(BLOQUES)[0])) or horas_ok[:7]
            defecto = st.session_state.get("salida", tabla_horas[0])
            sel = selector(f"sal_mapa_{tabla_horas[0]:%H}", tabla_horas, defecto if defecto in tabla_horas else tabla_horas[0])
            v = dict(viajes)[sel] if vista == "unblur" else Vg.puntos(sel)
            html(ui.lista_puntos([(d["punto"], d["hhmm"], d["t"], d["hr"], d["n"], d["niveles"]) for d in v]))
            if st.button("Plan para el conductor", type="primary", use_container_width=True):
                st.session_state.salida = sel; st.session_state.vista = "plan"; st.rerun()
            if st.button("← Volver al horario", type="secondary", use_container_width=True):
                st.session_state.vista = "inicio"; st.rerun()
    with izq:
        vu, vg = dict(viajes)[sel], Vg.puntos(sel)
        if vista == "unblur":
            p = V.peor(vu)
            if p["n"] == "B":
                frio = min(vu, key=lambda d: d["t"])
                guia = ("#2f8a5b", ["¡Buen viaje!", f"Saliendo a las {sel:%H:%M}, todo el", "tramo está en riesgo bajo.",
                                    f"Lo más frío: {frio['punto']} {frio['t']:.1f} °C."])
            else:
                guia = ("#d0335c" if p["n"] == "A" else "#b9790a",
                        [f"¡Ojo! Si sales a las {sel:%H:%M},", f"pasas {p['punto']} a las {p['hhmm']}",
                         f"con {p['t']:.1f} °C: {ui.NOMBRE_RIESGO[p['principal']]}.",
                         f"Mejor sal a las {ventana[0]:%H:%M}." if mejor == "B" else "Coordina con la base."])
        else:
            no_ve = [a["punto"] for a, b in zip(vu, vg) if "BMA".index(b["n"]) < "BMA".index(a["n"])]
            falsa = [a["punto"] for a, b in zip(vu, vg) if "BMA".index(b["n"]) > "BMA".index(a["n"])]
            lineas = ["Con el GFS todo se ve borroso:"]
            if no_ve:
                lineas.append(f"no ve el riesgo en {no_ve[0]}")
            if falsa:
                lineas.append(f"y da falsa alarma en {falsa[0]}." if no_ve else f"da falsa alarma en {falsa[0]}.")
            if not no_ve and not falsa:
                lineas += ["a esta hora coincide con", "Unblur. Prueba otra salida."]
            else:
                lineas.append("Por eso bajamos a 3 km.")
            guia = ("#b9790a", lineas)
        if modo == "Ilustrado":
            html(ui.mapa([(d["punto"], d["hhmm"], d["alt"], d["n"]) for d in v], vista, guia,
                         RUTAS_TXT[ruta].split(" → ")[0], ruta == "Lima-Huaraz"))
        else:
            alto = max(v, key=lambda d: d["alt"])
            k = list(times).index(alto["tutc"])
            fuente_txt = "Unblur · 3 km" if vista == "unblur" else "GFS interpolado · 27 km"
            html(f'''<div style="{ui.GLASS};padding:8px 14px;display:flex;align-items:center;gap:16px;flex-wrap:wrap;font-family:Inter,sans-serif;color:#1f3a68">
<span style="font-family:Poppins,sans-serif;font-weight:600;font-size:15px">Relieve 3D · temperatura a las {alto["hhmm"]}</span>
<span style="font-size:12.5px;color:#3d5a8a">cuando el bus cruza {alto["punto"]} ({alto["alt"]} m) · {fuente_txt} · arrastra para girar 360°</span>
<span style="margin-left:auto">{relieve.leyenda_temp()}</span></div>''')
            st.pydeck_chart(relieve.deck(static, temp[vista][k], v), height=560, use_container_width=True)

else:  # plan para el conductor
    sel = st.session_state.get("salida", ventana[0])
    v = dict(viajes).get(sel) or viajes[0][1]
    p = V.peor(v)
    if p["n"] == "B":
        frio = min(v, key=lambda d: d["t"])
        resumen = f"Todo el tramo en riesgo bajo. Lo más frío: {frio['punto']} a las {frio['hhmm']}, {frio['t']:.0f} °C."
    else:
        resumen = f"Cuidado: {ui.NOMBRE_RIESGO[p['principal']]} en {p['punto']} ({p['hhmm']})."
    pasos = []
    for k, d in enumerate(v):
        nota = "Punto más alto" + f" ({d['alt']} m)" if d["alt"] == max(x["alt"] for x in v) else ""
        pasos.append((d["punto"], d["hhmm"], d["n"], f"{d['t']:.0f} °C · {estado(d)}", nota))
    alerta = None
    if aviso_n != "B" and sel not in [s for s in nivel_sal if nivel_sal[s] == peor_n]:
        alerta = aviso_txt + " Avisa a la base antes de cambiar la hora."
    tel = ui.telefono(RUTAS_TXT[ruta], fecha_txt(sel), sel.strftime("%H:%M"), resumen, p["n"], pasos, alerta)
    izq, der = st.columns([1, 1.1], gap="large")
    with izq:
        html(tel)
    with der:
        st.markdown("### Plan del conductor")
        st.markdown("El jefe de operaciones lo envía antes de salir. El conductor lo guarda en el celular "
                    "y **lo puede abrir sin señal** en la puna.")
        st.download_button("Guardar plan (abre sin señal)", ui.pagina_offline(tel, "Plan de viaje · Unblur Vía"),
                           file_name=f"plan_{ruta}_{sel:%Y%m%d_%H%M}.html", mime="text/html", type="primary",
                           use_container_width=True)
        with st.expander("Mensaje para WhatsApp"):
            st.code(plan_offline(tabla_u, rutas, ruta, sel, th), language=None, wrap_lines=True)
        if st.button("← Volver al horario", type="secondary", use_container_width=True):
            st.session_state.vista = "inicio"; st.rerun()

st.markdown('<div class="pie">Es un pronóstico, no una garantía. Confirma el estado de la vía antes de salir. '
            'Modelo Unblur (3 km) entrenado en la Hackathon IA PUCP 2026 sobre GFS de Open-Meteo.</div>',
            unsafe_allow_html=True)
