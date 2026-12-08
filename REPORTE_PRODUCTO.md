# Reporte del producto · Los Outliers

**Integrantes:** Merari Polino
**Producto:** Unblur Vía. Se ejecuta en local: `streamlit run app/app.py` (ver README).
**Video pitch:** [link]

> *El GFS ve borroso. Unblur Vía ve el paso.*

---

## 1. ¿Qué modelo o arquitectura usaron?

Usamos una CNN residual de downscaling que pasa del GFS (0.25°, unos 27 km) a la malla WRF de 3 km. Entradas:
- Varias horas del GFS: t−2 a t+1 en el modelo anclado a la climatología y t−3 a t+2 en el anclado al GFS. Esas horas futuras ya existen en el pronóstico emitido.
- La hora del día, como seno y coseno.

El encoder procesa el GFS en su malla de 27 km. Luego se interpola a 3 km con `grid_sample`, usando las coordenadas reales de las dos mallas. A 3 km se le suman:
- el relieve (DEM),
- rasgos del terreno calculados del DEM (pendiente, orientación, relieve relativo a 9 km y a 3 km, latitud y longitud),
- un mapa estático aprendido,
- el GFS interpolado de la hora t.

Después vienen bloques residuales con convoluciones dilatadas (1, 2, 4 y 8), para ver valles y laderas a varias escalas. La red predice la **corrección** sobre una base, normalizada por variable. La base puede ser la climatología horaria o el GFS interpolado, que sigue mejor el cambio de estación. La versión final promedia ambos modelos con un peso por variable elegido en validación (parte GFS: RH 0.7, T 0.5, U 0.7, V 0.6). El modelo anclado al GFS ve 6 horas (t−3 a t+2). La validación subió de 0.3435 a 0.3812 y el leaderboard público de 0.47404 a 0.49768.

La pérdida es el MSE sobre la corrección normalizada, lo que equivale a pesar cada variable por su error climatológico, como la métrica. Validamos con un corte temporal: entrenamos hasta el 15 de junio de 2024 y validamos desde el 16 de junio, solo en las horas que evalúa Kaggle (00, 03, …, 21 UTC). El modelo final se reentrena con todo el train y promedia varias semillas fijas.

| | |
|---|---|
| Arquitectura | CNN residual con convoluciones dilatadas. Final: mezcla por variable de un modelo anclado al GFS (6 horas de entrada) y uno anclado a la climatología, cada uno con 3 semillas |
| Parámetros / tamaño de los pesos | ≈ 317 mil parámetros por modelo · 6 modelos (2 × 3 semillas) · ≈ 7.7 MB en total |
| Score en el leaderboard público | **0.49768** (v7) · antes 0.49455 (v5), 0.47404 (v3) y 0.46262 (v2) |
| Score en tu validación local | 0.3812 (mezcla por variable) · 0.3670 (anclado al GFS, 6 horas) · 0.3435 (anclado a la climatología). Validación desde el 16/06/2024, solo horas evaluadas |
| Tiempo de inferencia (24 horas de pronóstico) y hardware | ≈ 0.3 s por modelo en CPU (Intel Xeon de 2 núcleos); los 6 modelos en unos 2 s. Entrenamiento completo: 20 min en GPU T4 de Kaggle |

## 2. ¿Para quién es y qué problema le resuelve?

**Usuario principal:** el jefe de operaciones de una empresa de buses interprovinciales que cruza los pasos altos de Áncash: Conococha (4050 m) en Lima–Huaraz, Kahuish hacia Chavín, Punta Olímpica hacia Chacas y Punta Callán en la vía a Casma.

**Usuario secundario:** el conductor que hace el viaje de noche.

**Hoy** la hora de salida se decide por costumbre, por el horario comercial o por el clima que se ve en Lima o en Huaraz. Pero el riesgo está en el paso, de madrugada. En nuestros datos, las horas con condición de hielo en Conococha se concentran entre las 3 y las 6 a. m. El 15 de octubre de 2026, cerca de las 5:30 a. m., hubo un choque frontal en el km 153 de Conococha–Cátac con al menos 2 fallecidos. No sabemos si hubo hielo, pero ocurrió justo en la franja horaria y el tramo donde nuestro modelo marca más riesgo.

**Con Unblur Vía**, el jefe de operaciones ve, para cada hora de salida, a qué hora el bus pasará por cada punto de la ruta y qué riesgo habrá en ese momento: hielo, escarcha en calzada, neblina o viento. Puede revisar salidas de noche, de madrugada o de día. Recibe una ventana segura recomendada y le envía al conductor un plan que se abre sin señal.

## 3. ¿Cuál es la propuesta de valor del producto?

Elegir la hora de salida que evita cruzar el paso en las horas de hielo, con una sola mirada y antes de salir.

Mover una salida 1 o 2 horas no cuesta nada. Cruzar Conococha con la pista helada puede costar vidas, el bus y la reputación de la empresa. El producto convierte un pronóstico de 27 km, que no sirve en un paso de montaña, en una decisión concreta: "Sal entre las 19:00 y las 21:00".

## 4. ¿Por qué tu producto es diferente a algo usual?

- **Pronostica el paso, no la ciudad.** Una app de clima da el pronóstico de Huaraz o de Lima. Unblur Vía lo da en el punto de la carretera y a la hora en que el bus lo cruza. Además elige, entre las celdas de 3 km cercanas, la que tiene una altitud parecida a la de la vía.
- **Corrige al GFS donde más se equivoca.** Comparado con la verdad WRF de entrenamiento, el GFS falla en los dos sentidos:
  - da falsas alarmas en los valles: en Chacas marcó 785 horas de riesgo que no hubo;
  - no ve el riesgo en los pasos altos: en Punta Callán detectó 0 de 126 horas reales.

  La app lo muestra con un interruptor **Vista Unblur / Vista GFS** sobre el mapa del viaje.
- **Responde una decisión, no muestra un mapa.** El resultado es una hora de salida y un plan paso a paso, no un mapa de colores que el usuario tenga que interpretar.
- **Funciona sin señal.** El plan del conductor se descarga como una página que se abre offline, y también sale como mensaje listo para WhatsApp.
- **No conocemos un servicio peruano** que dé el clima de la vía paso por paso en estas rutas.

## 5. ¿Cómo usa el producto la salida de tu modelo?

1. **GFS en vivo.** `app/gfs_forecast.py` descarga de Open-Meteo el pronóstico GFS de las próximas 72 horas, en el mismo formato que el input de la competencia, y lo guarda en caché por 3 horas. Si no hay internet, usa un pronóstico guardado y lo avisa.
2. **Modelo.** `app/modelo.py` carga **los mismos pesos** de `models/` que genera el notebook y produce mapas horarios de 3 km de humedad, temperatura y viento U/V. Verificamos que la app reproduce los mismos valores que el `submission.csv`.
3. **Riesgo.** `app/riesgo_ruta.py` toma, en cada punto de `app/rutas.csv`, la temperatura, la humedad, el punto de rocío (fórmula de Magnus) y la velocidad del viento. Con los umbrales de `app/thresholds.yaml` calcula 4 niveles (bajo, medio o alto): hielo, posible escarcha en calzada, neblina y viento. En los pueblos no se alerta por viento.
4. **Planificador.** Para cada hora de salida suma los tiempos de viaje hasta cada punto, toma el riesgo de esa hora y obtiene el peor riesgo del viaje. Con eso elige la ventana segura y redacta el aviso.
5. **Pantallas.** Son tres:
   - **Inicio:** ventana segura, caritas por hora de salida, horario con la hora de paso por cada punto y detalle de la salida elegida.
   - **Mapa del viaje:** mapa ilustrado con un guía que explica el riesgo, más el interruptor Unblur/GFS. La vista GFS usa el mismo GFS interpolado, sin corrección.
   - **Plan del conductor:** página descargable que se abre sin conexión, más el mensaje para WhatsApp.

No usamos LLM: todos los textos se arman con las cifras del modelo, para que la app no invente nada.

## 6. Limitaciones y próximos pasos

**Limitaciones del modelo**
- **Cambio de estación.** El train cubre de febrero a junio, meses húmedos; el test, julio y agosto, más secos y fríos. La humedad del WRF cae de alrededor del 81 % (marzo–abril) al 61 % (junio). Lo mitigamos anclando un modelo al GFS, que sí sigue la estación: el error de humedad en validación bajó de 9.99 a 9.37 puntos de HR. Aun así, la humedad sigue siendo la variable menos confiable.
- **Sin nubosidad ni radiación.** Por eso la escarcha en calzada es una aproximación: el asfalto puede estar bajo 0 °C aunque el aire no lo esté.
- **Lo que no vemos.** Solo hay 4 variables a 2 y 10 m. No hay lluvia ni nieve, y la resolución de 3 km aún suaviza las quebradas más angostas.

**Limitaciones del producto**
- Los umbrales de riesgo, las coordenadas y los tiempos de viaje son provisionales. Falta validarlos con transportistas, Provías y la Policía de Carreteras.
- El tiempo de viaje es fijo: no considera tráfico, obras ni el tipo de bus.
- La ruta Huaraz–Casma se analiza solo hasta Punta Callán: Casma queda fuera de la malla de 3 km del modelo.

**Próximos pasos**
- Validar los umbrales con incidentes reales y con empresas de transporte.
- Agregar más rutas de la sierra (Ticlio, Abra Málaga, Patahuasi).
- Enviar alertas automáticas por WhatsApp y SMS a la base cuando cambie el pronóstico.
- Hacer una vista 360° o 3D del tramo.
- Incorporar datos de estaciones en tierra (SENAMHI) para corregir en tiempo real.
- Entrenar con un año completo de WRF para cubrir todas las estaciones.

> Es un pronóstico, no una garantía. Unblur Vía ayuda a decidir; la decisión final es de la empresa y del conductor.
