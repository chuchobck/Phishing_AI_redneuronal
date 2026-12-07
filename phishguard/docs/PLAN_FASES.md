# Plan por fases — Proyecto 3 PhishGuard

Basado en `AUDITORIA_FASE0.md`. Entrega: lunes 2026-12-07.

## Ajustes aprobados (2026-12-06) — prevalecen sobre lo que sigue

- **Fases 1 y 2** se ejecutan juntas. **Fases 4 y 5** se ejecutarán juntas.
- **Regla de oro:** la red se evalúa en el conjunto de prueba **una sola vez**, al final de la Fase 3/4. Sus experimentos se eligen solo con validación. (El control del RF y de la logística del RDA1 sí usa test: son modelos ya fijados.)
- La regresión logística aparece como **referencia solo en el notebook**, no en la app.
- La justificación del RF dice que en CV la logística ganaba en recall y que el RF se eligió por precision.
- Al empezar cada fase se releen este plan y `PROGRESO.md`; al cerrarla se actualiza `PROGRESO.md`.
- **Fase 3 (aprobado 2026-12-07):** experimentos E1 [32] · E2 [64] · E3 [64,32] · E4 ganadora + Dropout 0.3 · E5 vigente + recorte ±5 (`FunctionTransformer(np.clip, kw_args=...)`, solo en el preprocesador de la red). Regla: **F1 de validación** de phishing; empate < 0.01 → menos parámetros; E4/E5 solo si suben ≥ 0.01. N = epoch del mínimo de `val_loss` con 100 epochs de exploración. Reemplaza la regla de `val_loss` y el E5 con `class_weight` de abajo.
- **Fases 4 + 5 (2026-12-07):** la carpeta de archivos exportados es **`modelos/`** (antes `modelo/`), con una sola copia de `modelo_phishguard.pkl`; el RF se exporta como ese `.pkl` (pipeline con su preprocesador) en vez de `modelo_tradicional.joblib`, y las clases como `codificador_clases.joblib`. Las predicciones de test quedan en `modelos/predicciones_test.csv`.
- Retroalimentación del docente: ninguna conocida. Entrega: lunes 07 dic, hora sin confirmar. Demo en este equipo.

## Razonamiento del orden

- La rúbrica de entregables (6.25) depende de una cadena: base → red → comparación → export → app. No se puede reordenar.
- La base del RDA1 no tiene fuga, así que la Fase 1 es corta (no hay que rehacer nada).
- La defensa vale 6.25 y es individual: el grupo debe tener tiempo de estudiar. Por eso **cada fase escribe sus celdas de manual al momento**, y el banco de preguntas sale apenas termine la comparación.

## Decisiones fijadas (cambian solo si respondes distinto)

| Decisión | Elección | Motivo |
|---|---|---|
| Datos | `phishguard_muestra.csv`, split 4 000 / 1 000, `random_state=42`, estratificado | Lo exige el enunciado |
| Variables | Las mismas 13; sin n-gramas | Con 4 000 filas no mejoran (auditoría 5.1) |
| Modelo tradicional | RF del RDA1 **sin cambios** | Es "el elegido"; sus cifras coinciden con el informe entregado |
| Justificación del RF | Se corrige: decir que prioriza precision (pocas falsas alarmas) y que la regresión logística tenía más recall | Honestidad; es una pregunta segura de defensa |
| Preprocesador de la red | `StandardScaler` (12 numéricas) + One-Hot completo del TLD, ajustados solo con train | El enunciado nombra `StandardScaler`; en CV, agrupar TLD empeoró |
| Umbral de la red | 0.5 | Lo fija el enunciado |
| Notebook | Nuevo: `Proyecto3_Redes_Neuronales.ipynb` en la **raíz** de `phishguard/` | Rutas simples; los originales no se tocan |

## Estructura objetivo

```
phishguard/
├── Proyecto3_Redes_Neuronales.ipynb
├── app.py                      (ampliada)
├── features.py                 (sin cambios)
├── data/phishguard_muestra.csv
├── modelo/
│   ├── modelo_red.keras
│   ├── preprocesador_red.joblib
│   ├── modelo_tradicional.joblib   (pipeline: preprocesador + RF)
│   ├── label_encoder.joblib
│   ├── metricas.json
│   └── split_rda1.csv
├── requirements.txt
└── README.md
```

---

## Fase 1 — Base reproducible · 40 min

- **Objetivo:** partir del RDA1 con el mismo split, demostrado.
- **Tareas:**
  1. Copia de respaldo de toda la carpeta (no es un repositorio git).
  2. Crear el notebook nuevo desde el 02: índice, problema, modelo elegido.
  3. Cargar la muestra, hacer el split, guardar `modelo/split_rda1.csv` (host + train/test).
  4. Reentrenar el RF idéntico y comprobar con `assert` que da las cifras del RDA1.
  5. Celdas de manual: leakage (con la tabla de la auditoría 2.3), solo-dominio, split, elección del RF, limitación de hosting compartido.
- **Archivos:** notebook nuevo, `modelo/split_rda1.csv`.
- **Terminado:** el notebook imprime accuracy 0.8390, precision 0.9409, recall 0.6208, F1 0.7480 y el `assert` pasa.
- **Rúbrica:** 2 (1.75), 4 (0.5), defensa.
- **Riesgo:** bajo.

## Fase 2 — Preparación para la red · 20 min

- **Objetivo:** entradas numéricas y escaladas sin fuga.
- **Tareas:** `ColumnTransformer` con `StandardScaler` + `OneHotEncoder(handle_unknown='ignore')`; `fit` solo con `X_train`; `LabelEncoder` con `['Legítima','Phishing']` (0 y 1, coincide con el objetivo).
- **Archivos:** notebook.
- **Terminado:** forma (4000, 192); medias de las numéricas de train ≈ 0; categorías aprendidas = 180.
- **Rúbrica:** 1 (2.0).
- **Riesgo:** `es_ip`/`punycode` quedan en 44.7; se documenta y se prueba en la app.

## Fase 3 — Red Keras · 75 min

- **Objetivo:** red justificada con curvas.
- **Tareas:**
  1. `keras.utils.set_random_seed(42)` antes de **cada** construcción.
  2. `Sequential`: 1–2 capas `Dense` ReLU, salida `sigmoid`, `binary_crossentropy`, Adam, `batch_size=32`, `validation_split=0.2`, 40 epochs para ver las curvas.
  3. Cinco experimentos: E1 [16] · E2 [32,16] · E3 [64,32] · E4 [32,16]+Dropout 0.3 · E5 [32,16]+`class_weight='balanced'`.
  4. **Regla de elección, escrita antes de correr:** menor `val_loss`; si la diferencia es < 0.005, la red más pequeña. E5 se juzga por recall y F1 de validación (su pérdida no es comparable): se adopta solo si sube el F1.
  5. Reentrenar la elegida desde cero con los epochs del mínimo de `val_loss` (en el diagnóstico de E2 fue 13).
  6. Gráficas de loss y accuracy (train y validación) e interpretación del sobreajuste.
- **Archivos:** notebook.
- **Terminado:** tabla de 5 experimentos con métricas de **validación**; dos ejecuciones dan la misma pérdida; ninguna celda anterior a la Fase 4 usa `X_test`.
- **Rúbrica:** 1 (2.0), defensa.
- **Riesgo:** validación de 800 filas es ruidosa; la regla del empate lo cubre. Dicho en el manual: la red ajusta con 3 200 filas y el RF con 4 000.

## Fase 4 — Comparación justa · 45 min

- **Objetivo:** responder "¿la red clasifica mejor y por qué?".
- **Tareas:**
  1. Evaluar la red **una vez** en las 1 000 filas de test.
  2. Accuracy, precision, recall, F1 (clase phishing) y matrices de confusión de ambos, lado a lado.
  3. Prueba de McNemar sobre los casos en que difieren (`scipy.stats.binomtest`).
  4. Errores: falsos negativos vs falsos positivos y su costo; recall con y sin hosting gratuito.
  5. Conclusión escrita **según los números**. Si p > 0.05: "no hay diferencia significativa".
- **Archivos:** notebook.
- **Terminado:** tabla comparativa, 2 matrices, valor p y párrafo de conclusión.
- **Rúbrica:** 2 (1.75), defensa.
- **Riesgo:** la red puede salir igual o peor. Se reporta tal cual; no se reajusta mirando el test.

## Fase 5 — Exportación · 20 min

- **Objetivo:** todo lo que la app necesita, en archivos.
- **Tareas:** guardar los archivos de `modelo/`; `metricas.json` con métricas, matrices, versiones, semilla y arquitectura; recargar y comparar predicciones.
- **Archivos:** notebook, `modelo/*`.
- **Terminado:** los modelos recargados dan predicciones idénticas sobre las 1 000 filas.
- **Rúbrica:** 3 (2.0), 4 (0.5).
- **Riesgo:** bajo (guardar y cargar `.keras` ya se probó).

## Fase 6 — App web · 90 min

- **Objetivo:** cumplir los 5 puntos de "Aplicación web" del enunciado.
- **Tareas:**
  1. Cargar los dos modelos y preprocesadores con rutas desde `Path(__file__).parent`, en caché.
  2. Un formulario, un botón, dos tarjetas lado a lado.
  3. Aviso de "coinciden / no coinciden".
  4. Probabilidad de la red: `p` si predice phishing, `1 − p` si predice legítima.
  5. Tabla de métricas leída de `metricas.json`.
  6. Conservar el diseño actual y el desplegable de las 13 variables.
  7. `requirements.txt` con versiones fijas (tensorflow==2.21.0, keras==3.15.1, scikit-learn==1.9.1, …) y `README.md` (con `py -3.13`).
- **Archivos:** `app.py`, `requirements.txt`, `README.md`.
- **Terminado:** prueba automática sin excepciones con URL de phishing, legítima, IP, punycode, vacía y malformada; la predicción de la app coincide con la del notebook en 20 filas de test; captura revisada en navegador.
- **Rúbrica:** 3 (2.0), 4 (0.5).
- **Riesgo:** TensorFlow tarda ~20 s la primera vez; abrir la app antes de la demo.

> **Punto de control:** al terminar la Fase 6 ya hay un entregable completo.

## Fase 7 — Notebook-manual y reproducibilidad · 60 min

- **Objetivo:** que se entienda solo y corra de principio a fin.
- **Tareas:** completar índice, glosario y "Cómo reproducir"; revisar comentarios; ejecutar desde cero; armar el zip de entrega **sin borrar nada** (se excluyen duplicados de `.pkl`, `__pycache__`, informe y capturas del RDA1).
- **Terminado:** `py -3.13 -m jupyter nbconvert --to notebook --execute` termina sin errores sobre una copia limpia del zip, y la app arranca desde esa copia.
- **Rúbrica:** 4 (0.5), defensa.
- **Riesgo:** probar en un entorno virtual limpio descarga varios cientos de MB; se hace solo si lo autorizas.

## Fase 8 — Defensa · 75 min de preparación + estudio del grupo

- **Objetivo:** que Wismar, James y Carlos respondan cualquier parte.
- **Tareas:**
  1. `docs/DEFENSA.md`: guion por sección y 35–40 preguntas con respuesta corta (arquitectura, activaciones, backpropagation, ReLU/sigmoid, escalar solo con train, sobreajuste, leakage, matriz de confusión, comparación, app).
  2. Preguntas difíciles: ¿por qué no 99 %?, ¿por qué RF si la logística tenía más recall?, ¿por qué el recall es tan bajo?, ¿qué pasa con una IP?
  3. Corregir la respuesta sobre `predict_proba` del RF.
  4. Simulacro: cada integrante responde 10 preguntas de áreas que no hizo.
- **Terminado:** cada integrante contesta el simulacro sin mirar.
- **Rúbrica:** 5 (6.25).
- **Riesgo:** el más alto del proyecto si se deja para el final.

---

## Resumen de tiempos

| Fase | Tiempo | Puntos que protege |
|---|---|---|
| 1 Base | 40 min | 2, 4 |
| 2 Preparación | 20 min | 1 |
| 3 Red | 75 min | 1 |
| 4 Comparación | 45 min | 2 |
| 5 Export | 20 min | 3, 4 |
| 6 App | 90 min | 3, 4 |
| 7 Manual | 60 min | 4, 5 |
| 8 Defensa | 75 min | 5 |
| **Total** | **≈ 7 h 5 min** (+ estudio del grupo) | 12.5 |

Si falta tiempo, recortar en este orden: experimentos E1 y E3 → análisis de errores por subgrupo → pulido visual de la app. No recortar la Fase 8.

## Formato del notebook-manual

Al inicio: índice. Cada decisión importante lleva una celda de texto así:

> **Qué hicimos**
> **Por qué** (razón técnica)
> **Alternativas descartadas** y por qué
> **Evidencia** (métrica, gráfica o número)
> **Qué preguntarían en la defensa**

Secciones finales: glosario (epoch, batch, ReLU, sigmoid, backpropagation, overfitting, StandardScaler, leakage) y "Cómo reproducir este notebook".

## Preguntas abiertas

1. **Tamaño de entrenamiento.** Recomendación: mantener 4 000 / 1 000. Entrenar con más dominios podría subir el F1 de ~0.77 a ~0.82 (auditoría 5.2), pero ya no sería "la misma división del RDA1".
2. **Retroalimentación del RDA1.** Recomendación si no hubo: RF sin cambios.
3. **Hora límite y equipo de la demo.** Supuesto: lunes al mediodía y este equipo.
