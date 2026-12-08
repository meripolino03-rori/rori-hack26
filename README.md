# Unblur Vía

**El GFS ve borroso. Unblur Vía ve el paso.**

Unblur Vía pronostica el riesgo de **hielo, neblina y viento fuerte** en los pasos de altura de las carreteras de Áncash (Conococha, túnel de Kahuish, túnel de Punta Olímpica, Punta Callán) y recomienda **a qué hora salir** para cruzarlos con menor riesgo.

Proyecto para la Hackathon IA PUCP 2026 (DSC PUCP × IA-PUCP).

- **Video pitch:** [pegar link]
- **Equipo:** [Nombre 1], [Nombre 2], [Nombre 3], [Nombre 4]
- **Reporte del producto:** [REPORTE_PRODUCTO.md](REPORTE_PRODUCTO.md)

---

## El problema

Las carreteras que unen Lima con el Callejón de Huaylas y con Conchucos cruzan pasos a más de 4 000 m. Los buses nocturnos los atraviesan de madrugada, cuando la temperatura baja y el aire se satura. El pronóstico global (GFS, celdas de ~27 km) mezcla en una misma celda el paso con los valles vecinos y no distingue las condiciones en la vía.

## Para quién es

**Jefes de operaciones de empresas de transporte interprovincial** (Lima–Huaraz, Huaraz–Chavín, Huaraz–Chacas) que deciden cada día la hora de salida de sus buses y qué indicar a sus conductores. También sirve a viajeros y operadores turísticos.

## Qué hace

1. Descarga el pronóstico **GFS** actual (Open-Meteo, 72 h).
2. Lo pasa por el modelo **Unblur**, entrenado en la competencia de Kaggle, que lo convierte en mapas de **3 km** de humedad, temperatura y viento.
3. En cada punto crítico de la ruta calcula el riesgo de **hielo**, **posible escarcha en calzada**, **neblina** y **viento fuerte** (BAJO / MEDIO / ALTO).
4. **Planificador de salida:** para cada hora de salida estima a qué hora se cruza cada punto y qué riesgo habrá en ese momento.
5. **Plan de viaje sin conexión:** un texto punto por punto, con hora de cruce, riesgo y acción, para guardar en el celular antes de entrar a la zona sin señal.
6. **Comparación con el GFS:** el interruptor "Ver como lo ve el GFS" muestra el mismo análisis sin el modelo, para ver dónde el pronóstico global se equivoca.

## Instalación y ejecución

Requisitos: Python 3.10 o superior.

```bash
# 1. Clonar el repositorio
git clone https://github.com/meripolino03-rori/rori-hack26.git
cd rori-hack26

# 2. Crear el entorno e instalar dependencias
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Copiar static.npz de la competencia en data/
#    (Kaggle → competencia → Data). La data no se redistribuye en este repositorio.

# 4. Ejecutar la aplicación
streamlit run app/app.py
```

La aplicación se abre en el navegador. En la barra lateral se elige la fuente de datos y la ruta.

**Sin internet:** la opción "Ejemplo guardado" usa pronósticos GFS incluidos en `app/ejemplos/`. La opción "Caso de invierno: 19–21 jul 2024" muestra noches frías reales.

Para actualizar los ejemplos con el pronóstico del día:

```bash
cd app && python guardar_ejemplos.py
```

## Estructura

```text
├── README.md
├── REPORTE_PRODUCTO.md
├── requirements.txt
├── data/                      ← static.npz de Kaggle (no se sube a GitHub)
├── train/
│   └── submission_notebook.ipynb   ← entrenamiento y submission de Kaggle
├── models/                    ← pesos del modelo final y estadísticas de normalización
└── app/
    ├── app.py                 ← aplicación (Streamlit)
    ├── modelo.py              ← carga del modelo y predicción a 3 km
    ├── riesgo_ruta.py         ← reglas de riesgo, planificador y plan sin conexión
    ├── rutas.csv              ← puntos críticos de cada ruta
    ├── thresholds.yaml        ← umbrales de riesgo
    ├── gfs_forecast.py        ← descarga del GFS (Open-Meteo)
    ├── guardar_ejemplos.py    ← guarda entradas GFS para el modo sin conexión
    └── ejemplos/              ← entradas GFS guardadas
```

## Modelo

Red convolucional que recibe el GFS (17 × 13 celdas) de varias horas consecutivas y el relieve, y produce los mapas WRF de 3 km (70 × 35) de humedad relativa, temperatura y viento (U, V). El entrenamiento usa **solo la data oficial** de la competencia y se reproduce de principio a fin con `train/submission_notebook.ipynb` (Kaggle, GPU T4).

La aplicación carga **los mismos pesos** que generaron la submission final (`models/`).

## Límites

- El modelo pronostica condiciones del tiempo, no accidentes.
- No incluye lluvia ni nubosidad: el riesgo de hielo y de escarcha en calzada es una aproximación.
- Las coordenadas y los tiempos de viaje de `app/rutas.csv` son aproximados.
- Es una ayuda para decidir, no una garantía.

## Datos y referencias

- Modelo entrenado con la data oficial de la competencia. Cita: Carhuancho, C., Villanueva, E., Yarlequé, C., Principe, R. E., & Castromonte, M. (2025). *Generating high-resolution climate data in the Andes using artificial intelligence: A lightweight alternative to the WRF model.* Artificial Intelligence in Geosciences, 6, 100143. https://doi.org/10.1016/j.aiig.2025.100143
- Pronóstico GFS en el producto: [Open-Meteo](https://open-meteo.com/).

Licencia: MIT.
