# Auditoría Fase 0 — PhishGuard (Proyecto 3)

Fecha: 2026-12-06 · Entrega: lunes 2026-12-07 · Defensa: desde 2026-12-08

## 0. Cómo se hizo

- Fuente de verdad: `Proyecto 3 - Redes Neuronales vs Modelo Tradicional  App Web.docx` (está en `Downloads/`, **no** dentro de la carpeta del proyecto). Se leyó también el enunciado del Proyecto 1.
- Los scripts de diagnóstico corrieron en una carpeta temporal, sobre una **copia** del proyecto. Los 28 archivos originales conservan el mismo MD5 antes y después. Lo único añadido es `docs/`.
- El CSV original de PhiUSIIL no está en el proyecto. Se descargó a la carpeta temporal desde UCI (ID 967; 56 854 345 bytes). Con él, `phishguard_muestra.csv` se regenera **idéntico** (mismo contenido, solo cambian los fines de línea).
- No se instaló ni actualizó nada.
- **Ninguna red neuronal se evaluó contra las 1 000 filas de prueba.** Los experimentos de margen usan solo train o dominios ajenos al split.

---

## 1. Inventario

### 1.1 Árbol

```
phishguard (1)/phishguard/
├── app.py                        app Streamlit (RDA1, Fase 3)
├── features.py                   URL → 13 variables (compartido notebook/app)
├── requirements.txt              existe; SIN tensorflow ni jupyter
├── COMO_EJECUTAR.md              instrucciones con ruta absoluta de otro equipo
├── DEMO.md                       guion de demo RDA1 + 5 preguntas
├── Informe_PhishGuard.docx/.pdf  informe RDA1 (+ un _backup.docx)
├── .streamlit/config.toml        tema visual
├── static/fonts/                 fuentes Barlow + licencia
├── capturas/                     3 PNG
├── data/phishguard_muestra.csv   5 000 filas, 16 columnas
├── modelo/modelo_phishguard.pkl  ← el que carga la app
├── modelo_phishguard.pkl         duplicado
├── notebooks/
│   ├── 01_EDA_PhishGuard.ipynb        EDA (RDA1)
│   ├── 02_Modelado_PhishGuard.ipynb   modelado (RDA1) ← punto de partida del Proyecto 3
│   ├── modelo_phishguard.pkl          duplicado
│   └── modelo/modelo_phishguard.pkl   duplicado
└── __pycache__/
```

- Exportados existentes: solo 4 `.pkl` (el mismo Random Forest). **No hay** `.keras`, `.joblib`, `metricas.json`, preprocesador suelto ni `README`.
- Los 2 `.pkl` de `notebooks/` difieren en bytes de los otros 2: se serializaron con scikit-learn 1.9.0 (avisan `InconsistentVersionWarning` en 1.9.1). Sus métricas y probabilidades de ejemplo son idénticas, así que no cambia ningún resultado.
- Fuera del proyecto, en `Downloads/`, hay otra copia de `01_EDA_PhishGuard.ipynb` con MD5 distinto. No se usó.

### 1.2 Versiones en este equipo

| Intérprete | Estado |
|---|---|
| Python 3.13.5 (`py -3.13`, predeterminado de `py`) | tensorflow 2.21.0, keras 3.15.1, scikit-learn 1.9.1, numpy 2.5.3, pandas 3.0.5, joblib 1.6.0, streamlit 1.67.0, matplotlib 3.11.2, seaborn 0.13.2, nbconvert 7.17.1 |
| Python 3.11.9 | sin tensorflow ni streamlit |
| `python` en el PATH | **es Python 2.7**: usar siempre `py -3.13` |

TensorFlow corre en CPU (sin GPU). Importarlo junto con Streamlit tarda 16–19 s.

---

## 2. Datos

### 2.1 Dataset original

| Propiedad | Valor medido |
|---|---|
| Filas × columnas | 235 795 × 56 (41 int, 10 float, 5 texto) |
| Nulos | 0 |
| Filas duplicadas | 0 |
| URL repetidas / `Domain` repetidos | 425 / 15 709 |
| `label` | 1 = 134 850 · 0 = 100 945 |

**Codificación de la etiqueta (verificada):** `label=1` es **legítima** (100 % `https://` y `www.`); `label=0` es **phishing**. El notebook 01 (celda 10) crea `phishing = 1 - label`, de modo que **1 = phishing**. La app usa `probabilidades[1]` como phishing y `prediccion == 1` (`app.py:509-510`): **el nombre de la clase se muestra correctamente**.

### 2.2 Muestra del RDA1 (`data/phishguard_muestra.csv`)

- 5 000 filas: 3 077 legítimas (61.54 %) y 1 923 phishing (38.46 %).
- 0 nulos, 0 filas, URL o hosts duplicados.
- Columnas: `URL`, `host`, 12 numéricas, `tld` (texto), `phishing`.
- Se obtiene así (notebook 01, celdas 28–52): 235 795 → se quitan 58 dominios con etiqueta contradictoria y se deja una fila por host → 219 036 → muestra estratificada de 5 000 (`random_state=42`).
- `features.py` actual reproduce exactamente las 13 columnas del CSV.

### 2.3 Leakage en las columnas originales

Método: split 80/20 estratificado (`random_state=42`) sobre las 235 795 filas; árbol con **una sola columna**. `corr` es contra `phishing` (negativo = más alto en legítimas). `MI` es información mutua normalizada por la entropía de la etiqueta (40 000 filas de train).

| Columna | corr | MI | acc 1 pregunta | acc árbol prof. 8 | ¿La usa el modelo? |
|---|---|---|---|---|---|
| `URLSimilarityIndex` | −0.860 | 0.975 | **0.9968** | **0.9968** | No |
| `LineOfCode` | −0.272 | 0.899 | **0.9547** | **0.9656** | No |
| `NoOfExternalRef` | −0.259 | 0.827 | **0.9606** | **0.9606** | No |
| `NoOfSelfRef` | −0.316 | 0.771 | 0.9498 | 0.9498 | No |
| `NoOfImage` | −0.275 | 0.796 | 0.9427 | 0.9427 | No |
| `NoOfJS` | −0.374 | 0.727 | 0.9338 | 0.9337 | No |
| `NoOfCSS` | −0.068 | 0.647 | 0.9056 | 0.9056 | No |
| `HasSocialNet` | −0.784 | 0.562 | 0.8820 | 0.8820 | No |
| `HasCopyrightInfo` | −0.743 | 0.463 | 0.8682 | 0.8682 | No |
| `IsHTTPS` | −0.609 | 0.333 | 0.7894 | 0.7894 | No |

Columnas de texto como única entrada (tasa de phishing por valor, aprendida en train): `TLD` 0.739 · `Title` 0.730 · `Domain` 0.652 · `URL` 0.575 · `FILENAME` 0.572.

Con varias columnas (gradient boosting):

| Conjunto | accuracy en prueba |
|---|---|
| 50 numéricas | 1.0000 |
| sin `URLSimilarityIndex` | 0.9999 |
| sin las 3 derivadas del corpus | 0.9999 |
| solo las 28 de HTML | 0.9980 |
| solo léxicas de la URL completa | 0.9976 |

**Razonamiento.** Quitar `URLSimilarityIndex` no basta: el HTML y el formato de la URL siguen dando ~99.8 %. En el formato, todas las legítimas son `https://www.dominio` (notebook 01, celda 25: una regla manual acierta 99.72 %). El RDA1 excluyó todo eso y trabaja solo con el host normalizado.

**Veredicto:** el modelo del RDA1 **no usa ninguna columna con fuga**. Un "99.9 %" en este proyecto sería señal de error, no de calidad.

### 2.4 Las 13 variables que sí se usan (medido solo en train, CV-5, árbol prof. 4)

La mejor por sí sola llega a 0.752 (`n_digitos`, `ratio_digitos`, `n_subdominios`); `host_len` 0.736, `hosting_gratuito` 0.732, `entropia` 0.716. Línea base 0.616. Ninguna regala la respuesta.

En train hay muy pocos casos de `es_ip` (2) y `punycode` (2).

### 2.5 Columnas de identificación

`URL` y `host` están en el CSV pero **no entran al modelo** (`X = df[COLUMNAS_MODELO]`, notebook 02, celda 3). `FILENAME`, `Domain` y `Title` no están en la muestra.

### 2.6 Dominios repetidos entre train y test

- Hosts en común: **0**.
- Dominio registrable en común (aproximado por las 2–3 últimas etiquetas): **167 de 1 000** filas de test, 164 de ellas phishing (`web.app` 31, `firebaseapp.com` 25, `repl.co` 15, `weeblysite.com` 15…).
- Rendimiento del RF del RDA1 por subgrupo:

| Subconjunto de test | n | phishing | detectados | recall | accuracy |
|---|---|---|---|---|---|
| Comparte dominio registrable | 167 | 164 | 164 | 1.000 | 1.000 |
| No comparte | 833 | 221 | 75 | **0.339** | 0.807 |
| Todo | 1 000 | 385 | 239 | 0.621 | 0.839 |

**Razonamiento.** Cada subdominio de `web.app` es un sitio distinto, así que no es un duplicado. Tampoco prueba que el solapamiento cause el acierto, porque `hosting_gratuito` ya marca esas plataformas. Sí muestra **dónde está el recall**: en phishing alojado en plataformas compartidas. Fuera de ellas se detecta 1 de cada 3. Es una limitación que hay que saber explicar; no justifica cambiar el split (el enunciado exige el mismo).

### 2.7 Otras limitaciones de las variables

- Vector de 13 variables: 455 de las 1 000 filas de test tienen uno idéntico a alguno de train. En la muestra, 184 vectores aparecen con **ambas etiquetas** (1 487 filas). Ningún modelo puede separar dos entradas idénticas: esto pone techo al rendimiento.
- Sesgo de recolección residual: tras quitar `www.`, tiene ≥1 subdominio el 14.8 % de las legítimas y el 57.5 % del phishing.
- `n_subdominios` cuenta los sufijos de segundo nivel: `puce.edu.ec` da 1 (`features.py:97`).
- Marcas y palabras se buscan como subcadena: `chase` coincide dentro de `purchase` (`features.py:105-106`).

---

## 3. Pipeline del RDA1

| Pregunta | Respuesta | Evidencia |
|---|---|---|
| ¿`random_state` fijo? | Sí, 42 | NB02 celda 5 |
| ¿Estratificado? | Sí | NB02 celda 5 |
| ¿Se guardó el split? | **No.** Se regenera por semilla (primeros índices de test: 3423, 3106, 562, 940, 2932) | NB02 |
| ¿Escalado/codificación solo con train? | Sí, dentro de un `Pipeline`; `cross_val_score` sobre `X_train` | NB02 celdas 7, 9, 11, 13 |
| ¿Algún `fit` sobre todo el dataset antes del split? | No en el modelo. El EDA sí miró los 219 036 dominios (incluye los de test) | NB01 celdas 34–46 |
| ¿Hiperparámetros elegidos mirando test? | No hay búsqueda; cómo se fijaron `150` y `15`: **NO VERIFICADO** | NB02 celda 9 |
| ¿Umbral elegido mirando test? | No, 0.5 por defecto | NB02 celda 13 |
| ¿Modelo elegido mirando test? | **Sí** | NB02 celda 16 |

Detalle menor: los dos pipelines comparten el mismo objeto `preprocesador` (celda 9). No altera resultados porque ambos se ajustan con el mismo `X_train`.

El notebook 01 recomienda `min_frequency=20` en el One-Hot del TLD (celdas 47 y 54); el notebook 02 no lo aplicó (180 categorías, 192 entradas, 70 TLD con un solo caso en train). El notebook 01 también recomienda reentrenar con toda la muestra; no se hizo, y para el Proyecto 3 conviene así.

### 3.1 Modelo tradicional final

**Random Forest** (`n_estimators=150`, `max_depth=15`, `class_weight='balanced'`, `random_state=42`), ajustado con 4 000 filas, preprocesado con `RobustScaler` + `OneHotEncoder(handle_unknown='ignore')`.

Verificado cargando el `.pkl` y reejecutando el notebook 02 en la copia:

| Modelo | accuracy | precision | recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| **Random Forest (elegido)**, test | 0.8390 | 0.9409 | 0.6208 | 0.7480 | 0.8576 |
| Regresión logística, test | 0.8430 | 0.8851 | 0.6805 | 0.7695 | 0.8743 |

Matriz de confusión del RF (filas = real [legítima, phishing]): `[[600, 15], [146, 239]]`. En train: accuracy 0.878, recall 0.698.

**Razonamiento (riesgo de defensa).** El RDA1 declaró que el **recall** era la métrica prioritaria (celdas 0 y 10), y en validación cruzada ganó la regresión logística (0.690 vs 0.650, celda 11). Aun así se eligió Random Forest, justificando con la precision **de test** (celda 16). En test, RF pierde en accuracy, recall, F1 y AUC; solo gana en precision. Las diferencias de accuracy son menores que el margen de error (±0.023 con n=1 000).

**Retroalimentación del docente sobre el RDA1:** no hay ningún documento en el proyecto. **NO VERIFICADO.**

---

## 4. Aplicación

| Pregunta | Respuesta |
|---|---|
| ¿Corre? | Sí. El servidor responde HTTP 200 y 7 entradas de prueba (válidas, vacía, malformada, punycode) no lanzan excepciones |
| Framework | Streamlit |
| ¿Mismo preprocesamiento? | Sí: `features.extraer_features` + `Pipeline` exportado (`app.py:477-503`) |
| ¿Métricas? | No muestra ninguna. Las de `DEMO.md:32` y el informe están escritas a mano |
| Rutas | Relativas al directorio de trabajo (`app.py:227`): si se lanza desde otra carpeta, no encuentra el modelo |

Falta frente al enunciado:

| Requisito | Estado |
|---|---|
| Un solo formulario | Cumple (campo URL; las 13 variables se derivan y se ven en un desplegable) |
| Botón que predice con **ambos** modelos | Falta |
| Resultados lado a lado | Falta |
| Indicar si coinciden | Falta |
| Probabilidad de la red | Falta |
| Tabla de métricas desde `metricas.json` | Falta |
| Preprocesador de la red cargado desde archivo | Falta |
| `requirements.txt` con tensorflow | Falta |
| README | Falta |

`DEMO.md:85` dice que la probabilidad del RF es "la proporción de árboles que votan". En scikit-learn es el **promedio de las probabilidades** que da cada árbol. Corregir antes de la defensa.

---

## 5. Margen de mejora (diagnóstico; test intacto)

### 5.1 CV-5 sobre las 4 000 filas de train, umbral 0.5

| Modelo | acc | precision | recall | F1 | AUC |
|---|---|---|---|---|---|
| RF del RDA1 | 0.8423 | 0.9157 | 0.6495 | 0.7600 | 0.8661 |
| Reg. logística del RDA1 | 0.8430 | 0.8754 | 0.6899 | 0.7716 | 0.8725 |
| RF + n-gramas del host | 0.8347 | 0.9071 | 0.6352 | 0.7472 | 0.8637 |
| Reg. logística + n-gramas | 0.8363 | 0.8842 | 0.6606 | 0.7562 | 0.8664 |
| Keras [32,16], 30 epochs | 0.8490 | 0.9047 | 0.6788 | 0.7756 | 0.8701 |
| Keras [32,16], `min_frequency=20` | 0.8333 | 0.9074 | 0.6307 | 0.7442 | 0.8629 |
| Keras [64] + n-gramas, dropout 0.5 | 0.8405 | 0.8725 | 0.6853 | 0.7677 | 0.8726 |

Mover el umbral del RF a 0.47 (elegido en esa CV) solo sube el recall de 0.650 a 0.661.

### 5.2 Curva por tamaño de entrenamiento (validación: 20 000 dominios ajenos al split)

| Filas de train | RF del RDA1 F1 / recall | Reg. log. + n-gramas F1 / recall |
|---|---|---|
| 4 000 | 0.768 / 0.654 | 0.765 / 0.669 |
| 20 000 | 0.772 / 0.663 | 0.803 / 0.751 |
| 100 000 | 0.772 / 0.662 | 0.818 / 0.766 |

**Razonamiento.** Con 4 000 filas, cambiar de algoritmo o añadir texto mueve las métricas dentro del ruido. La única palanca grande es tener más datos **y** n-gramas, y eso rompe "la misma división train/test del RDA1".

### 5.3 Comportamiento de la red

Con [32,16] (6 721 parámetros, 3 200 filas de ajuste tras `validation_split=0.2`): `val_loss` mínimo en el epoch 13 (0.347); en el 60 sube a 0.402 mientras la pérdida de train baja a 0.282. **Sobreajusta**; las curvas darán una justificación clara de los epochs.

Con `StandardScaler`, `es_ip=1` y `punycode=1` se convierten en **44.7** (son rarísimos en train). La red puede comportarse de forma extrema con URLs de IP o punycode: probarlo en la app.

---

## 6. Brecha contra la rúbrica

| Criterio | Pts | Estado | Evidencia | Riesgo |
|---|---|---|---|---|
| 1. Red neuronal en Keras | 2.0 | **Falta** | No hay código Keras ni `.keras` | Medio: sobreajuste temprano que hay que interpretar |
| 2. Comparación | 1.75 | **Falta** (hay base: split reproducible y métricas del RF) | NB02 celdas 5 y 13 | Medio: resultados casi empatados; elección del RF débil |
| 3. App web | 2.0 | **Parcial** | Sección 4 | Medio: carga lenta de TensorFlow |
| 4. Documentación y reproducibilidad | 0.5 | **Parcial** | NB01 no corre; sin README; sin tensorflow | Bajo si se hace un notebook nuevo en la raíz |
| 5. Defensa | 6.25 | **Falta preparación** | Solo `DEMO.md` con 5 preguntas (una con error) | **Alto**: vale la mitad y es individual |

---

## 7. Riesgos de reproducibilidad

| Riesgo | Evidencia |
|---|---|
| **NB01 falla en su primera celda de código** (`ModuleNotFoundError: features`), con o sin CSV | Ejecutado con `cwd=notebooks/`. Desde la raíz del proyecto sí termina (62 s) |
| NB01 lee y escribe `data/` relativo a su carpeta; NB02 lee `../data/` | NB01 celdas 5 y 53; NB02 celda 3 |
| CSV original no incluido | `data/` solo tiene la muestra |
| NB02 corre de punta a punta (18 s) | Ejecutado en la copia |
| Ruta absoluta de otro equipo | `COMO_EJECUTAR.md` |
| Dependencias sin declarar o sin fijar | `requirements.txt`: sin tensorflow, keras, ipykernel; numpy/pandas/joblib sin versión exacta |
| Semillas de Keras | No hay código todavía. Probado: con `keras.utils.set_random_seed(42)` la pérdida es **idéntica** en dos procesos (CPU de este equipo). En otro equipo: **NO VERIFICADO** |
| Instalación en un entorno limpio | **NO VERIFICADO** |

---

## 8. Otros puntos no verificados

- Cómo calculó el autor `URLSimilarityIndex`. El notebook 01 (celda 23) afirma que usa información del propio corpus; aquí solo se verificó que da 99.68 % sola. En la defensa conviene decir eso y que la app no puede calcularla.
- Cómo se armaron las listas de `features.py` (palabras, marcas, hosting). Si salieron de mirar todo el dataset, hay un sesgo optimista leve.

---

## 9. Conclusiones

1. **No hay fuga que invalide las métricas del RDA1.** El preprocesamiento se ajusta solo con train y las columnas con fuga están excluidas. Las 4 cifras del informe se reproducen exactas.
2. **El punto débil del RDA1 es la elección del modelo:** se miró el test y se contradijo el criterio de recall.
3. **El rendimiento honesto ronda 0.84 de accuracy y 0.76–0.78 de F1.** Lo esperable es un empate entre red y RF. Esto es una expectativa basada en CV, no un resultado en test.
4. **El recall depende del phishing en hosting compartido** (100 % ahí, 34 % fuera).
5. **El trabajo pendiente es construir** (red, comparación, export, app, notebook), no reparar la base.
