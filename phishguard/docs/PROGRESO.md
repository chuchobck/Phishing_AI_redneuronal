# Progreso — Proyecto 3 PhishGuard

| Fase | Estado |
|---|---|
| 0 Auditoría y plan | Cerrada (2026-12-06) |
| 1 + 2 Base y preparación | **Cerrada (2026-12-06)** |
| 3 Red Keras | Siguiente (espera OK) |
| 4 + 5 Comparación y exportación | Pendiente |
| 6 App | Pendiente |
| 7 Notebook-manual y reproducibilidad | Pendiente |
| 8 Defensa | Pendiente |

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
