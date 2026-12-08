"""
Unblur Vía · Vista 3D del relieve con la temperatura a 3 km.
"""
import unicodedata

import numpy as np
import pydeck as pdk

ESCALA = 2.5        # exageración vertical del relieve
BASE = 2000         # altitud que queda a nivel del piso
COL_RIESGO = {"B": [47, 138, 91], "M": [201, 138, 18], "A": [208, 51, 92]}


def _color_temp(t):
    """Paleta: bajo 0 °C azul hielo, 0–4 °C celeste, luego verde y tierra."""
    pal = [(-8, (37, 70, 160)), (-2, (70, 130, 220)), (0, (150, 200, 245)), (2, (215, 236, 250)),
           (5, (170, 214, 150)), (9, (120, 180, 100)), (14, (196, 178, 120)), (22, (176, 132, 84))]
    xs = [p[0] for p in pal]
    return [int(np.interp(t, xs, [p[1][k] for p in pal])) for k in range(3)]


def _ascii(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()


def deck(static, campo_t, puntos, margen=0.25):
    """campo_t: (70, 35) temperatura en °C. puntos: lista de dict(punto, lat, lon, alt, n, hhmm)."""
    lats, lons, dem = static["wrf_lats"], static["wrf_lons"], static["dem"]
    la = [p["lat"] for p in puntos]; lo = [p["lon"] for p in puntos]
    i0, i1 = np.searchsorted(lats, min(la) - margen), np.searchsorted(lats, max(la) + margen)
    j0, j1 = np.searchsorted(lons, min(lo) - margen), np.searchsorted(lons, max(lo) + margen)
    dlat, dlon = float(abs(lats[1] - lats[0]) / 2), float(abs(lons[1] - lons[0]) / 2)
    celdas = []
    for i in range(max(i0, 0), min(i1, len(lats))):
        for j in range(max(j0, 0), min(j1, len(lons))):
            y, x, t = float(lats[i]), float(lons[j]), float(campo_t[i, j])
            celdas.append(dict(poly=[[x - dlon, y - dlat], [x + dlon, y - dlat], [x + dlon, y + dlat], [x - dlon, y + dlat]],
                               z=max(float(dem[i, j]) - BASE, 0.0), color=_color_temp(t),
                               info=f"{t:.1f} °C · {dem[i, j]:.0f} m"))
    capa_relieve = pdk.Layer("PolygonLayer", celdas, get_polygon="poly", extruded=True, get_elevation="z",
                             elevation_scale=ESCALA, get_fill_color="color", pickable=True)
    ruta = [[p["lon"], p["lat"], (p["alt"] - BASE) * ESCALA + 500] for p in puntos]
    capa_ruta = pdk.Layer("PathLayer", [dict(path=ruta)], get_path="path", get_color=[255, 214, 120],
                          width_min_pixels=5, get_width=4, parameters={"depthTest": False})
    pines = [dict(pos=[p["lon"], p["lat"], (p["alt"] - BASE) * ESCALA + 500], color=COL_RIESGO[p["n"]],
                  info=f"{p['punto']} · pasa {p['hhmm']} · {p['t']:.1f} °C", txt=_ascii(f"{p['punto']} {p['hhmm']}"))
             for p in puntos]
    capa_pines = pdk.Layer("ScatterplotLayer", pines, get_position="pos", get_fill_color="color",
                           get_line_color=[255, 255, 255], line_width_min_pixels=3, stroked=True,
                           radius_min_pixels=9, pickable=True, parameters={"depthTest": False})
    capa_txt = pdk.Layer("TextLayer", pines, get_position="pos", get_text="txt", get_size=15,
                         get_color=[31, 58, 104], get_pixel_offset=[0, -22], font_weight=700, parameters={"depthTest": False},
                         background=True, get_background_color=[255, 255, 255, 230], background_padding=[6, 3])
    vista = pdk.ViewState(latitude=float(np.mean(la)) - 0.08, longitude=float(np.mean(lo)),
                          zoom=9.5, pitch=50, bearing=-15)
    return pdk.Deck(layers=[capa_relieve, capa_ruta, capa_pines, capa_txt], initial_view_state=vista,
                    map_style=None, tooltip={"text": "{info}"},
                    parameters={"clearColor": [0.91, 0.95, 0.99, 1]})


def leyenda_temp():
    pasos = [-6, -2, 0, 2, 5, 9, 14]
    cajas = "".join(f'<span style="display:inline-block;width:34px;height:10px;background:rgb{tuple(_color_temp(t))}"></span>'
                    for t in pasos)
    etiquetas = "".join(f'<span style="display:inline-block;width:34px;font-size:10px;text-align:center">{t}°</span>'
                        for t in pasos)
    return (f'<div style="font-family:Inter,sans-serif;color:#3d5a8a;font-size:11.5px;font-weight:600">'
            f'<div>{cajas}</div><div>{etiquetas}</div></div>')
