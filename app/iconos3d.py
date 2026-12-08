"""Íconos de clima en estilo 3D (degradados, brillos y sombras), colores del sistema."""
DEFS = '''<defs>
<radialGradient id="i_sol" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#ffe9a3"/><stop offset=".45" stop-color="#f8c22a"/><stop offset="1" stop-color="#e59a00"/></radialGradient>
<linearGradient id="i_rayo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd85a"/><stop offset="1" stop-color="#e9a400"/></linearGradient>
<radialGradient id="i_nube" cx="40%" cy="25%" r="85%"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#f3f6ff"/><stop offset="1" stop-color="#c9d3f2"/></radialGradient>
<radialGradient id="i_gota" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#bfe6ff"/><stop offset=".5" stop-color="#4fa8f5"/><stop offset="1" stop-color="#2b6fd6"/></radialGradient>
<linearGradient id="i_hielo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e8f4ff"/><stop offset=".5" stop-color="#8ec8ff"/><stop offset="1" stop-color="#3d5af1"/></linearGradient>
<linearGradient id="i_bruma" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#dfe7ff"/><stop offset="1" stop-color="#a9b9f0"/></linearGradient>
<radialGradient id="i_rojo" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#ffb3c1"/><stop offset=".5" stop-color="#ff5d7d"/><stop offset="1" stop-color="#d12f54"/></radialGradient>
<linearGradient id="i_azul" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7aa0ff"/><stop offset="1" stop-color="#3d5af1"/></linearGradient>
<filter id="i_sombra" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="2.2" stdDeviation="1.8" flood-color="#141c48" flood-opacity=".28"/></filter>
</defs>'''

def _nube(dx=0, dy=0, s=1):
    return (f'<g transform="translate({dx} {dy}) scale({s})" filter="url(#i_sombra)">'
            '<path d="M14 40 a10 10 0 0 1 2-19.8 a14 14 0 0 1 26.5-4.2 a11 11 0 0 1 13.5 10.8 a7 7 0 0 1 -1 13.2 z" fill="url(#i_nube)"/>'
            '<path d="M20 22 a10 10 0 0 1 12-6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity=".9"/></g>')

def _copo(cx, cy, r, w=3.2):
    import math
    brazos = ''.join(f'<line x1="{cx}" y1="{cy}" x2="{cx + r * math.cos(a):.1f}" y2="{cy + r * math.sin(a):.1f}"/>'
                     for a in [k * math.pi / 3 + math.pi / 6 for k in range(6)])
    ramas = ''.join(f'<path d="M{cx + .55*r*math.cos(a) - .28*r*math.cos(a+1.1):.1f} {cy + .55*r*math.sin(a) - .28*r*math.sin(a+1.1):.1f} L{cx + .55*r*math.cos(a):.1f} {cy + .55*r*math.sin(a):.1f} L{cx + .55*r*math.cos(a) - .28*r*math.cos(a-1.1):.1f} {cy + .55*r*math.sin(a) - .28*r*math.sin(a-1.1):.1f}"/>'
                    for a in [k * math.pi / 3 + math.pi / 6 for k in range(6)])
    return (f'<g filter="url(#i_sombra)" stroke-linecap="round" stroke-linejoin="round" fill="none">'
            f'<g stroke="url(#i_hielo)" stroke-width="{w}">{brazos}{ramas}</g>'
            f'<g stroke="#ffffff" stroke-width="{w*.35}" opacity=".85">{brazos}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{w*.9}" fill="#ffffff" stroke="none"/></g>')

def sol():
    import math
    rayos = ''.join(f'<rect x="-2.6" y="-29" width="5.2" height="9" rx="2.6" fill="url(#i_rayo)" transform="translate(32 32) rotate({k*45})"/>' for k in range(8))
    return (f'<g filter="url(#i_sombra)">{rayos}<circle cx="32" cy="32" r="15" fill="url(#i_sol)"/>'
            '<ellipse cx="26.5" cy="25.5" rx="5" ry="3" fill="#fff" opacity=".55" transform="rotate(-30 26.5 25.5)"/></g>')

def frio():          # riesgo medio: nube con copos
    return _nube(2, -4, 1) + _copo(20, 48, 9.5, 3.4) + _copo(42, 50, 8, 3)

def hielo():         # riesgo alto: cristal de hielo grande
    return (_copo(32, 32, 24, 5.2) +
            '<circle cx="32" cy="32" r="7.5" fill="url(#i_gota)" filter="url(#i_sombra)"/>'
            '<ellipse cx="29.5" cy="29.5" rx="2.6" ry="1.6" fill="#fff" opacity=".8"/>')

def neblina():
    barras = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="6" rx="3" fill="url(#i_bruma)" filter="url(#i_sombra)"/>'
                     for x, y, w in [(8, 42, 40), (16, 51, 38)])
    return _nube(2, -2, .95) + barras

def viento():
    return ('<g filter="url(#i_sombra)" fill="none" stroke-linecap="round">'
            '<path d="M8 26 H38 a7 7 0 1 0 -7 -7" stroke="url(#i_hielo)" stroke-width="5.5"/>'
            '<path d="M8 38 H46 a7 7 0 1 1 -7 7" stroke="url(#i_hielo)" stroke-width="5.5"/>'
            '<path d="M10 26 H30" stroke="#fff" stroke-width="1.6" opacity=".8"/></g>')

def luna():
    return ('<g filter="url(#i_sombra)"><path d="M40 10 a22 22 0 1 0 14 34 a17 17 0 1 1 -14 -34z" fill="url(#i_sol)"/>'
            '<ellipse cx="24" cy="22" rx="4" ry="2.4" fill="#fff" opacity=".5" transform="rotate(-40 24 22)"/></g>')

def termometro():
    return ('<g filter="url(#i_sombra)"><rect x="25" y="6" width="14" height="38" rx="7" fill="url(#i_nube)" stroke="#c9d3f2" stroke-width="1.5"/>'
            '<circle cx="32" cy="48" r="11" fill="url(#i_rojo)"/><rect x="29" y="18" width="6" height="28" rx="3" fill="url(#i_rojo)"/>'
            '<ellipse cx="28.5" cy="45" rx="2.6" ry="1.8" fill="#fff" opacity=".7"/>'
            '<path d="M41 14h5M41 21h4M41 28h5" stroke="#9aa6d6" stroke-width="2" stroke-linecap="round"/></g>')

def bus():
    return ('<g filter="url(#i_sombra)"><rect x="6" y="16" width="52" height="30" rx="9" fill="url(#i_azul)"/>'
            '<rect x="11" y="21" width="11" height="10" rx="2.5" fill="#e8f2ff"/><rect x="25" y="21" width="11" height="10" rx="2.5" fill="#e8f2ff"/>'
            '<rect x="39" y="21" width="13" height="10" rx="2.5" fill="#e8f2ff"/><rect x="8" y="17" width="48" height="4" rx="2" fill="#fff" opacity=".35"/>'
            '<circle cx="18" cy="47" r="6" fill="#141c48"/><circle cx="46" cy="47" r="6" fill="#141c48"/><circle cx="18" cy="47" r="2.4" fill="#c9d3f2"/><circle cx="46" cy="47" r="2.4" fill="#c9d3f2"/></g>')

ICONOS3D = {'termometro': termometro, 'bus': bus, 'sol': sol, 'frio': frio, 'hielo': hielo, 'neblina': neblina, 'viento': viento, 'luna': luna}

def icono(nombre, s=40):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 64 64" style="flex:none;overflow:visible">{DEFS}{ICONOS3D[nombre]()}</svg>'

FONDOS = {'B': ('#6cc2ff', '#2f7bea'), 'M': ('#ffe08a', '#f2a900'), 'A': ('#ff9ab0', '#e8456a'), 'N': ('#c3cdf5', '#8e9fe0')}

def baldosa(nombre, s=44, fondo=('#5fb8ff', '#2f7bea')):
    fondo = FONDOS.get(fondo, fondo) if isinstance(fondo, str) else fondo
    """Ícono sobre una baldosa redondeada con relieve, como un ícono de app."""
    return (f'<div style="width:{s}px;height:{s}px;flex:none;border-radius:{s*.28:.0f}px;background:linear-gradient(160deg,{fondo[0]},{fondo[1]});'
            f'box-shadow:inset 0 2px 0 rgba(255,255,255,.45),inset 0 -3px 0 rgba(0,0,0,.12),0 4px 10px rgba(20,28,72,.25);display:flex;align-items:center;justify-content:center">'
            f'{icono(nombre, int(s*.78))}</div>')
