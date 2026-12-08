# Unblur Vía

> **El GFS ve borroso. Unblur Vía ve el paso.**

Unblur Vía le dice a una empresa de buses **a qué hora salir** para no cruzar los pasos altos de Áncash con hielo, escarcha en la calzada, neblina o viento fuerte. Los pasos que cubre son Conococha, Kahuish, Punta Olímpica y Punta Callán.

Toma el pronóstico GFS en vivo (unos 27 km), lo baja a **3 km** con el modelo que entrenamos en la Hackathon IA PUCP 2026 y calcula, para cada hora de salida, a qué hora pasa el bus por cada punto de la ruta y qué riesgo habrá en ese momento.

**Equipo Los Outliers:** Merari Polino
**Video pitch:** [link]
**Reporte del producto:** [REPORTE_PRODUCTO.md](REPORTE_PRODUCTO.md)
**Leaderboard público (Kaggle):** 0.49768

---

## Para quién es

- **Jefe de operaciones** de una empresa de buses interprovinciales: elige la hora de salida con la ventana segura recomendada.
- **Conductor:** recibe un plan de viaje que se abre **sin señal** en la puna.

## Qué muestra la app

| Pantalla | Qué hace |
|---|---|
| **Inicio** | Ventana segura ("Sal entre las X y las Y"), riesgo por hora de salida y horario con la hora de paso por cada punto (noche, madrugada o día) |
| **Mapa del viaje** | Mapa ilustrado de la ruta con un guía que explica el riesgo, más el interruptor **Unblur · 3 km / GFS · 27 km** para ver dónde se equivoca el GFS |
| **Plan del conductor** | Plan descargable que se abre sin conexión y mensaje listo para WhatsApp |

## Cómo ejecutarla

Necesitas Python 3.10 o más reciente.

```bash
git clone https://github.com/meripolino03-rori/rori-hack26.git
cd rori-hack26
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

La app necesita `data/static.npz` (relieve y coordenadas) de la competencia, que no se sube a GitHub. Descárgalo de Kaggle (*Hackathon IA PUCP 2026 → Data*) y ponlo en `data/`.

```bash
streamlit run app/app.py
```

Se abre en `http://localhost:8501`.

- Si hay internet, descarga el GFS de hoy desde Open-Meteo (gratis, sin clave de API).
- Si no hay internet, usa un pronóstico guardado.
- En **Fuente de datos** puedes elegir **"Noches frías · jul 2024"** para ver un caso con más riesgo de hielo.

## Cómo reproducir el modelo

1. Abre `train/submission_notebook.ipynb` en Kaggle, con la data de la competencia como *Input* y el acelerador **GPU T4**.
2. Ejecuta todo (**Run All**). Tarda unos 20 minutos.
3. El notebook:
   - compara las variantes con un corte temporal (validación desde el 16/06/2024);
   - elige la mezcla;
   - entrena el modelo final con semillas fijas;
   - genera `submission.csv` y guarda los pesos en `models/`.

Solo usa la data oficial de la competencia.

## Estructura

```text
├── README.md
├── REPORTE_PRODUCTO.md
├── requirements.txt
├── train/
│   └── submission_notebook.ipynb   ← entrenamiento y submission (0.49768)
├── models/                         ← pesos finales (los mismos que usa la app)
│   ├── mezcla.json                 ← peso por variable gfs/clim
│   ├── gfs/                        ← modelo anclado al GFS (3 semillas)
│   └── clim/                       ← modelo anclado a la climatología (3 semillas)
└── app/
    ├── app.py                      ← aplicación Streamlit
    ├── ui.py                       ← pantallas (HTML y SVG)
    ├── modelo.py                   ← carga los pesos y baja el GFS a 3 km
    ├── gfs_forecast.py             ← GFS en vivo desde Open-Meteo
    ├── riesgo_ruta.py              ← hielo, escarcha, neblina y viento por punto; planificador
    ├── rutas.csv                   ← puntos, altitudes y tiempos de viaje
    ├── thresholds.yaml             ← umbrales de riesgo
    └── ejemplos/                   ← pronósticos guardados para usar sin internet
```

## Modelo, en breve

- **Arquitectura:** CNN residual con convoluciones dilatadas.
- **Entradas:** varias horas del GFS (hasta t−3 a t+2), la hora del día, el relieve y rasgos del terreno.
- **Qué predice:** la corrección sobre una base.
- **Modelo final:** mezcla de dos modelos, uno anclado al GFS (sigue el cambio de estación) y otro anclado a la climatología horaria, cada uno con 3 semillas, mezclados con un peso por variable.

Más detalle y limitaciones en el [reporte del producto](REPORTE_PRODUCTO.md).

---

Es un pronóstico, no una garantía. Unblur Vía ayuda a decidir; la decisión final es de la empresa y del conductor.

Data: Carhuancho, C., Villanueva, E., Yarlequé, C., Principe, R. E., & Castromonte, M. (2025). *Generating high-resolution climate data in the Andes using artificial intelligence: A lightweight alternative to the WRF model.* Artificial Intelligence in Geosciences, 6, 100143.
