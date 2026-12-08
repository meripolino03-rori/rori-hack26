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
import ui2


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
[data-testid="stAppViewContainer"] {background: #f2efe9;}
.st-key-horario {background:#faf8f4; border-radius:24px; padding:16px 20px; box-shadow:0 10px 30px rgba(35,38,46,.08), inset 0 1px 0 #fff;}
.st-key-tarjeta {background:#faf8f4;box-shadow:0 10px 30px rgba(35,38,46,.08), inset 0 1px 0 #fff; border-radius:24px; padding:16px 20px; overflow:hidden;}
.st-key-tarjeta div.stButton > button {border-radius:999px !important; min-height:40px;}
.st-key-tarjeta div.stButton > button[kind="primary"] {background:#1f56e0 !important; color:#fff !important; border:none !important; box-shadow:0 8px 18px rgba(31,86,224,.3) !important; font-weight:700 !important; font-size:16px !important; min-height:46px !important;}
.st-key-tarjeta div.stButton > button[kind="primary"]:hover {background:#2a63f0 !important;}
.st-key-tarjeta div.stButton > button[kind="primary"] p {font-weight:800 !important; font-size:16px !important;}
.st-key-plancard {background:#faf8f4; border-radius:24px; padding:18px 22px; box-shadow:0 10px 30px rgba(35,38,46,.08), inset 0 1px 0 #fff;}
.st-key-plancard [data-testid="stButtonGroup"] button {border-radius:999px !important; min-height:32px !important;}
.st-key-tarjeta div.stButton > button[kind="secondary"] {background:#f2efe9 !important; color:#23262e !important; border:none !important; box-shadow:0 4px 12px rgba(35,38,46,.08), inset 0 1px 0 #fff !important;}
.st-key-rutas [data-testid="stButtonGroup"] button {border-radius:999px !important; background:#faf8f4; border:none; box-shadow:0 4px 12px rgba(35,38,46,.07); min-height:38px !important; padding:2px 14px !important;}
.st-key-rutas [data-testid="stButtonGroup"] > div, .st-key-horario [data-testid="stButtonGroup"] > div {gap:6px !important; flex-wrap:wrap !important;}
.st-key-horario [data-testid="stButtonGroup"] button {min-height:30px !important; padding:0 12px !important; font-size:13px !important; border-radius:999px !important; border:none !important; background:#f2efe9; box-shadow:inset 0 1px 2px rgba(35,38,46,.08);}
.st-key-horario [data-testid="stButtonGroup"] > div {background:#e6efff; padding:4px; border-radius:999px; box-shadow:0 0 0 2px #1f56e0 inset;}
.st-key-horario [data-testid="stSelectbox"] div[data-baseweb="select"] > div {min-height:32px; border-radius:10px;}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {display: none;}
.block-container {padding-top: 0.7rem; padding-bottom: 0.4rem; padding-left: 2rem; padding-right: 2rem; max-width: 1640px;}
[data-testid="stVerticalBlock"] {gap: 0.5rem;}
[data-testid="stButtonGroup"] button {min-height: 34px !important; padding: 2px 12px !important;}
html, body, p, span, div, label, button {font-family: Inter, -apple-system, system-ui, sans-serif;}
[data-testid="stButtonGroup"] button {border-radius: 12px !important; font-weight: 700 !important;}
[data-testid="stButtonGroup"] button[aria-checked="true"], [data-testid="stButtonGroup"] button[kind*="Active"]
  {background: #1f56e0 !important; color: #fff !important; border-color: #1f56e0 !important;}
div.stButton > button, .stDownloadButton > button {border-radius: 14px; font-weight: 700; min-height: 40px;}
div.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {background: #1f56e0; border: none; border-radius: 999px; min-height: 48px; box-shadow: 0 8px 18px rgba(31,86,224,.3);}
div.stButton > button[kind="secondary"] {background: #f2efe9; color: #23262e; border: none; border-radius: 999px; min-height: 48px; box-shadow: 0 4px 12px rgba(35,38,46,.08), inset 0 1px 0 #fff;}
[data-testid="stExpander"] details {border:none !important; background:#f2efe9; border-radius:16px;}
.st-key-telcol {background:#e6e9ef; border-radius:24px; padding:24px 0; align-items:center;}
.st-key-panel {background:#faf8f4; border-radius:24px; box-shadow:0 10px 30px rgba(35,38,46,.08), inset 0 1px 0 #fff; padding:14px 14px 12px 14px; overflow:hidden;}
.st-key-panel [data-testid="stButtonGroup"] button {border-radius:999px !important; min-height:32px !important;}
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

c0, c1, c2 = st.columns([2, 7, 3], gap="medium", vertical_alignment="center")
with c0:
    html(ui2.marca())
with c2:
    with st.popover(f"{fecha_txt(base)} · GFS {ini:%H:%M}" + (" · guardado" if aviso else ""), use_container_width=True):
        st.radio("Pronóstico", list(FUENTES), key="fuente", label_visibility="collapsed")
with c1, st.container(key="rutas"):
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
while len(ventana) < 4 and nivel_sal.get(ventana[-1] + timedelta(hours=1)) == mejor:
    ventana.append(ventana[-1] + timedelta(hours=1))
if mejor == "B":
    titulo = (f"Sal entre las {ventana[0]:%H:%M} y las {ventana[-1]:%H:%M}." if len(ventana) > 1
              else f"Sal a las {ventana[0]:%H:%M}.")
else:
    titulo = f"No hay ventana sin riesgo. La menos riesgosa: {ventana[0]:%H:%M}."

# aviso: primer bloque de salidas con el mayor riesgo
peor_n = max(nivel_sal.values(), key="BMA".index)
if peor_n == "B":
    aviso_txt, aviso_n, aviso_ic = "Todas las salidas analizadas tienen riesgo bajo en los pasos.", "B", "luna"
else:
    bloque = [s for s, n in nivel_sal.items() if n == peor_n]
    j = 1
    while j < len(bloque) and bloque[j] - bloque[j - 1] == timedelta(hours=1):
        j += 1
    bloque = bloque[:j]
    pts = [V.peor(dict(viajes)[s]) for s in bloque]
    p0 = pts[0]["punto"]
    horas = [d["paso"] for d in pts if d["punto"] == p0]
    tipos = []
    for d in pts:
        if d["principal"] and ui.NOMBRE_RIESGO[d["principal"]] not in tipos:
            tipos.append(ui.NOMBRE_RIESGO[d["principal"]])
    motivo = " o ".join(tipos)
    aviso_ic = ui2.ICONO[pts[-1]["principal"]] if pts[-1]["principal"] else "hielo"
    rango = (f"entre las {bloque[0]:%H:%M} y las {bloque[-1]:%H:%M}" if len(bloque) > 1 else f"a las {bloque[0]:%H:%M}")
    cruce = (f"de {horas[0]:%H:%M} a {horas[-1]:%H:%M}" if len(horas) > 1 else f"a las {horas[0]:%H:%M}")
    aviso_txt = f"Si partes {rango}, cruzarás {p0} {cruce}, con posible {motivo}."
    aviso_n = peor_n

BLOQUES = {"Noche": 18, "Madrugada": 1, "Día": 8}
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
    tabla_horas = horas_bloque(st.session_state.get("bloque", list(BLOQUES)[0])) or horas_ok[:7]
    defecto = ventana[0] if ventana[0] in tabla_horas else tabla_horas[0]
    sel = st.session_state.get(f"sal_inicio_{st.session_state.get('bloque')}") or defecto
    if sel not in tabla_horas:
        sel = defecto
    v = dict(viajes)[sel]
    alto = max(v, key=lambda d: d["alt"])

    def noche(s):
        h = (s + timedelta(minutes=int(paso_alto.min_desde_origen))).hour
        return h >= 18 or h < 6

    fichas = "".join(ui2.ficha(s.strftime("%H:%M"), nivel_sal[s], V.peor(dict(viajes)[s])["principal"], s == sel, noche(s))
                     for s in tabla_horas)
    if mejor == "B":
        ta, tb = "Parte entre las", (f"{ventana[0]:%H:%M} y {ventana[-1]:%H:%M}" if len(ventana) > 1 else f"{ventana[0]:%H:%M}")
        if len(ventana) == 1:
            ta = "Parte a las"
        cruces = [next(d for d in dict(viajes)[s] if d["alt"] == alto["alt"]) for s in ventana]
        tmin = min(c["t"] for c in cruces)
        porque = (f"{alto['punto']} ({alto['alt']} m) es el punto crítico. Partiendo en esa ventana lo cruzas entre las "
                  f"{cruces[0]['hhmm']} y las {cruces[-1]['hhmm']}, con {tmin:.1f} °C como mínimo y sin alertas.")
        sig = ventana[-1] + timedelta(hours=1)
        if sig in nivel_sal and nivel_sal[sig] != "B":
            ps = V.peor(dict(viajes)[sig])
            porque += f" A las {sig:%H:%M} ya aparece {ui.NOMBRE_RIESGO[ps['principal']]} en {ps['punto']}."
        elif sig in nivel_sal:
            porque += " Las salidas más tempranas dejan más margen antes del frío de madrugada."

    else:
        ta, tb = "Menor riesgo:", f"{ventana[0]:%H:%M}"
        porque = f"Ninguna salida evita el riesgo en {alto['punto']}. Esta es la de menor riesgo; coordina con la base antes de salir."
    llega = v[-1]["paso"]
    hero = None
    hero_args = (f"Ventana segura · salidas desde {RUTAS_TXT[ruta].split(' → ')[0]} · {fecha_txt(base)} · {actualizado}",
                    ta, tb, aviso_txt, aviso_n, fichas, porque)
    svg, marcas, lima = ui2.paisaje(RUTAS_TXT[ruta].split(" → ")[0], sel.strftime("%H:%M"), alto["punto"], alto["alt"],
                              f"{alto['hhmm']} · {alto['t']:.1f} °C · {estado(alto)}", v[-1]["punto"], llega.strftime("%H:%M"))
    html(ui2.hero(*hero_args, lima=lima, aviso_ic=aviso_ic)(svg, marcas))

    izq, der = st.columns([9, 3], gap="medium")
    with izq, st.container(key="horario"):
        ct, cb, cs = st.columns([0.85, 1, 2.9], vertical_alignment="center")
        with ct:
            html('<span style="font-family:Poppins,sans-serif;font-weight:700;font-size:18px;color:#23262e;white-space:nowrap">Elige tu salida</span>')
        with cb:
            b = st.selectbox("Salidas", list(BLOQUES), key="bloque", label_visibility="collapsed")
        tabla_horas = horas_bloque(b) or horas_ok[:7]
        with cs:
            sel = selector(f"sal_inicio_{b}", tabla_horas, sel if sel in tabla_horas else tabla_horas[0])
        filas = ""
        for s in tabla_horas:
            vv = dict(viajes)[s]
            dia = DIAS[s.weekday()] if s.date() != base.date() else ""
            filas += ui2.fila_viaje(s.strftime("%H:%M"), dia, vv[-1]["hhmm"],
                                    [(d["hhmm"], d["n"], d["principal"], d["punto"]) for d in vv], s == sel, noche(s))
        html(ui2.horario([d["punto"] for d in v], filas))
    with der, st.container(key="tarjeta"):
        v = dict(viajes)[sel]
        vg = Vg.puntos(sel)
        frio = min(v, key=lambda d: d["t"])
        g = next(d for d in vg if d["punto"] == frio["punto"])
        llega = v[-1]["paso"]
        dur = llega - sel
        lleg = (f"Llega a {v[-1]['punto']} a las {llega:%H:%M}" + (f" del {DIAS[llega.weekday()]}" if llega.date() != sel.date() else "")
                + f" · {dur.seconds // 3600} h {dur.seconds % 3600 // 60:02d}")
        html(ui2.tarjeta(sel.strftime("%H:%M"), lleg, V.peor(v)["n"], f"{frio['punto']} {frio['hhmm']}", frio["t"], g["t"],
                         g["t"] - frio["t"], frio["punto"]))
        st.session_state.salida = sel
        if st.button("Ver el mapa del viaje  →", type="primary", use_container_width=True):
            st.session_state.vista = "mapa"; st.rerun()
        if st.button("Plan para el conductor (sin señal)", type="secondary", use_container_width=True):
            st.session_state.vista = "plan"; st.rerun()

elif st.session_state.vista == "mapa":
    izq, der = st.columns([8, 4], gap="medium")
    with der:
        with st.container(key="panel"):
            html('<span style="font-family:Poppins,sans-serif;font-weight:700;font-size:22px;color:#23262e">Mapa del viaje</span>')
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
                        [f"¡Ojo! Si partes a las {sel:%H:%M},", f"pasas {p['punto']} a las {p['hhmm']}",
                         f"con {p['t']:.1f} °C: {ui.NOMBRE_RIESGO[p['principal']]}.",
                         f"Mejor parte a las {ventana[0]:%H:%M}." if mejor == "B" else "Coordina con la base."])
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
    izq, der = st.columns([5, 7], gap="medium")
    with der, st.container(key="plancard"):
        html('<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:28px;color:#23262e">Plan del conductor</div>'
             '<div style="font-size:14px;color:#3a4373;margin-top:2px">Lo envía el jefe de operaciones antes de salir. '
             'El conductor lo guarda en el celular y <b>lo abre sin señal</b> en la puna.</div>')
        horas_plan = horas_bloque(st.session_state.get("bloque", list(BLOQUES)[0])) or horas_ok[:7]
        actual = st.session_state.get("salida", ventana[0])
        sel = st.segmented_control("Salida", horas_plan, format_func=lambda s: s.strftime("%H:%M"),
                                   default=actual if actual in horas_plan else horas_plan[0], key="sal_plan",
                                   label_visibility="collapsed") or (actual if actual in horas_plan else horas_plan[0])
        st.session_state.salida = sel
        v = dict(viajes).get(sel) or viajes[0][1]
        p = V.peor(v)
        llega = v[-1]["paso"]
        dur = llega - sel
        badge = {"B": ("#e9ecf2", "#3e4452", "Sin alertas"), "M": ("#fff1c7", "#7a5a00", "Riesgo medio"), "A": ("#ffd9e1", "#a3173d", "Riesgo alto")}[p["n"]]
        tile = lambda k, v_, extra="": (f'<div style="background:#f2efe9;border-radius:16px;padding:12px 14px;{extra}">'
                                        f'<div style="font-size:11px;font-weight:800;letter-spacing:1px;color:#6b7080">{k}</div>'
                                        f'<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:20px;color:#23262e">{v_}</div></div>')
        paso_n = lambda n, t, d: (f'<div style="display:flex;gap:10px;align-items:flex-start"><span style="flex:none;width:26px;height:26px;border-radius:50%;'
                                  f'background:#1f56e0;color:#fff;font-weight:800;display:flex;align-items:center;justify-content:center">{n}</span>'
                                  f'<div><b style="color:#23262e">{t}</b><div style="font-size:12.5px;color:#6b7080">{d}</div></div></div>')
        html(f'''<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:4px 0 12px;font-family:Inter,sans-serif">
{tile("SALIDA", sel.strftime("%H:%M"))}{tile("LLEGADA", llega.strftime("%H:%M") + ("<span style='font-size:12px;color:#6b7080'> " + DIAS[llega.weekday()] + "</span>" if llega.date() != sel.date() else ""))}
{tile("DURACIÓN", f"{dur.seconds // 3600} h {dur.seconds % 3600 // 60:02d}")}
<div style="background:{badge[0]};border-radius:14px;padding:10px 12px"><div style="font-size:11px;font-weight:800;letter-spacing:1px;color:{badge[1]}">RIESGO</div>
<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:18px;color:{badge[1]}">{badge[2]}</div></div></div>
<div style="font-size:12px;font-weight:800;letter-spacing:1.2px;color:#6b7080;margin-bottom:8px">CÓMO ENVIARLO</div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;font-family:Inter,sans-serif;font-size:13.5px">
{paso_n(1, "Guarda el plan", "Se descarga una página que abre sin internet.")}
{paso_n(2, "Envíalo al conductor", "Por WhatsApp, como archivo o como texto.")}
{paso_n(3, "Ábrelo en la ruta", "Funciona sin señal en la puna.")}</div>''')
        if p["n"] == "B":
            frio = min(v, key=lambda d: d["t"])
            resumen = f"Todo el tramo en riesgo bajo. Lo más frío: {frio['punto']} a las {frio['hhmm']}, {frio['t']:.0f} °C."
        else:
            resumen = f"Cuidado: {ui.NOMBRE_RIESGO[p['principal']]} en {p['punto']} ({p['hhmm']})."
        pasos = []
        for d in v:
            nota = f"Punto más alto ({d['alt']} m)" if d["alt"] == max(x["alt"] for x in v) else ""
            pasos.append((d["punto"], d["hhmm"], d["n"], f"{d['t']:.0f} °C · {estado(d)}", nota))
        alerta = None
        if aviso_n != "B" and sel not in [s for s in nivel_sal if nivel_sal[s] == peor_n]:
            alerta = aviso_txt + " Avisa a la base antes de cambiar la hora."
        tel = ui.telefono(RUTAS_TXT[ruta], fecha_txt(sel), sel.strftime("%H:%M"), resumen, p["n"], pasos, alerta)
        b1, b2 = st.columns(2)
        with b1:
            st.download_button("Guardar plan (abre sin señal)", ui.pagina_offline(tel, "Plan de viaje · Unblur Vía"),
                               file_name=f"plan_{ruta}_{sel:%Y%m%d_%H%M}.html", mime="text/html", type="primary",
                               use_container_width=True)
        with b2:
            if st.button("← Volver al horario", type="secondary", use_container_width=True):
                st.session_state.vista = "inicio"; st.rerun()
        with st.expander("Mensaje para WhatsApp (copiar y pegar)"):
            st.code(plan_offline(tabla_u, rutas, ruta, sel, th), language=None, wrap_lines=True)
    with izq, st.container(key="telcol"):
        html(tel)

st.markdown('<div class="pie">Es un pronóstico, no una garantía. Confirma el estado de la vía antes de salir. '
            'Modelo Unblur (3 km) entrenado en la Hackathon IA PUCP 2026 sobre GFS de Open-Meteo.</div>',
            unsafe_allow_html=True)
