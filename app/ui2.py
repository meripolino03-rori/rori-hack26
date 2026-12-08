"""
Unblur Vía · Pantalla de inicio (diseño azul noche).
"""
from iconos3d import icono

NAVY, AZ, AM, ROSA = "#141c48", "#3d5af1", "#f8c22a", "#ff5d7d"
FONDO_N = {"B": "#1f2a66", "M": AM, "A": ROSA}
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
        ic = (f'<span style="width:22px;height:22px;border-radius:50%;background:{AZ};color:#fff;display:flex;align-items:center;'
              f'justify-content:center;font-weight:900;font-size:13px">✓</span>')
        lab, bg, col, brd = "Elegida", "#fff", NAVY, f"3px solid {AZ}"
    else:
        ic = icono(ICONO[tipo] if tipo else ("luna" if noche else "sol"), 22)
        lab = "Sin alerta" if n == "B" else f"{TIPO[tipo]}<br><span style='font-weight:600'>{'medio' if n == 'M' else 'ALTO'}</span>"
        bg, col, brd = FONDO_N[n], ("#c9d2ff" if n == "B" else NAVY), "1px solid rgba(255,255,255,.12)"
    return (f'<div style="width:70px;height:82px;flex:none;border-radius:35px;background:{bg};border:{brd};display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;gap:2px;color:{col};box-sizing:border-box">{ic}'
            f'<b style="font-family:Poppins,sans-serif;font-size:14px">{hora}</b>'
            f'<span style="font-size:9px;font-weight:700;white-space:nowrap;line-height:1.05;text-align:center;{"color:" + AZ if elegida else ""}">{lab}</span></div>')


def paisaje(origen, hora_origen, paso, alt, info_paso, destino, hora_destino):
    svg = f'''<svg width="100%" height="100%" viewBox="0 0 1360 440" preserveAspectRatio="xMidYMax slice" style="position:absolute;inset:0;display:block">
<rect width="1360" height="440" fill="{NAVY}"/><g transform="translate(0 120) scale(1 .73)">
<circle cx="1320" cy="300" r="18" fill="#ffe7a0"/><circle cx="1329" cy="293" r="16" fill="{NAVY}"/>
<g fill="#fff" opacity=".6"><circle cx="1180" cy="150" r="1.6"/><circle cx="1050" cy="220" r="1.4"/><circle cx="1120" cy="110" r="1.2"/><circle cx="900" cy="80" r="1.3"/><circle cx="700" cy="50" r="1.2"/></g>
<path d="M0,440 L0,415 L220,400 L420,385 L620,360 L780,330 L900,300 L980,250 L1060,280 L1140,210 L1220,260 L1360,240 L1360,440Z" fill="#26337f"/>
<path d="M980,250 L966,268 L976,265 L986,274 L996,262Z" fill="#fff"/><path d="M1140,210 L1126,228 L1137,225 L1146,234 L1156,222Z" fill="#fff"/>
<path d="M560,440 C640,430 740,415 830,395 C965,378 1040,340 1110,300 C1150,282 1180,276 1210,280 C1260,288 1310,305 1360,312 L1360,440Z" fill="#4a64f5"/>
<path d="M600,428 C680,420 760,408 830,393 C965,380 1045,342 1112,302 C1152,284 1182,279 1210,283 C1260,291 1310,306 1352,313" fill="none" stroke="{AM}" stroke-width="3" stroke-dasharray="8 7"/>
<g transform="translate(1166 262)"><rect x="0" y="0" width="36" height="21" rx="6" fill="#fff"/><rect x="4" y="4" width="8" height="6" rx="1.5" fill="{AZ}"/>
<rect x="14" y="4" width="8" height="6" rx="1.5" fill="{AZ}"/><rect x="24" y="4" width="7" height="6" rx="1.5" fill="{AZ}"/><circle cx="9" cy="22" r="3" fill="{NAVY}"/><circle cx="27" cy="22" r="3" fill="{NAVY}"/></g></g></svg>'''
    return svg, (f'<div style="position:absolute;right:230px;bottom:60px;background:#fff;color:{NAVY};border-radius:10px;padding:5px 10px;'
                 f'font-size:12px;font-weight:700;white-space:nowrap">{paso} {alt:,} m'.replace(",", " ") +
                 f'<div style="font-size:10.5px;color:{AZ}">{info_paso}</div></div>'
                 f'<span style="position:absolute;right:14px;bottom:44px;font-size:11.5px;font-weight:700">{destino} {hora_destino}</span>'), \
        (f'<span style="position:absolute;left:63%;bottom:4px;display:flex;align-items:center;gap:4px;font-size:11px;font-weight:700;'
         f'background:rgba(20,28,72,.6);padding:2px 8px;border-radius:6px;white-space:nowrap">{icono("bus", 18)} {origen} · {hora_origen}</span>')


def hero(etiqueta, titulo_a, titulo_b, aviso, aviso_n, fichas_html, porque, lima="", aviso_ic="hielo"):
    col_av = {"B": ("#e3f6ea", "#1f6b45"), "M": (AM, NAVY), "A": (ROSA, NAVY)}[aviso_n]
    ley = (f'<span style="display:flex;gap:12px;font-size:11.5px;font-weight:600;color:#c9d2ff">'
           f'<span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border:1.5px solid #c9d2ff;border-radius:3px"></span>Sin alerta</span>'
           f'<span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border-radius:50%;background:{AM}"></span>Riesgo medio</span>'
           f'<span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border-radius:50%;background:{ROSA}"></span>Riesgo alto</span></span>')
    return lambda svg, marcas: f'''<div style="display:flex;border-radius:24px;overflow:hidden;background:{NAVY};color:#fff;position:relative;font-family:Inter,sans-serif">{svg}
<div style="flex:1;padding:12px 24px 30px;position:relative;min-width:0">
<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:28px;margin:0 0 7px;display:flex;align-items:center;gap:10px;flex-wrap:wrap">{titulo_a}
<span style="background:{AZ};border-radius:12px;padding:0 12px">{titulo_b}</span></div>
<div style="background:{col_av[0]};color:{col_av[1]};border-radius:12px;padding:6px 12px;font-weight:700;font-size:13px;display:flex;gap:8px;align-items:center;max-width:760px">{icono(aviso_ic if aviso_n != "B" else "luna", 22)}{aviso}</div>
<div style="display:flex;justify-content:space-between;align-items:center;margin:8px 0 6px;max-width:760px"><span style="font-size:11px;font-weight:800;letter-spacing:1.4px;color:#aab4ef">HORA DE SALIDA</span>{ley}</div>
<div style="display:flex;gap:8px">{fichas_html}</div>{lima}</div>
<div style="width:380px;position:relative;align-self:stretch;flex:none">
<div style="position:absolute;left:20px;top:16px;right:20px"><div style="font-family:Poppins,sans-serif;font-weight:700;font-size:18px">¿Por qué esta hora?</div>
<div style="font-size:12.5px;color:#c9d2ff;margin-top:4px;line-height:1.45">{porque}</div></div>{marcas}</div></div>'''


def fila_viaje(hora, dia, llega, puntos, sel, noche):
    """puntos: lista de (hhmm, nivel, tipo). Devuelve la fila de un viaje."""
    n_pts = len(puntos)
    W = 480
    xs = [24 + (W - 48) * k / max(n_pts - 1, 1) for k in range(n_pts)]
    peor = "A" if any(p[1] == "A" for p in puntos) else ("M" if any(p[1] == "M" for p in puntos) else "B")
    lin = f'<svg width="{W}" height="34" viewBox="0 0 {W} 34"><line x1="{xs[0]}" y1="11" x2="{xs[-1]}" y2="11" stroke="#d5dbf5" stroke-width="4" stroke-linecap="round"/>'
    for (hh, n, t), x in zip(puntos, xs):
        if n == "B":
            lin += f'<circle cx="{x}" cy="11" r="5.5" fill="#fff" stroke="#c3cbef" stroke-width="3"/>'
        else:
            lin += f'<circle cx="{x}" cy="11" r="10.5" fill="{AM if n == "M" else ROSA}"/><g transform="translate({x - 8} 3)">{icono(ICONO[t], 16)}</g>'
        lin += (f'<text x="{x}" y="32" text-anchor="middle" font-family="Inter,sans-serif" font-size="10.5" font-weight="{800 if n != "B" else 600}" '
                f'fill="{NAVY if n != "B" else "#6b739a"}">{hh}</text>')
    lin += "</svg>"
    riesgos = [p for p in puntos if p[1] != "B"]
    if riesgos:
        hh, n, t = next(p for p in puntos if p[1] == peor)
        txt = f'Riesgo {"ALTO " if n == "A" else ""}de {TIPO[t].lower()} · {hh}'
        otros = sorted({TIPO[p[2]].lower() for p in riesgos if p[2] != t})
        if otros:
            txt += " · y " + " y ".join(otros)
        pill = f'<span style="background:{AM if peor == "M" else ROSA};color:{NAVY}">{txt}</span>'
    else:
        pill = '<span style="background:#e3f6ea;color:#1f7a4a">✓ Viaje sin alertas</span>'
    pill = pill.replace('<span style="', '<span style="height:25px;width:100%;box-sizing:border-box;border-radius:999px;display:flex;align-items:center;'
                                         'justify-content:center;font-weight:800;font-size:11.5px;white-space:nowrap;')
    ic = icono("luna" if noche else "sol", 24) if peor == "B" else icono(ICONO[next(p for p in puntos if p[1] == peor)[2]], 24)
    tag = f'<span style="font-size:10.5px;color:#6b739a;margin-left:4px">{dia}</span>' if dia else ""
    return (f'<div style="display:grid;grid-template-columns:30px 76px 480px minmax(200px,1fr);align-items:center;gap:8px;padding:0 10px;border-radius:12px;'
            f'{"background:#e9edff;border:2px solid " + AZ if sel else "border:2px solid transparent"};height:42px;box-sizing:border-box">{ic}'
            f'<div><b style="font-family:Poppins,sans-serif;font-size:15.5px;color:{NAVY}">{hora}</b>{tag}'
            f'<div style="font-size:10px;color:#6b739a;margin-top:-3px">llega {llega}</div></div>{lin}'
            f'<div style="align-self:start;margin-top:1px">{pill}</div></div>')


def horario(nombres, filas_html):
    n = len(nombres)
    W = 480
    pos = [(24 + (W - 48) * k / max(n - 1, 1)) for k in range(n)]
    ley = "".join(f'<span style="display:flex;align-items:center;gap:4px;background:#eef0f8;border-radius:999px;padding:2px 10px 2px 4px;'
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
<div style="display:grid;grid-template-columns:30px 76px 480px minmax(200px,1fr);gap:8px;padding:0 12px 0;font-size:11px;font-weight:700;color:#6b739a">
<span></span><span>Salida</span><div style="position:relative;height:14px">{cab}</div><span>Qué encontrarás</span></div>
<div style="display:flex;flex-direction:column;gap:0">{filas_html}</div></div>'''


def tarjeta(hora, llegada, n, frio_txt, frio_t, gfs_t, dif, punto):
    badge = {"B": "✓ Sin alertas", "M": "Riesgo medio", "A": "Riesgo alto"}[n]
    dif_txt = (f"lo ve {abs(dif):.1f} °C más {'cálido' if dif > 0 else 'frío'}" if abs(dif) >= 0.3 else "coincide con Unblur")
    return f'''<div style="font-family:Inter,sans-serif;color:#fff;position:relative">
<div style="position:absolute;right:-40px;top:-30px;opacity:.22">{icono("hielo", 130)}</div>
<div style="display:flex;justify-content:space-between;align-items:center;position:relative"><span style="font-size:11px;font-weight:800;letter-spacing:1.4px">SALIDA ELEGIDA</span>
<span style="background:#fff;color:{NAVY};border-radius:999px;padding:3px 10px;font-size:12px;font-weight:700">{badge}</span></div>
<div style="font-family:Poppins,sans-serif;font-weight:700;font-size:48px;line-height:1.05;margin-top:4px">{hora}</div>
<div style="font-size:13px;font-weight:600;margin-bottom:8px">{llegada}</div>
<div style="background:#fff;color:{NAVY};border-radius:14px;padding:8px 12px;display:flex;align-items:center;gap:10px;margin-bottom:8px">
<span style="width:38px;height:38px;border-radius:10px;background:#eef1ff;display:flex;align-items:center;justify-content:center">{icono("termometro", 30)}</span>
<div style="flex:1"><b style="font-size:13.5px">Punto más frío</b><div style="font-size:11.5px;color:#6b739a">{frio_txt}</div></div>
<b style="font-family:Poppins,sans-serif;font-size:21px">{frio_t:.1f} °C</b></div>
<div style="background:#fff;color:{NAVY};border-radius:14px;padding:8px 12px;display:flex;align-items:center;gap:10px">
<span style="width:38px;height:38px;border-radius:10px;background:#eef1ff;display:flex;align-items:center;justify-content:center">{icono("neblina", 30)}</span>
<div style="flex:1"><b style="font-size:13.5px">El GFS 27 km decía</b><div style="font-size:11.5px;color:#6b739a">en {punto}: {dif_txt}</div></div>
<b style="font-family:Poppins,sans-serif;font-size:21px;color:#8a93bd">{gfs_t:.1f} °C</b></div></div>'''
