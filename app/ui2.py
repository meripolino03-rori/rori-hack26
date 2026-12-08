"""
Unblur Vía · Pantalla de inicio (diseño azul noche).
"""
from iconos3d import icono

NAVY, AZ, AM, ROSA = "#23262e", "#1f56e0", "#ffc247", "#ff6a5c"
FONDO_N = {"B": "rgba(255,255,255,.16)", "M": AM, "A": ROSA}
TIPO = {"hielo": "Hielo", "calzada": "Escarcha", "neblina": "Neblina", "viento": "Viento"}
ICONO = {"hielo": "hielo", "calzada": "frio", "neblina": "neblina", "viento": "viento"}


def logo(s=38):
    """Logo de Unblur Vía: cerro nevado con la carretera y un marco de enfoque."""
    return f'''<svg width="{s}" height="{s}" viewBox="0 0 48 48">
<defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7aa0ff"/><stop offset="1" stop-color="{AZ}"/></linearGradient></defs>
<rect x="1" y="1" width="46" height="46" rx="14" fill="url(#lg)"/>
<path d="M6 36 L18 18 L24 26 L30 14 L42 36 Z" fill="#fff"/>
<path d="M30 14 L26.5 20 L29 19 L31 21.5 L33.5 19.6 Z" fill="#cfe0ff"/>
<path d="M8 41 C16 37 22 36 26 32 C29 29 33 28 40 29" fill="none" stroke="{AM}" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="3.5 3"/>
<g fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".95">
<path d="M7 13 V8 H12"/><path d="M36 8 H41 V13"/></g></svg>'''


def marca():
    return (f'<div style="display:inline-flex;align-items:center;gap:10px;background:{NAVY};color:#fff;border-radius:999px;'
            f'padding:5px 18px 5px 5px;font-family:Poppins,sans-serif;font-weight:700;font-size:19px;white-space:nowrap">'
            f'{logo(36)}Unblur Vía</div>')


def ficha(hora, n, tipo, elegida, noche):
    if elegida:
        ic = icono("ok", 22)
        lab, bg, col, brd = "Elegida", "#fff", NAVY, f"3px solid {AZ}"
    else:
        ic = icono(ICONO[tipo] if tipo else ("luna" if noche else "sol"), 22)
        lab = "Sin alerta" if n == "B" else f"{TIPO[tipo]}<br><span style='font-weight:600'>{'medio' if n == 'M' else 'ALTO'}</span>"
        bg, col, brd = FONDO_N[n], ("#dbe7ff" if n == "B" else NAVY), "1px solid rgba(255,255,255,.12)"
    return (f'<div style="width:70px;height:82px;flex:none;border-radius:35px;background:{bg};border:{brd};display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;gap:2px;color:{col};box-sizing:border-box">{ic}'
            f'<b style="font-family:Poppins,sans-serif;font-size:14px">{hora}</b>'
            f'<span style="font-size:9px;font-weight:700;white-space:nowrap;line-height:1.05;text-align:center;{"color:" + AZ if elegida else ""}">{lab}</span></div>')


def paisaje(origen, hora_origen, paso, alt, info_paso, destino, hora_destino):
    svg = f'''<svg width="100%" height="70" viewBox="0 0 1360 70" preserveAspectRatio="none" style="position:absolute;left:0;right:0;bottom:0;display:block;opacity:.55">
<path d="M0,70 L0,52 L180,44 L330,50 L470,34 L560,42 L700,22 L790,36 L900,14 L980,30 L1090,8 L1170,28 L1260,18 L1360,30 L1360,70Z" fill="#ffffff" opacity=".10"/>
<path d="M0,70 L0,62 L260,56 L520,60 L760,48 L1000,54 L1200,44 L1360,50 L1360,70Z" fill="#ffffff" opacity=".14"/></svg>'''
    return svg, "", ""


def _porque(txt):
    frases = [f.strip() + ("" if f.strip().endswith(".") else ".") for f in txt.split(". ") if f.strip()]
    ics = ["termometro", "luna", "neblina"]
    out = ""
    for k, f in enumerate(frases):
        ic = "neblina" if "neblina" in f else ("hielo" if "hielo" in f else ics[min(k, 2)])
        borde = "border-top:1px solid rgba(255,255,255,.12);" if k else ""
        out += (f'<div style="display:flex;gap:10px;align-items:flex-start;padding:7px 0;{borde}">'
                f'<span style="flex:none;margin-top:1px">{icono(ic, 22)}</span>'
                f'<span style="font-size:13.5px;line-height:1.4;color:#fff">{f}</span></div>')
    return out


def hero(etiqueta, titulo_a, titulo_b, aviso, aviso_n, fichas_html, porque, lima="", aviso_ic="hielo"):
    col_av = {"B": ("#e9ecf2", "#3e4452"), "M": (AM, NAVY), "A": (ROSA, NAVY)}[aviso_n]
    return lambda svg, marcas: f'''<div style="display:flex;gap:24px;align-items:stretch;border-radius:24px;overflow:hidden;background:linear-gradient(135deg,#2a63f0,#1a4ed6);box-shadow:0 14px 30px rgba(31,86,224,.25);color:#fff;position:relative;font-family:Inter,sans-serif;padding:14px 24px 22px">{svg}
<div style="flex:1;min-width:0;position:relative;display:flex;flex-direction:column;justify-content:center;gap:10px">
<div style="font-size:12px;font-weight:700;letter-spacing:1.2px;color:#c9dbff">RECOMENDACIÓN</div>
<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:34px;line-height:1.1;display:flex;align-items:center;gap:12px;flex-wrap:wrap">{titulo_a}
<span style="background:#fff;color:{AZ};border-radius:999px;padding:2px 18px">{titulo_b}</span></div>
<div style="background:{col_av[0]};color:{col_av[1]};border-radius:12px;padding:9px 14px;font-weight:700;font-size:14px;display:flex;gap:10px;align-items:center;max-width:820px">{icono(aviso_ic if aviso_n != "B" else "luna", 24)}<span>{aviso}</span></div>
<div style="display:flex;gap:8px;align-items:center">{fichas_html}</div>
</div>
<div style="width:440px;flex:none;position:relative;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);border-radius:18px;padding:8px 18px">
<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:17px;margin-bottom:2px">¿Por qué esta hora?</div>{_porque(porque)}</div></div>'''


def fila_viaje(hora, dia, llega, puntos, sel, noche):
    """puntos: lista de (hhmm, nivel, tipo). Devuelve la fila de un viaje."""
    n_pts = len(puntos)
    W = 480
    xs = [24 + (W - 48) * k / max(n_pts - 1, 1) for k in range(n_pts)]
    peor = "A" if any(p[1] == "A" for p in puntos) else ("M" if any(p[1] == "M" for p in puntos) else "B")
    lin = f'<svg width="{W}" height="34" viewBox="0 0 {W} 34"><line x1="{xs[0]}" y1="11" x2="{xs[-1]}" y2="11" stroke="#dcdfe6" stroke-width="4" stroke-linecap="round"/>'
    for (hh, n, t, *_), x in zip(puntos, xs):
        if n == "B":
            lin += f'<circle cx="{x}" cy="11" r="5.5" fill="#fff" stroke="#cfd6e2" stroke-width="3"/>'
        else:
            lin += f'<circle cx="{x}" cy="11" r="10.5" fill="{AM if n == "M" else ROSA}"/><g transform="translate({x - 8} 3)">{icono(ICONO[t], 16)}</g>'
        lin += (f'<text x="{x}" y="32" text-anchor="middle" font-family="Inter,sans-serif" font-size="10.5" font-weight="{800 if n != "B" else 600}" '
                f'fill="{NAVY if n != "B" else "#6b7080"}">{hh}</text>')
    lin += "</svg>"
    riesgos = [p for p in puntos if p[1] != "B"]
    base_pill = ('height:26px;width:100%;box-sizing:border-box;border-radius:999px;display:flex;align-items:center;gap:6px;padding:0 12px 0 5px;'
                 'font-size:12px;white-space:nowrap;overflow:hidden;')
    if riesgos:
        p0 = next(p for p in puntos if p[1] == peor)
        hh, n, t = p0[:3]
        lugar = p0[3] if len(p0) > 3 else ""
        otros = sorted({TIPO[p[2]].lower() for p in riesgos if p[2] != t})
        txt = (f'<b>{TIPO[t]}{" fuerte" if n == "A" else ""}</b>&nbsp;en {lugar} · <b>{hh}</b>'
               + (f'<span style="opacity:.75">&nbsp;+ {" y ".join(otros)}</span>' if otros else ""))
        pill = (f'<span style="{base_pill}background:{AM if peor == "M" else ROSA};color:{NAVY}">'
                f'<span style="flex:none;width:20px;height:20px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">{icono(ICONO[t], 15)}</span>'
                f'<span style="overflow:hidden;text-overflow:ellipsis">{txt}</span></span>')
    else:
        pill = (f'<span style="{base_pill}background:#e9ecf2;color:#3e4452;font-weight:700">'
                f'<span style="flex:none;width:20px;height:20px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">{icono("ok", 15)}</span>'
                f'Viaje sin alertas</span>')
    ic = icono("luna" if noche else "sol", 24) if peor == "B" else icono(ICONO[next(p for p in puntos if p[1] == peor)[2]], 24)
    tag = f'<span style="font-size:10.5px;color:#6b7080;margin-left:4px">{dia}</span>' if dia else ""
    return (f'<div style="display:grid;grid-template-columns:30px 76px 480px minmax(200px,1fr);align-items:center;gap:8px;padding:0 10px;border-radius:12px;'
            f'{"background:#e6efff;border:2px solid " + AZ if sel else "border:2px solid transparent"};height:42px;box-sizing:border-box">{ic}'
            f'<div><b style="font-family:Poppins,sans-serif;font-size:15.5px;color:{NAVY}">{hora}</b>{tag}'
            f'<div style="font-size:10px;color:#6b7080;margin-top:-3px">llega {llega}</div></div>{lin}'
            f'<div style="align-self:start;margin-top:1px">{pill}</div></div>')


def horario(nombres, filas_html):
    n = len(nombres)
    W = 480
    pos = [(24 + (W - 48) * k / max(n - 1, 1)) for k in range(n)]
    ley = "".join(f'<span style="display:flex;align-items:center;gap:4px;background:#ece9e2;border-radius:999px;padding:2px 10px 2px 4px;'
                  f'font-size:11px;font-weight:700;color:{NAVY}">{icono(k, 18)}{t}</span>'
                  for k, t in [("hielo", "Hielo"), ("frio", "Escarcha"), ("neblina", "Neblina"), ("viento", "Viento")])
    paso = lambda k, t: (f'<span style="display:flex;align-items:center;gap:5px;font-size:12px;color:#3a4373;white-space:nowrap"><span style="flex:none;width:17px;height:17px;'
                         f'border-radius:50%;background:{AZ};color:#fff;font-weight:800;font-size:11px;display:flex;align-items:center;'
                         f'justify-content:center">{k}</span>{t}</span>')
    cab = "".join(f'<span style="position:absolute;left:{p:.0f}px;transform:translateX(-50%);white-space:nowrap">{nm}</span>'
                  for p, nm in zip(pos, nombres))
    return f'''<div style="font-family:Inter,sans-serif;color:{NAVY}">
<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin:0 0 4px">
<div style="display:flex;gap:14px">{paso(1, "<b>Cada fila es un viaje</b>")}{paso(2, "<b>Sigue la línea</b>")}{paso(3, "<b>Mira a la derecha</b>")}</div>
<span style="display:flex;gap:5px">{ley}</span></div>
<div style="display:grid;grid-template-columns:30px 76px 480px minmax(200px,1fr);gap:8px;padding:0 12px 0;font-size:11px;font-weight:700;color:#6b7080">
<span></span><span>Salida</span><div style="position:relative;height:14px">{cab}</div><span>Qué encontrarás</span></div>
<div style="display:flex;flex-direction:column;gap:0">{filas_html}</div></div>'''


def tarjeta(hora, llegada, n, frio_txt, frio_t, gfs_t, dif, punto):
    badge = {"B": "Sin alertas", "M": "Riesgo medio", "A": "Riesgo alto"}[n]
    badge_ic = icono("ok" if n == "B" else "hielo", 16)
    dif_txt = (f"lo ve {abs(dif):.1f} °C más {'cálido' if dif > 0 else 'frío'}" if abs(dif) >= 0.3 else "coincide con Unblur")
    return f'''<div style="font-family:Inter,sans-serif;color:{NAVY};position:relative">
<div style="display:flex;justify-content:space-between;align-items:center;position:relative"><span style="font-size:11px;font-weight:800;letter-spacing:1.4px;color:#6b7080">SALIDA ELEGIDA</span>
<span style="background:#e9ecf2;color:{NAVY};border-radius:999px;padding:3px 10px 3px 5px;font-size:12px;font-weight:700;display:inline-flex;align-items:center;gap:5px">{badge_ic}{badge}</span></div>
<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:48px;line-height:1.05;margin-top:4px;color:{AZ}">{hora}</div>
<div style="font-size:13px;font-weight:600;margin-bottom:8px">{llegada}</div>
<div style="background:#f2efe9;color:{NAVY};border-radius:16px;padding:8px 12px;display:flex;align-items:center;gap:10px;margin-bottom:8px">
<span style="width:38px;height:38px;border-radius:10px;background:#fff;display:flex;align-items:center;justify-content:center">{icono("termometro", 30)}</span>
<div style="flex:1"><b style="font-size:13.5px">Punto más frío</b><div style="font-size:11.5px;color:#6b7080">{frio_txt}</div></div>
<b style="font-family:Poppins,sans-serif;font-size:21px">{frio_t:.1f} °C</b></div>
<div style="background:#f2efe9;color:{NAVY};border-radius:16px;padding:8px 12px;display:flex;align-items:center;gap:10px">
<span style="width:38px;height:38px;border-radius:10px;background:#fff;display:flex;align-items:center;justify-content:center">{icono("neblina", 30)}</span>
<div style="flex:1"><b style="font-size:13.5px">El GFS 27 km decía</b><div style="font-size:11.5px;color:#6b7080">en {punto}: {dif_txt}</div></div>
<b style="font-family:Poppins,sans-serif;font-size:21px;color:#8a93bd">{gfs_t:.1f} °C</b></div></div>'''
