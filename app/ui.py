"""
Unblur Vía · Piezas visuales de la app (HTML y SVG).
"""
import base64
import random
import re


def imgs(html):
    """Convierte cada <svg> de primer nivel en <img> con data URI (Streamlit filtra el SVG en línea)."""
    out, i = [], 0
    while True:
        a = html.find("<svg", i)
        if a < 0:
            out.append(html[i:]); break
        out.append(html[i:a])
        j, depth = a, 0
        while True:
            m = re.compile(r"<svg\b|</svg>").search(html, j)
            if m.group(0) == "</svg>":
                depth -= 1
            else:
                depth += 1
            j = m.end()
            if depth == 0:
                break
        svg = html[a:j]
        tag = re.match(r"<svg([^>]*)>", svg).group(1)
        w = re.search(r'\swidth="([^"]+)"', tag); h = re.search(r'\sheight="([^"]+)"', tag)
        st_ = re.search(r'\sstyle="([^"]*)"', tag)
        if "xmlns=" not in tag:
            svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
        estilo = (st_.group(1) + ";") if st_ else ""
        if w: estilo += f"width:{w.group(1) if w.group(1).endswith('%') else w.group(1) + 'px'};"
        if h and not h.group(1).endswith("%"): estilo += f"height:{h.group(1)}px;"
        if w and w.group(1).endswith("%") and not h: estilo += "height:auto;"
        b64 = base64.b64encode(svg.encode("utf-8")).decode()
        out.append(f'<img alt="" src="data:image/svg+xml;base64,{b64}" style="{estilo}">')
        i = j
    return "".join(out)

AZUL, TINTA, GRIS = "#2f62c9", "#1f3a68", "#6b80a8"
COL = {"B": ("#2f8a5b", "#e3f5ea"), "M": ("#b9790a", "#fff2d6"), "A": ("#d0335c", "#ffe3ea")}
TXT = {"B": "bajo", "M": "medio", "A": "alto"}
LETRA = {"BAJO": "B", "MEDIO": "M", "ALTO": "A"}

COPO = ('<path d="M12 2v20M2 12h20M5 5l14 14M19 5L5 19M9.5 3.5L12 6l2.5-2.5M9.5 20.5L12 18l2.5 2.5'
        'M3.5 9.5L6 12l-2.5 2.5M20.5 9.5L18 12l2.5 2.5"/>')
NIEB = '<path d="M3 8h18M5 12h14M3 16h18M7 20h10"/>'
VIEN = '<path d="M3 8h11a3 3 0 1 0-3-3M3 12h16a3 3 0 1 1-3 3M3 16h8"/>'
CAL = '<path d="M5 21L9 4M19 21L15 4"/><path d="M10.5 12.5h3M12 11v3"/>'
ICONOS = {"hielo": COPO, "calzada": CAL, "neblina": NIEB, "viento": VIEN}
NOMBRE_RIESGO = {"hielo": "hielo", "calzada": "escarcha en calzada", "neblina": "neblina", "viento": "viento fuerte"}

GLASS = ("background:rgba(255,255,255,0.62);border:2px solid rgba(255,255,255,0.95);"
         "box-shadow:0 12px 28px rgba(47,98,201,0.14);border-radius:22px")
TOLDO = ('<div style="height:30px;background:repeating-linear-gradient(90deg,#2f62c9 0 44px,#fdfbf4 44px 88px);'
         'border-radius:20px 20px 0 0;position:relative"><div style="position:absolute;left:0;right:0;bottom:-12px;'
         'height:12px;background:radial-gradient(circle at 22px 0,#2f62c9 21px,transparent 22px) 0 0/88px 12px repeat-x">'
         '</div></div>')


def ico(p, c, s=14):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2.3" '
            f'stroke-linecap="round" stroke-linejoin="round" style="flex:none">{p}</svg>')


_CARA = {"B": ("#d9f7c9", "#7fd16a", "#2f8a3b"), "M": ("#fff3b8", "#f5c542", "#a8740a"), "A": ("#ffd6de", "#f2738f", "#a81f45")}


def cara(n, s=32):
    c1, c2, ln = _CARA[n]
    gid = f"g{n}"
    if n == "B":
        ojos = f'<path d="M7.6 10.6q1.4-1.6 2.8 0M13.6 10.6q1.4-1.6 2.8 0" fill="none" stroke="{ln}" stroke-width="1.5" stroke-linecap="round"/>'
        boca = (f'<path d="M8.2 14.2q3.8 4 7.6 0z" fill="{ln}"/>'
                '<path d="M10 16.2q2 1 4 0" fill="none" stroke="#ff8fa3" stroke-width="1.2" stroke-linecap="round"/>')
    elif n == "M":
        ojos = f'<circle cx="9" cy="10.4" r="1.3" fill="{ln}"/><circle cx="15" cy="10.4" r="1.3" fill="{ln}"/>'
        boca = f'<path d="M9 15.6q3-1 6 0" fill="none" stroke="{ln}" stroke-width="1.6" stroke-linecap="round"/>'
    else:
        ojos = (f'<path d="M7.4 9.6l2.6-1.3M16.6 9.6l-2.6-1.3" stroke="{ln}" stroke-width="1.4" stroke-linecap="round"/>'
                f'<circle cx="9.2" cy="11.4" r="1.2" fill="{ln}"/><circle cx="14.8" cy="11.4" r="1.2" fill="{ln}"/>')
        boca = (f'<ellipse cx="12" cy="16" rx="2" ry="1.6" fill="{ln}"/>'
                '<path d="M5.6 15.5l1.4-1M18.4 15.5l-1.4-1" stroke="#7cc4f2" stroke-width="1" stroke-linecap="round"/>')
    mej = "" if n == "A" else ('<circle cx="6.6" cy="13.4" r="1.5" fill="#ff9fb2" opacity=".55"/>'
                               '<circle cx="17.4" cy="13.4" r="1.5" fill="#ff9fb2" opacity=".55"/>')
    copo = ('<g transform="translate(17.5 3.2) scale(.32)"><circle cx="12" cy="12" r="11" fill="#fff" stroke="#7cc4f2" stroke-width="2"/>'
            '<path d="M12 4v16M5 8l14 8M19 8L5 16" stroke="#2f7fc1" stroke-width="2.4" stroke-linecap="round"/></g>') if n == "A" else ""
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" style="overflow:visible;flex:none">'
            f'<defs><radialGradient id="{gid}" cx="38%" cy="30%" r="75%"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset=".25" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
            '<ellipse cx="12" cy="22.6" rx="7" ry="1.3" fill="#1f3a68" opacity=".12"/>'
            f'<circle cx="12" cy="12" r="10" fill="url(#{gid})" stroke="{ln}" stroke-width=".9"/>'
            '<ellipse cx="8.6" cy="6.4" rx="3" ry="1.6" fill="#fff" opacity=".75" transform="rotate(-25 8.6 6.4)"/>'
            f'{mej}{ojos}{boca}{copo}</svg>')


def chips_riesgo(niveles, s=22):
    """niveles: dict hielo/calzada/neblina/viento -> B/M/A"""
    return "".join(
        f'<span title="{NOMBRE_RIESGO[k]}" style="display:flex;align-items:center;justify-content:center;width:{s}px;height:{s-2}px;'
        f'border-radius:6px;background:{COL[niveles[k]][1]};border:1.3px solid {COL[niveles[k]][0]}">{ico(ICONOS[k], COL[niveles[k]][0], s-10)}</span>'
        for k in ICONOS)


def leyenda(c="#3d5a8a", s=13):
    return "".join(f'<span style="display:flex;align-items:center;gap:4px">{ico(ICONOS[k], c, s)}{NOMBRE_RIESGO[k].capitalize()}</span>'
                   for k in ICONOS)


def marca(ruta_txt, fecha_txt, actualizado):
    return f'''<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
<div style="display:flex;align-items:center;gap:10px;padding:9px 36px 9px 16px;background:linear-gradient(90deg,#2f62c9,#5b8fe6);color:#fff;
font-family:Poppins,sans-serif;font-size:24px;font-weight:600;white-space:nowrap;clip-path:polygon(0 0,100% 0,92% 50%,100% 100%,0 100%)">
<svg width="34" height="26" viewBox="0 0 34 26"><rect x="1" y="3" width="28" height="16" rx="5" fill="#fff"/><rect x="4" y="6" width="7" height="6" rx="1.5" fill="#5b8fe6"/>
<rect x="13" y="6" width="7" height="6" rx="1.5" fill="#5b8fe6"/><rect x="22" y="6" width="5" height="6" rx="1.5" fill="#5b8fe6"/>
<circle cx="8" cy="21" r="3.4" fill="#1f3a68"/><circle cx="23" cy="21" r="3.4" fill="#1f3a68"/></svg>Unblur Vía</div>
<span style="font-size:14px;color:#3d5a8a;font-style:italic">El GFS ve borroso. Unblur Vía ve el paso.</span>
<div style="margin-left:auto;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
<span style="background:#1f3a68;color:#fff;border-radius:999px;padding:5px 12px;font-size:12.5px;font-weight:700">{fecha_txt}</span>
<span style="background:#fff;border:2px solid #bcd4f2;border-radius:999px;padding:4px 12px;font-size:12px;font-weight:600;color:{TINTA}">{actualizado} · Detalle 3 km</span></div></div>'''


def ilustracion(paso, alt):
    return f'''<svg width="100%" viewBox="0 0 420 260" preserveAspectRatio="xMidYMid slice" style="display:block;height:100%;min-height:240px">
<rect width="420" height="260" fill="#cfe1fb"/><circle cx="340" cy="56" r="26" fill="#fff6d6"/><circle cx="352" cy="48" r="24" fill="#cfe1fb"/>
<g fill="#fff"><circle cx="80" cy="40" r="2"/><circle cx="150" cy="70" r="1.6"/><circle cx="260" cy="30" r="2"/><circle cx="300" cy="90" r="1.5"/></g>
<path d="M0,190 L90,92 L150,150 L230,60 L320,160 L420,110 L420,260 L0,260 Z" fill="#8fb1e6"/>
<path d="M230,60 L205,88 L218,84 L230,96 L244,82 L256,88 Z" fill="#fff"/><path d="M90,92 L74,110 L86,106 L96,114 L106,104 Z" fill="#fff"/>
<path d="M0,215 C90,190 160,205 230,196 C300,188 360,200 420,190 L420,260 L0,260 Z" fill="#a7d3a6"/>
<path d="M0,240 C120,226 220,232 420,214" fill="none" stroke="#f3e3c0" stroke-width="14" stroke-linecap="round"/>
<path d="M0,240 C120,226 220,232 420,214" fill="none" stroke="#d9bd85" stroke-width="2" stroke-dasharray="10 10"/>
<g transform="translate(120 196)"><rect x="0" y="6" width="74" height="30" rx="8" fill="#2f62c9"/><rect x="6" y="11" width="14" height="10" rx="2" fill="#e8f2ff"/>
<rect x="24" y="11" width="14" height="10" rx="2" fill="#e8f2ff"/><rect x="42" y="11" width="14" height="10" rx="2" fill="#e8f2ff"/>
<rect x="60" y="11" width="10" height="14" rx="2" fill="#fff6d6"/><circle cx="18" cy="37" r="6" fill="#1f3a68"/><circle cx="56" cy="37" r="6" fill="#1f3a68"/>
<path d="M74,22 L110,14 L110,30 Z" fill="#fff6d6" opacity="0.7"/></g>
<g transform="translate(300 118)"><rect x="0" y="0" width="104" height="36" rx="6" fill="#fdfbf4" stroke="#d9bd85" stroke-width="2"/>
<text x="52" y="15" font-size="10.5" font-weight="700" text-anchor="middle" fill="#8a6420" font-family="Inter,sans-serif">{paso}</text>
<text x="52" y="29" font-size="11.5" font-weight="800" text-anchor="middle" fill="#8a6420" font-family="Inter,sans-serif">{alt} m</text>
<rect x="50" y="36" width="4" height="22" fill="#b98f4c"/></g></svg>'''


def hero(ruta_txt, titulo, aviso, aviso_nivel, caras, ilus):
    c = COL[aviso_nivel][0] if aviso_nivel != "B" else "#1f6b45"
    icono = ico(COPO if aviso_nivel != "B" else '<path d="M5 12l5 5L20 7"/>', c, 16)
    tl = ""
    for k, (hh, n, ven) in enumerate(caras):
        lab = hh[:2] if k % 3 == 0 else ""
        tl += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:3px;flex:1;padding:4px 0;'
               f'{"background:#dbe8fd;" if ven else ""}">{cara(n, 26)}'
               f'<span style="font-size:11px;font-weight:700;color:{GRIS};height:13px">{lab}</span></div>')
    return f'''<div style="{GLASS};display:flex;overflow:hidden;font-family:Inter,sans-serif;color:{TINTA}">
<div style="flex:1;padding:22px 26px 14px;display:flex;flex-direction:column;gap:9px;min-width:0">
<span style="align-self:flex-start;background:#f6e7c6;color:#7a5717;border:2px solid #d9bd85;border-radius:10px;padding:2px 12px;font-size:13.5px;font-weight:700">Ventana segura · {ruta_txt}</span>
<div style="font-family:Poppins,sans-serif;font-size:36px;font-weight:600;line-height:1.1">{titulo}</div>
<div style="display:flex;align-items:center;gap:9px;font-size:15.5px;font-weight:600;color:{c}">
<span style="width:28px;height:28px;flex:none;border-radius:8px;background:linear-gradient(135deg,#fff,#d6ecfd);border:1.6px solid #9fd2f5;display:flex;align-items:center;justify-content:center">{icono}</span>{aviso}</div>
<div style="margin-top:4px;font-size:12px;font-weight:700;color:#3d5a8a;letter-spacing:.3px">HORA DE SALIDA</div>
<div style="display:flex">{tl}</div>
<div style="display:flex;align-items:center;gap:16px;font-size:12px;color:{GRIS};font-weight:600;flex-wrap:wrap">
<span><span style="color:#9dbcf0">■</span> Ventana recomendada</span>
<span style="display:flex;align-items:center;gap:4px">{cara("B", 16)} bajo</span><span style="display:flex;align-items:center;gap:4px">{cara("M", 16)} medio</span>
<span style="display:flex;align-items:center;gap:4px">{cara("A", 16)} alto</span></div></div>
<div style="width:36%;flex:none">{ilus}</div></div>'''


def tabla_salidas(puntos, filas, sel):
    """filas: lista de (hora, dia_txt, celdas[(hhmm, nivel, riesgo_principal)])"""
    n = len(puntos)
    cols = f"grid-template-columns:92px repeat({n},minmax(0,1fr))"
    cab = "".join(f"<span>{p}</span>" for p in puntos)
    cuerpo = ""
    for hora, dia, celdas in filas:
        es = hora == sel
        cs = ""
        for hhmm, nv, rp in celdas:
            c, f = COL[nv]
            bg = "linear-gradient(135deg,#ffffff,#d6ecfd)" if rp in ("hielo", "calzada") and nv == "A" else f
            icon = ico(ICONOS[rp], c, 13) if rp else ""
            cs += (f'<span style="display:flex;align-items:center;justify-content:center;gap:4px;border-radius:10px;padding:6px 0;'
                   f'font-size:13.5px;font-weight:700;background:{bg};color:{c};border:1.6px solid {c}">{icon}{hhmm}</span>')
        tag = (f'<span style="font-size:10.5px;font-weight:700;color:#8a6420;background:#f3e3c0;border-radius:6px;padding:1px 5px;margin-left:5px">{dia}</span>'
               if dia else "")
        cuerpo += (f'<div style="display:grid;{cols};gap:7px;align-items:center;padding:5px 8px;border-radius:14px;'
                   f'border:2px solid {AZUL if es else "transparent"};background:{"#e6f0fd" if es else "transparent"}">'
                   f'<span style="font-family:Poppins,sans-serif;font-size:18px;font-weight:600;color:{TINTA};display:flex;align-items:center">{hora}{tag}</span>{cs}</div>')
    return f'''<div style="{GLASS};font-family:Inter,sans-serif;color:{TINTA}">{TOLDO}<div style="padding:22px 18px 12px">
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;flex-wrap:wrap;gap:8px">
<span style="font-family:Poppins,sans-serif;background:{AZUL};color:#fff;border-radius:10px;padding:2px 14px;font-size:17px;font-weight:600">Horario de salidas</span>
<div style="display:flex;gap:12px;font-size:12px;font-weight:600;color:#3d5a8a;flex-wrap:wrap">{leyenda()}</div></div>
<div style="display:grid;{cols};gap:7px;font-size:11.5px;font-weight:700;color:{GRIS};text-align:center;padding:0 10px 4px">
<span style="text-align:left">Salida</span>{cab}</div>
<div style="display:flex;flex-direction:column;gap:3px">{cuerpo}</div>
<div style="font-size:12px;color:{GRIS};margin-top:8px">Cada celda es la hora en que el bus pasa por ese punto. Elige una salida debajo para ver el detalle.</div>
</div></div>'''


def panel_salida(hora, llegada, nivel, veredicto, pasos):
    """pasos: lista de (nombre, hhmm, temp, estado, nivel)"""
    c = COL[nivel][0]
    lst = ""
    for nom, hh, t, est, nv in pasos:
        cc, ff = COL[nv]
        mark = "✓" if nv == "B" else "!"
        lst += (f'<div style="display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px dashed #cfdcf0;font-size:14px">'
                f'<span style="width:22px;height:22px;flex:none;border-radius:50%;background:{ff};border:1.6px solid {cc};color:{cc};display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800">{mark}</span>'
                f'<b style="flex:1;color:{TINTA}">{nom}</b><span style="color:{GRIS};width:46px">{hh}</span>'
                f'<span style="color:{TINTA};font-weight:700;width:62px">{t:.1f} °C</span><span style="color:{cc};font-weight:600;width:120px">{est}</span></div>')
    return f'''<div style="{GLASS};font-family:Inter,sans-serif;color:{TINTA}">{TOLDO}<div style="padding:22px 20px 14px;display:flex;flex-direction:column;gap:8px">
<div style="display:flex;justify-content:space-between;align-items:center">
<span style="background:#f6e7c6;color:#7a5717;border:2px solid #d9bd85;border-radius:10px;padding:2px 12px;font-size:13.5px;font-weight:700">Salida elegida</span>
<span style="background:{c};color:#fff;border-radius:999px;padding:4px 12px;font-size:12.5px;font-weight:700">Riesgo {TXT[nivel]}</span></div>
<div style="display:flex;align-items:baseline;gap:12px;flex-wrap:wrap"><span style="font-family:Poppins,sans-serif;font-size:44px;font-weight:600;line-height:1">{hora}</span>
<span style="font-size:14px;color:#3d5a8a;font-weight:600">llega {llegada}</span></div>
<div style="color:{c};font-weight:700;font-size:15px">{veredicto}</div>
<div style="font-size:12px;font-weight:700;color:#3d5a8a;letter-spacing:.3px;margin-top:4px">PASO A PASO</div><div>{lst}</div></div></div>'''


# ---------------------------------------------------------------- mapa ilustrado
def _arbol(x, y, s, c):
    return (f'<g transform="translate({x} {y}) scale({s:.2f})"><rect x="-1.5" y="0" width="3" height="8" fill="#8a6a44"/>'
            f'<circle cy="-4" r="7" fill="{c}"/><circle cx="-3" cy="-6" r="2.5" fill="#fff" opacity=".18"/></g>')


def _nevado(x, y, w, h, c):
    return (f'<path d="M{x-w},{y} L{x},{y-h} L{x+w},{y} Z" fill="{c}"/><path d="M{x},{y-h} L{x+w},{y} L{x},{y} Z" fill="#000" opacity=".07"/>'
            f'<path d="M{x-w*.38},{y-h*.62} L{x},{y-h} L{x+w*.38},{y-h*.62} L{x+w*.16},{y-h*.55} L{x},{y-h*.68} L{x-w*.18},{y-h*.55} Z" fill="#fff"/>')


def _cerro(x, y, w, h, c):
    return (f'<path d="M{x-w},{y} Q{x-w*.3},{y-h*1.1} {x},{y-h} Q{x+w*.4},{y-h*.9} {x+w},{y} Z" fill="{c}"/>'
            f'<path d="M{x},{y-h} Q{x+w*.4},{y-h*.9} {x+w},{y} L{x},{y} Z" fill="#000" opacity=".06"/>')


def _casas(x, y, n=3):
    o = ""
    for i in range(n):
        xx = x + i * 11 - n * 5; yy = y + (i % 2) * 5
        o += (f'<g transform="translate({xx} {yy})"><rect x="-5" y="-6" width="10" height="8" fill="#fdf6e6" stroke="#b98f4c" stroke-width=".8"/>'
              '<path d="M-6.5,-6 L0,-11.5 L6.5,-6 Z" fill="#d9583b"/></g>')
    return o


def _alpaca(x, y, s=1):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="#f3e7d3" stroke="#8a6a44" stroke-width=".7"><ellipse cx="0" cy="0" rx="8" ry="5"/>'
            '<rect x="5" y="-12" width="3.5" height="10" rx="1.5"/><ellipse cx="7.5" cy="-13" rx="3.2" ry="2.4"/><path d="M-5 4v5M-1 4v5M3 4v5M6 4v5" fill="none"/></g>')


def _puya(x, y):
    return (f'<g transform="translate({x} {y})"><path d="M-9,0 Q0,-8 9,0 Z" fill="#6f9a5a"/><rect x="-3" y="-34" width="6" height="30" rx="3" fill="#a3b56b"/>'
            '<path d="M-3,-30h6M-3,-24h6M-3,-18h6M-3,-12h6" stroke="#7d8f48" stroke-width="1"/></g>')


def _bus(x, y):
    return (f'<g transform="translate({x} {y})"><ellipse cx="0" cy="13" rx="22" ry="3" fill="#000" opacity=".15"/><rect x="-22" y="-10" width="44" height="20" rx="6" fill="#2f62c9"/>'
            '<rect x="-18" y="-6" width="9" height="7" rx="1.5" fill="#e8f2ff"/><rect x="-6" y="-6" width="9" height="7" rx="1.5" fill="#e8f2ff"/>'
            '<rect x="6" y="-6" width="9" height="7" rx="1.5" fill="#e8f2ff"/><circle cx="-12" cy="11" r="4" fill="#1f3a68"/><circle cx="12" cy="11" r="4" fill="#1f3a68"/></g>')


def _cinta(x, y, t, c):
    w = len(t) * 8.2 + 22
    return (f'<g transform="translate({x - w / 2:.0f} {y})"><path d="M-8,2 L0,2 L0,20 L-8,20 L-3,11 Z" fill="{c}" opacity=".75"/>'
            f'<path d="M{w+8},2 L{w},2 L{w},20 L{w+8},20 L{w+3},11 Z" fill="{c}" opacity=".75"/>'
            f'<rect x="0" y="0" width="{w}" height="22" rx="4" fill="{c}"/><text x="{w/2}" y="15.5" text-anchor="middle" '
            f'font-family="Poppins,sans-serif" font-size="13" font-weight="600" fill="#fff">{t}</text></g>')


def _guia(x, y):
    return f'''<g transform="translate({x} {y})"><ellipse cx="0" cy="118" rx="34" ry="6" fill="#000" opacity=".12"/>
<path d="M-12,70 L-16,114 L-6,114 L-2,78 Z" fill="#2f4a7a"/><path d="M12,70 L16,114 L6,114 L2,78 Z" fill="#26406c"/>
<path d="M-18,116 h14 v-4 h-14z M4,116 h14 v-4 h-14z" fill="#5a3d24"/>
<path d="M-20,30 Q0,20 20,30 L24,76 Q0,84 -24,76 Z" fill="#e07b39"/><path d="M-20,30 L-6,30 L-10,76 L-24,76 Z" fill="#c9622a"/>
<path d="M-16,44 h32 M-18,56 h36" stroke="#f6d36b" stroke-width="3"/>
<path d="M-18,36 Q-46,30 -66,14" stroke="#e07b39" stroke-width="10" stroke-linecap="round" fill="none"/>
<circle cx="-68" cy="12" r="5.5" fill="#c98a5e"/><path d="M-72,9 L-82,4" stroke="#c98a5e" stroke-width="4" stroke-linecap="round"/>
<path d="M18,36 Q30,56 22,70" stroke="#c9622a" stroke-width="9" stroke-linecap="round" fill="none"/>
<rect x="-6" y="14" width="12" height="10" fill="#c98a5e"/><circle cx="0" cy="2" r="16" fill="#d79b6c"/>
<circle cx="-5" cy="2" r="1.8" fill="#3a2a1e"/><circle cx="6" cy="2" r="1.8" fill="#3a2a1e"/>
<path d="M-4,9 Q1,13 6,9" stroke="#3a2a1e" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<circle cx="-9" cy="7" r="2.6" fill="#e77b7b" opacity=".5"/><circle cx="10" cy="7" r="2.6" fill="#e77b7b" opacity=".5"/>
<path d="M-17,-2 Q-16,-22 0,-23 Q16,-22 17,-2 Z" fill="#d0335c"/><path d="M-17,-4 h34 v5 h-34z" fill="#2f62c9"/>
<path d="M-12,-12 h24" stroke="#f6d36b" stroke-width="2.4" stroke-dasharray="3 3"/><circle cx="0" cy="-25" r="4.5" fill="#f6d36b"/>
<path d="M-17,0 L-19,16 L-14,16 Z M17,0 L19,16 L14,16 Z" fill="#d0335c"/></g>'''


POS_LIMA_HUARAZ = [(300, 520), (318, 432), (372, 352), (410, 272), (446, 196), (512, 96)]


def _posiciones(n, lima_huaraz):
    if lima_huaraz and n == len(POS_LIMA_HUARAZ):
        return POS_LIMA_HUARAZ
    out = []
    for k in range(n):
        f = k / max(n - 1, 1)
        out.append((int(300 + 160 * f + (35 if k % 2 else -35) * (0 < k < n - 1)), int(540 - 440 * f)))
    return out


def mapa(puntos, vista, guia_txt, origen, lima_huaraz):
    """puntos: lista de (nombre, hhmm, altitud, nivel). vista: 'unblur' o 'gfs'."""
    rnd = random.Random(3)
    pos = _posiciones(len(puntos), lima_huaraz)
    s = ('<svg width="100%" viewBox="0 0 860 640" style="display:block"><defs><filter id="bl"><feGaussianBlur stdDeviation="7"/></filter>'
         '<pattern id="pt" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#fff" opacity=".25"/>'
         '<circle cx="10" cy="9" r=".8" fill="#4d7a3b" opacity=".18"/></pattern></defs><rect width="860" height="640" fill="#e9f3fd"/>')
    tierra = ("M30,620 C40,520 20,430 70,360 C110,300 90,220 150,160 C210,100 260,60 360,40 C470,20 560,30 650,50 "
              "C760,75 830,140 840,240 C850,360 820,470 770,560 C740,610 700,630 640,632 L60,632 Z")
    b = f'<path d="{tierra}" fill="#b7d79c"/><path d="{tierra}" fill="url(#pt)"/>'
    b += '<path d="M60,632 C120,560 180,520 260,500 C330,480 420,500 470,540 C520,580 560,610 600,632 Z" fill="#d6c58d" opacity=".55"/>'
    for x, y, w, h in [(110, 330, 60, 70), (170, 250, 55, 80), (90, 450, 55, 60), (220, 170, 50, 70), (180, 380, 45, 55), (250, 110, 45, 55)]:
        b += _cerro(x, y, w, h, rnd.choice(["#b9a77a", "#a8956a", "#c4b285"]))
    for x, y, w, h in [(640, 140, 70, 120), (720, 210, 65, 105), (600, 250, 55, 90), (700, 320, 60, 95), (640, 400, 55, 85),
                       (760, 400, 50, 80), (590, 70, 50, 70), (690, 480, 50, 70)]:
        b += _nevado(x, y, w, h, rnd.choice(["#9db7e3", "#8fabdc", "#a9c1ea"]))
    b += ('<text x="205" y="468" text-anchor="middle" font-family="Poppins,sans-serif" font-size="14" font-weight="600" fill="#7a5717" opacity=".8">Cordillera Negra</text>'
          '<text x="590" y="618" text-anchor="middle" font-family="Poppins,sans-serif" font-size="14" font-weight="600" fill="#2f4a7a" opacity=".8">Cordillera Blanca</text>')
    if lima_huaraz:
        b += ('<text x="700" y="30" text-anchor="middle" font-family="Poppins,sans-serif" font-size="13" font-weight="600" fill="#2f4a7a">Huascarán 6768 m</text>'
              '<path d="M700,36 L655,70" stroke="#2f4a7a" stroke-width="1" stroke-dasharray="3 3"/>'
              '<ellipse cx="392" cy="560" rx="70" ry="28" fill="#7ec3ea"/><ellipse cx="380" cy="554" rx="40" ry="10" fill="#fff" opacity=".35"/>'
              '<text x="392" y="603" text-anchor="middle" font-family="Inter,sans-serif" font-size="11.5" font-weight="700" fill="#2f6f9a">Laguna Conococha</text>'
              '<path d="M392,535 C360,480 352,440 345,420 C360,380 395,345 425,300 C440,260 470,220 478,190 C495,150 530,120 548,80" '
              'fill="none" stroke="#7ec3ea" stroke-width="7" stroke-linecap="round"/>'
              '<text x="470" y="330" font-family="Inter,sans-serif" font-size="11" font-style="italic" font-weight="600" fill="#2f6f9a" '
              'transform="rotate(-55 470 330)">río Santa</text>')
        b += _puya(410, 372) + _puya(428, 380) + _alpaca(250, 560) + _alpaca(272, 572, .85) + _alpaca(470, 515, .9)
    else:
        b += _alpaca(200, 560) + _alpaca(222, 572, .85)
    for _ in range(46):
        x, y = rnd.randint(160, 600), rnd.randint(90, 600)
        if abs(x - 380) < 90 and 120 < y < 560:
            x += 140 if x > 380 else -120
        b += _arbol(x, y, rnd.uniform(.7, 1.1), rnd.choice(["#5fa35a", "#73b462", "#e29a4a", "#4f9150"]))
    for i, (x, y) in enumerate(pos):
        if i:
            b += _casas(x + (-36 if i % 2 else 36), y + 10, 4 if i == len(pos) - 1 else 3)
    if vista == "gfs":
        s += f'<g filter="url(#bl)">{b}</g>'
        for gx in range(0, 860, 215):
            for gy in range(0, 640, 215):
                op = 0.10 + 0.12 * ((gx // 215 + gy // 215) % 2)
                s += f'<rect x="{gx}" y="{gy}" width="215" height="215" fill="#fff" opacity="{op:.2f}" stroke="#fff" stroke-width="2" stroke-dasharray="6 6"/>'
        s += '<text x="18" y="30" font-family="Poppins,sans-serif" font-size="13" font-weight="600" fill="#7a5717">Cada cuadro = 1 celda GFS de 27 km</text>'
    else:
        s += b
    if lima_huaraz:
        road = ("M40,610 C120,590 220,560 300,520 C330,500 312,460 318,432 C326,400 360,380 372,352 C384,322 402,300 410,272 "
                "C420,240 440,220 446,196 C456,160 492,130 512,96 C522,78 530,60 540,40")
    else:
        road = "M" + " L".join(f"{x},{y}" for x, y in pos)
    s += (f'<path d="{road}" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<path d="{road}" fill="none" stroke="#f0d79a" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<path d="{road}" fill="none" stroke="#c99a4a" stroke-width="1.6" stroke-dasharray="8 7"/>')
    if lima_huaraz:
        s += f'<text x="60" y="598" font-family="Inter,sans-serif" font-size="12" font-weight="700" fill="#7a5717">← desde {origen}</text>'
    for i, ((nom, hh, alt, n), (x, y)) in enumerate(zip(puntos, pos)):
        c = COL[n][0]
        lado = -1 if i % 2 == 0 else 1
        tx = x + lado * 92
        s += f'<line x1="{x}" y1="{y}" x2="{tx - lado * 38}" y2="{y - 6}" stroke="{c}" stroke-width="1.6" stroke-dasharray="3 3"/>'
        s += f'<circle cx="{x}" cy="{y}" r="9" fill="{c}" stroke="#fff" stroke-width="3"/>'
        s += f'<g transform="translate({x - 18} {y - 50})">{cara(n, 36)}</g>'
        s += _cinta(tx, y - 24, nom, {"B": "#e07b39", "M": "#c98a12", "A": "#d0335c"}[n])
        s += (f'<text x="{tx}" y="{y + 12}" text-anchor="middle" font-family="Inter,sans-serif" font-size="12" font-weight="700" '
              f'fill="{TINTA}">{hh} · {alt} m</text>')
    if vista == "unblur":
        x0, y0 = pos[0]
        s += _bus(x0 - 50, y0 + 28)
    s += ('<g transform="translate(800 590)"><circle r="26" fill="#fff" opacity=".85" stroke="#4f7a3b" stroke-width="2"/>'
          '<path d="M0,-22 L6,0 L0,22 L-6,0 Z" fill="#4f7a3b"/><path d="M0,-22 L6,0 L-6,0 Z" fill="#d0335c"/>'
          '<text y="-30" text-anchor="middle" font-family="Poppins,sans-serif" font-size="12" font-weight="700" fill="#4f7a3b">N</text></g>')
    bc, lineas = guia_txt
    alto = 30 + 20 * len(lineas)
    s += (f'<g transform="translate(548 {404 - alto})"><rect x="0" y="0" width="252" height="{alto}" rx="16" fill="#fff" stroke="{bc}" stroke-width="2.4"/>'
          f'<path d="M202,{alto - 2} L216,{alto + 22} L226,{alto - 2}" fill="#fff" stroke="{bc}" stroke-width="2.4"/>'
          f'<path d="M203,{alto - 4} L225,{alto - 4}" stroke="#fff" stroke-width="4"/>')
    s += "".join(f'<text x="16" y="{26 + k * 20}" font-family="Inter,sans-serif" font-size="13.5" font-weight="{800 if k == 0 else 600}" '
                 f'fill="{bc if k == 0 else TINTA}">{t}</text>' for k, t in enumerate(lineas))
    s += "</g>" + _guia(772, 440) + "</svg>"
    return f'<div style="{GLASS};padding:12px"><div style="border-radius:16px;overflow:hidden;border:2px solid #fff">{s}</div></div>'


def lista_puntos(filas):
    """filas: (nombre, hhmm, temp, hr, nivel, niveles_dict)"""
    out = ""
    for nom, hh, t, hr, n, nv in filas:
        c = COL[n][0]
        out += f'''<div style="display:flex;align-items:center;gap:8px;padding:7px 0;border-bottom:1px dashed #cfdcf0">{cara(n, 24)}
<div style="flex:1"><div style="display:flex;justify-content:space-between"><b style="font-family:Poppins,sans-serif;font-weight:600;font-size:14px;color:{TINTA}">{nom}</b>
<span style="font-size:12.5px;font-weight:700;color:{AZUL}">{hh}</span></div>
<div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:12px;font-weight:600;color:{c}">{t:+.1f} °C · {hr:.0f} %</span>
<span style="display:flex;gap:3px">{chips_riesgo(nv)}</span></div></div></div>'''
    return (f'<div style="font-family:Inter,sans-serif">{out}<div style="display:flex;gap:10px;font-size:11px;color:#3d5a8a;font-weight:600;'
            f'flex-wrap:wrap;margin-top:8px">{leyenda(s=12)}</div></div>')


def telefono(ruta_txt, fecha_txt, salida, resumen, resumen_nivel, pasos, alerta):
    """pasos: (nombre, hhmm, nivel, estado, nota). Página independiente que funciona sin conexión."""
    lst = ""
    for i, (n, h, r, est, nota) in enumerate(pasos):
        c = COL[r][0]
        ultimo = i == len(pasos) - 1
        linea = "" if ultimo else '<div style="flex:1;width:3px;background:#cfdcf0;margin:2px 0;min-height:16px"></div>'
        lst += (f'<div style="display:flex;gap:10px"><div style="display:flex;flex-direction:column;align-items:center;width:30px">{cara(r, 26)}{linea}</div>'
                f'<div style="flex:1;padding-bottom:9px"><div style="display:flex;justify-content:space-between"><b style="font-family:Poppins,sans-serif;font-weight:600;font-size:15px">{n}</b>'
                f'<b style="font-family:Poppins,sans-serif;font-size:15px;color:{AZUL}">{h}</b></div>'
                f'<div style="font-size:12.5px;font-weight:600;color:{c}">{est}</div>'
                + (f'<div style="font-size:12px;color:{GRIS}">{nota}</div>' if nota else "") + "</div></div>")
    rc, rf = COL[resumen_nivel]
    alerta_html = (f'<div style="background:#ffe3ea;border:1.6px solid #d0335c;border-radius:12px;padding:8px 10px;font-size:12.5px;'
                   f'font-weight:600;color:#a32748">{alerta}</div>') if alerta else ""
    return f'''<div style="width:370px;max-width:100%;margin:0 auto;box-sizing:border-box;border-radius:44px;background:#1f3a68;padding:11px;box-shadow:0 24px 50px rgba(20,40,80,.3);font-family:Inter,sans-serif;color:{TINTA}">
<div style="border-radius:34px;overflow:hidden;background:linear-gradient(180deg,#cfe5fb 0%,#eef5ff 40%,#f7faff 100%);display:flex;flex-direction:column">
<div style="height:20px;margin-top:14px;background:repeating-linear-gradient(90deg,#2f62c9 0 26px,#fdfbf4 26px 52px)"></div>
<div style="padding:14px 18px 8px;display:flex;flex-direction:column;gap:10px">
<div style="display:flex;justify-content:space-between;align-items:center"><span style="font-family:Poppins,sans-serif;font-weight:600;font-size:15px;color:{AZUL}">Plan de viaje · Unblur Vía</span>
<span style="font-size:11px;font-weight:800;background:#e3f5ea;color:#2f8a5b;border:1.4px solid #2f8a5b;border-radius:999px;padding:2px 9px">✓ sin señal</span></div>
<div style="font-family:Poppins,sans-serif;font-weight:600;font-size:13.5px;color:#3d5a8a">{ruta_txt} · {fecha_txt}</div>
<div style="font-family:Poppins,sans-serif;font-weight:600;font-size:42px;line-height:1">Sal {salida}</div>
<div style="background:{rf};border:1.6px solid {rc};border-radius:12px;padding:8px 10px;font-size:13px;font-weight:600;color:{rc}">{resumen}</div>
<div style="background:rgba(255,255,255,.85);border:1.5px solid #fff;border-radius:16px;padding:12px 12px 2px">{lst}</div>
{alerta_html}
<div style="font-size:11px;color:{GRIS};text-align:center;padding-bottom:8px">Pronóstico a 3 km con IA sobre GFS. Es una ayuda para decidir, no una garantía.</div>
</div></div></div>'''


def pagina_offline(cuerpo, titulo):
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{titulo}</title></head><body style="margin:0;padding:16px;background:#e4f0fd">{cuerpo}</body></html>')
