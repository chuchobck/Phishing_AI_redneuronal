# Progreso — Proyecto 3 PhishGuard

| Fase | Estado |
|---|---|
| 0 Auditoría y plan | Cerrada (2026-12-06) |
| 1 + 2 Base y preparación | Cerrada (2026-12-06) |
| 3 Red Keras | **Cerrada (2026-12-07)** |
| 4 + 5 Comparación y exportación | Siguiente (espera OK) |
| 6 App | Pendiente |
| 7 Notebook-manual y reproducibilidad | Pendiente |
| 8 Defensa | Pendiente |

---

## Entornos de ejecución (aclaración)

En el cierre de las fases 1–2 la tabla de versiones salió de **tu PC**: el notebook se ejecutó con Python 3.13.5 en Windows, con tensorflow 2.21.0 y keras 3.15.1 (auditoría, sección 1). La Fase 3 corre en **otro equipo**: un contenedor Linux en la nube que empieza vacío en cada sesión. Ahí no había TensorFlow, por eso pedí permiso para instalarlo. No dejé claro antes que eran dos entornos distintos; esa es la contradicción.

| | Fases 0–2 | Fase 3 |
|---|---|---|
| Equipo | tu PC (Windows) | contenedor Linux en la nube |
| Python | 3.13.5 | 3.13.18 |
| tensorflow / keras | 2.21.0 / 3.15.1 | 2.21.0 / 3.15.1 (instalados con pip en esta sesión) |
| scikit-learn / numpy / pandas | 1.9.1 / 2.5.3 / 3.0.5 | 1.9.1 / 2.5.3 / 3.0.5 |
| joblib / matplotlib / nbconvert | 1.6.0 / 3.11.2 / 7.17.1 | 1.6.0 / 3.11.2 / 7.17.1 |

En el contenedor, las secciones 1–5 dan exactamente las mismas cifras que en tu PC (control del RF superado, 36.75 % de phishing en validación). Al reejecutar el notebook, la celda de versiones ahora muestra Python 3.13.18. **Pendiente de tu lado:** reejecutar en tu PC y confirmar que la sección 6 da los mismos números. La semilla fija el resultado en un mismo equipo, pero con otra CPU puede variar en los últimos decimales. Si las versiones de tu PC difieren, `requirements.txt` se fija con las tuyas en la Fase 6.

---

## Fase 3 — Red Keras

### Qué se hizo
- Sección 6 del notebook (20 celdas): regla de elección escrita antes del primer `fit` (6.1), comprobación de `validation_split` (6.2), funciones comunes (6.3), E1–E3 (6.4), E4 y E5 (6.5), tabla y curvas (6.6) y modelo final (6.7). Cada decisión lleva el formato manual con preguntas de defensa (ReLU, sigmoid, Adam, epoch, batch, sobreajuste, binary cross-entropy, Dropout).
- Protocolo de cada experimento: `set_random_seed(42)`, 100 epochs de exploración, N = epoch del mínimo de `val_loss`, reentrenamiento desde cero con N epochs y métricas en validación.
- La elección la hace el código con la regla (`elegir`), no a mano.
- Notebook ejecutado de principio a fin sin errores (≈ 3 min).

### Archivos tocados
| Archivo | Cambio |
|---|---|
| `Proyecto3_Redes_Neuronales.ipynb` | sección 6 nueva; índice; sección 9 (entornos); reejecutado completo |
| `docs/PLAN_FASES.md` | ajuste aprobado de la Fase 3 |
| `docs/PROGRESO.md` | este registro |

Sin commits. No se exportó nada (`modelo/` sin cambios; eso es la Fase 5).

### Validación: qué parte toma `validation_split`
Las **últimas 800 filas** de `X_train_red`: Keras corta antes de barajar. Comprobado: la pérdida evaluada a mano en las filas 3 201–4 000 coincide con `val_loss` (0.341047), y en las primeras 800 es distinta (0.315).

| Parte | Filas | Phishing | Proporción |
|---|---|---|---|
| Ajuste | 3 200 | 1 244 | 0.3888 |
| Validación | 800 | 294 | 0.3675 |

### Experimentos (métricas de **validación**, clase phishing, umbral 0.5)

| Exp. | Red | Parám. | N | accuracy | precision | recall | F1 | val_loss (N) | val_loss (100) | t 100 ep | t N ep |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **E1** | **[32]** | **6 209** | **25** | **0.8688** | **0.9355** | **0.6905** | **0.7945** | 0.3410 | 0.3742 | 22.3 s | 5.7 s |
| E2 | [64] | 12 417 | 18 | 0.8725 | 0.9528 | 0.6871 | 0.7984 | 0.3419 | 0.3883 | 22.6 s | 4.8 s |
| E3 | [64, 32] | 14 465 | 9 | 0.8650 | 0.9306 | 0.6837 | 0.7882 | 0.3406 | 0.4776 | 23.9 s | 2.6 s |
| E4 | [32] + Dropout 0.3 | 6 209 | 37 | 0.8650 | 0.9306 | 0.6837 | 0.7882 | 0.3425 | 0.3614 | 21.2 s | 8.3 s |
| E5 | [32] + recorte ±5 | 6 209 | 25 | 0.8638 | 0.9224 | 0.6871 | 0.7875 | 0.3430 | 0.3736 | 21.2 s | 5.9 s |

Tiempos en la CPU del contenedor.

### Decisiones y por qué
- **E1 gana por la regla de empate:** E2 tiene el F1 más alto (0.7984), pero E1 queda a 0.0039 con la mitad de parámetros.
- **E4 no se adopta** (−0.0063): el Dropout retrasa el sobreajuste (mínimo en el epoch 37, `val_loss` a 100 epochs de 0.361), pero no baja el mínimo.
- **E5 no se adopta** (−0.0070): el recorte toca 320 valores de 10 columnas y no cambia casi nada. El riesgo de `es_ip`/`punycode` = 44.7 sigue: probarlo en la app.
- **Modelo final:** E1 reentrenado con `EPOCHS_FINAL = 25` (constante fija con `assert`), sin `EarlyStopping`; preprocesador de la sección 5 (sin recorte). Variables en memoria: `red_final`, `preprocesador_red_final`, `metricas_val_red`.
- **Reproducibilidad:** en los 5 experimentos y en el modelo final, el reentrenamiento con N epochs da **exactamente** la misma `val_loss` que la exploración en el epoch N (diferencia 0). Es decir, dos ejecuciones dan la misma pérdida en este equipo.
- **El test no se usó:** ninguna celda de la sección 6 menciona `X_test`/`y_test` (comprobado por búsqueda).

### Qué muestran las curvas
- En todos los experimentos la `val_loss` mínima es casi la misma (≈ 0.341): el límite lo ponen las 13 variables, no el tamaño de la red.
- E1: las curvas se separan hacia el epoch 10; la `val_loss` queda plana entre 20 y 30 y sube despacio después (0.374 a 100 epochs), mientras la de train sigue bajando (0.314 → 0.289). La accuracy de validación cae de 0.869 a 0.858.
- E3 sobreajusta mucho antes y más fuerte (mínimo en el epoch 9; 0.478 a 100 epochs).
- En los primeros epochs la pérdida de validación está por debajo de la de train (promedio del epoch frente a pesos del final del epoch). Explicado en el notebook.

### Cosas a recordar
- La validación de la red (F1 0.7945) no es comparable con el F1 del RF en test (0.7480): son conjuntos distintos. La comparación justa se hace en la Fase 4, en test y una sola vez.
- Las celdas de Keras imprimen avisos informativos de TensorFlow (oneDNN, "no CUDA") en stderr. Son inofensivos; en Windows pueden no salir.
- Para la Fase 5: si en el futuro se adoptara el recorte, el `FunctionTransformer(np.clip, kw_args=...)` ya se comprobó con un ciclo de guardar y cargar con joblib.

### Qué sigue
Fases 4 + 5: evaluar `red_final` en test **una vez**, compararla con el RF (McNemar, matrices, errores) y exportar.

---

## Fases 1 + 2 — Base reproducible y preparación para la red

### Qué se hizo
- Respaldo de la carpeta en `../respaldo_RDA1_2026-12-06/` (hecho antes de tocar nada de esta fase; ya incluye `docs/`). No va en la entrega.
- Notebook nuevo `Proyecto3_Redes_Neuronales.ipynb`: índice, glosario, secciones 1–5 con formato manual y sección 9 "Cómo reproducir". Ejecutado de principio a fin, sin errores ni avisos.
- Split del RDA1 reproducido y guardado.
- Control del Random Forest y la logística.
- Preprocesador de la red y codificador de clases (en memoria; se exportan en la Fase 4+5).
- Arreglado `notebooks/01_EDA_PhishGuard.ipynb` y la explicación de la probabilidad del RF en `DEMO.md`.

### Archivos tocados
| Archivo | Cambio |
|---|---|
| `Proyecto3_Redes_Neuronales.ipynb` | nuevo |
| `modelo/split_rda1.csv` | nuevo (indice, host, phishing, conjunto; conserva el orden) |
| `notebooks/01_EDA_PhishGuard.ipynb` | 2 celdas: se sitúa en la raíz antes de `import features`; texto de requisitos. Salidas conservadas |
| `DEMO.md` | respuesta 5 corregida |
| `docs/PLAN_FASES.md`, `docs/PROGRESO.md` | ajustes aprobados y este registro |

No se instaló nada ni se hicieron commits. `app.py`, `features.py`, el notebook 02 y los `.pkl` no cambiaron.

### Métricas obtenidas

Control en test (idéntico al RDA1; además las 1 000 predicciones y probabilidades coinciden con `modelo/modelo_phishguard.pkl`):

| Modelo | accuracy | precision | recall | F1 | AUC | falsas alarmas | phishing no detectado |
|---|---|---|---|---|---|---|---|
| Random Forest | 0.8390 | 0.9409 | 0.6208 | 0.7480 | 0.8576 | 15 | 146 |
| Reg. logística (ref.) | 0.8430 | 0.8851 | 0.6805 | 0.7695 | 0.8743 | 34 | 123 |

Validación cruzada de 5 partes en train (promedio por partes):

| Modelo | accuracy | precision | recall | F1 | AUC |
|---|---|---|---|---|---|
| Random Forest | 0.8422 | 0.9169 | 0.6495 | 0.7599 | 0.8666 |
| Reg. logística | 0.8430 | 0.8766 | 0.6898 | 0.7716 | 0.8733 |

La auditoría (5.1) muestra valores que difieren en la 3.ª–4.ª cifra porque allí se juntaron las predicciones de las 5 partes antes de medir.

Preparación: `X_train_red` (4000, 192) · `X_test_red` (1000, 192) = 12 numéricas + 180 TLD.

### Decisiones y por qué
- **La justificación del RF se apoya en la validación cruzada:** su ventaja de precision (0.917 vs 0.877) también aparece en train, así que se puede defender sin recurrir al test.
- **`StandardScaler` + one-hot completo, ajustados con las 4 000 filas de train:** lo pide el enunciado; agrupar TLD empeoró en CV.
- **El escalador incluye las 800 filas que luego serán validación:** se sigue el procedimiento del enunciado y queda explicado en el notebook. El test no interviene.
- **El rendimiento por subgrupo de hosting compartido se movió a la Fase 4** (el plan lo ponía en la 1): usa predicciones sobre test y pertenece al análisis de errores. En la sección 3 solo queda el conteo (167 filas).

### Cosas a recordar
- `es_ip=1` y `punycode=1` valen 44.7 tras escalar (2 casos de cada uno en train). Probar en la app.
- `validation_split=0.2` toma las últimas 800 filas: 36.8 % de phishing frente a 38.9 % en las 3 200 de ajuste.
- El notebook 01 sigue necesitando `data/PhiUSIIL_Phishing_URL_Dataset.csv` (no incluido). Al reejecutarlo reescribe la muestra con el mismo contenido y otros fines de línea.
- En la Fase 3: cerrar la elección de la red **antes** de escribir la celda que evalúa en test.

### Qué sigue
Fase 3: 5 experimentos con validación, regla de elección escrita antes de correr, curvas e interpretación. Sin tocar `X_test_red`.
