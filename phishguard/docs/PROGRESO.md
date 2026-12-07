# Progreso — Proyecto 3 PhishGuard

| Fase | Estado |
|---|---|
| 0 Auditoría y plan | Cerrada (2026-12-06) |
| 1 + 2 Base y preparación | Cerrada (2026-12-06) |
| 3 Red Keras | Cerrada (2026-12-07) · commit `eb41654` |
| 4 + 5 Comparación y exportación | Cerrada (2026-12-07) · commit `092c591` |
| 6 App | Cerrada (2026-12-07) · commit `8c657b3` |
| 7 Notebook-manual y entrega | Cerrada (2026-12-07) · commits `ff4b946`, `2acd23c` |
| 8 Defensa | **Cerrada (2026-12-07)** |

Repositorio: `chuchobck/Phishing_AI_redneuronal`, rama `claude/lucid-fermat-j7ufw6`. Desde la Fase 3 se hace commit y push al cerrar cada fase.

---

## Fase 8 — Preparación de la defensa

### Qué se hizo
- `docs/DEFENSA.md`:
  - resumen de una página: problema, datos, las dos soluciones, la tabla de test, McNemar p = 0,054 (empate) y 5 frases clave;
  - guion de unos 8 minutos con tiempos: Wismar (NB §1–4), James (NB §5–6) y Carlos (NB §7), más 3 minutos de demo;
  - 40 preguntas con respuesta corta en los grupos A–F y 9 preguntas trampa con respuesta honesta, cada una con la sección del notebook que la respalda;
  - plan B y lista de comprobación del día.
- `docs/capturas_demo/`: 5 capturas de la app actual, una por caso de la demo (wikipedia, phishing típico, hosting compartido, club42.nl, google.com). Son el plan B si falla la demo en vivo.
- No se tocaron el notebook, la app ni los modelos. Las cifras se copiaron del notebook y de `metricas.json`.

### Pendientes
- Hacer el simulacro: cada integrante responde preguntas de una parte que no presenta.
- Siguen pendientes los de la Fase 7 en Windows: `armar_entrega.ps1` y confirmar que ya no aparece el "Logging error".

---

## Fase 7 — Notebook-manual final y entrega

### Qué se hizo
- **Notebook** (61 celdas):
  - Índice actualizado y glosario completo (sección 0), que ahora incluye binary cross-entropy, Adam, Dropout, validación, umbral, F1 y McNemar.
  - Comentarios en todas las celdas de código que no tenían.
  - Formato manual completo en las decisiones que faltaban: E1–E3, E4–E5, 7.2, 7.3 y 7.4.
  - Sección nueva **9. Limitaciones conocidas**, con una celda que lo demuestra usando los modelos exportados y URLs escritas a mano, sin el conjunto de prueba: marcas en dominios oficiales (`n_marcas = 1` vale 9,1 tras escalar; la red marca google.com y amazon.com), saturación con IP y punycode (44,7 → p = 1.000) y por qué E5 no se adoptó, uso solo del dominio, hosting compartido.
  - Sección **10. Cómo reproducir**: entorno virtual, semillas, qué se sobrescribe y los avisos de TensorFlow.
  - La conclusión 7.5 no se cambió.
- **Ejecución completa en el entorno virtual limpio** (creado solo con `requirements.txt`, con el kernel del propio venv; ≈ 3 min 20 s): 0 errores, salidas guardadas. Mismas cifras que en las fases 3–5:
  - Validación de E1: F1 0.7945 con N = 25; las 5 redes dan diferencia 0 al reentrenar.
  - Test: red 0.8530 / 0.9474 / 0.6545 / 0.7742; RF 0.8390 / 0.9409 / 0.6208 / 0.7480.
  - McNemar: b = 30, c = 16, p = 0.0541.
  - `metricas.json` sin cambios. En `predicciones_test.csv` solo cambian decimales del RF del orden de 2e-16 (`n_jobs=-1`); la red es idéntica.
- **App, corrección para Windows:** se quitó la redirección de stderr. Ahora se fijan `TF_CPP_MIN_LOG_LEVEL=3` y `TF_ENABLE_ONEDNN_OPTS=0` antes de importar TensorFlow, y los loggers `tensorflow` y `absl` se bajan a ERROR. Comprobado:
  - Con oneDNN desactivado, la probabilidad de la red cambia como máximo 1.3e-07 y la clase es la misma en las 1 000 filas de test (el caso más cercano está a 0.0048 del umbral).
  - Las pruebas AppTest pasan igual.
  - En Linux desaparece el aviso de oneDNN; quedan dos líneas de C++ ("Could not find cuda drivers…") que TensorFlow escribe antes de inicializar sus logs y que no se pueden quitar sin tocar stderr. No aparece ningún "Logging error".
- **`DEMO.md` reescrito** para la app de dos modelos: guion de 3 minutos (wikipedia.org, phishing típico, hosting compartido, club42.nl) con la nota sobre google.com y una tabla de resultados ya probados.
- **README:** sección "Armar el ZIP", aviso sobre las líneas de TensorFlow, estructura y limitaciones. **requirements.txt:** nota sobre absl-py.
- **Entrega:** `docs/CONTENIDO_ENTREGA.md` (qué va y qué no, con motivo) y `armar_entrega.ps1` (rutas relativas a `$PSScriptRoot`, comprueba que no falte nada, copia a una carpeta temporal, excluye `__pycache__`/`.ipynb_checkpoints` y crea el ZIP con `ZipFile`, que incluye `.streamlit/`). `.gitignore` ignora el ZIP.

### Cómo se probó el script de entrega
No se pudo ejecutar PowerShell en el contenedor: la descarga de PowerShell portable fue bloqueada por los permisos del entorno. Se reprodujo su lógica en Python, leyendo las listas del propio `.ps1`. El ZIP resultante tiene 26 archivos y 2,6 MB. Descomprimido en otra carpeta, `pruebas/prueba_app.py` pasó completo desde esa copia con el venv limpio. **Pendiente:** ejecutar `armar_entrega.ps1` en tu PC.

### Archivos tocados
| Archivo | Cambio |
|---|---|
| `Proyecto3_Redes_Neuronales.ipynb` | manual completo, secciones 9–10, reejecutado en venv limpio |
| `app.py` | logs de TensorFlow sin tocar stderr |
| `DEMO.md`, `README.md`, `requirements.txt` | reescrito / actualizados |
| `docs/CONTENIDO_ENTREGA.md`, `armar_entrega.ps1` | nuevos |
| `modelos/modelo_red.keras`, `modelos/predicciones_test.csv` | reescritos por la ejecución (mismos pesos y predicciones) |
| `../.gitignore` | ignora `Entrega_Proyecto3.zip` |
| `docs/PROGRESO.md` | este registro |

### Ajuste posterior (2026-12-07)
- `docs/AUDITORIA_FASE0.md` sale del ZIP; los notebooks 01 y 02 siguen dentro. El ZIP queda con 25 archivos.
- El notebook ya no cita la auditoría: la sección 2.3 remite al notebook 01, la 5 explica de dónde sale el dato, y la 9 tiene una celda nueva que recalcula los 184 vectores con ambas etiquetas (1 487 filas). En 7.5 solo cambió la cita "(auditoría 2.7)" por "(sección 9)"; el texto de la conclusión es el mismo.
- El README ya no menciona `armar_entrega.ps1` ni `docs/`; cómo armar el ZIP queda en `docs/CONTENIDO_ENTREGA.md`.
- Verificado: notebook reejecutado en el venv limpio sin errores y con las mismas cifras. El ZIP armado y descomprimido no tiene ninguna referencia a archivos que quedan fuera, y las pruebas de la app pasan desde esa copia. El notebook 01 sigue necesitando el CSV original de PhiUSIIL para regenerar la muestra; está documentado y no va en el ZIP por tamaño.

### Pendientes
- Ejecutar `armar_entrega.ps1` en Windows y revisar el ZIP (pasos al final de `docs/CONTENIDO_ENTREGA.md`).
- Confirmar en tu PC que ya no aparece "--- Logging error ---" al lanzar la app.
- Opcional: reejecutar el notebook en tu PC para que la celda de versiones muestre Python 3.13.5 (ahora muestra 3.13.18, del contenedor).
- Fase 8: `docs/DEFENSA.md`, simulacro.

---

## Fase 6 — App web

### Qué se hizo
- `app.py` ampliado, no rehecho: se conservan el tema, las fuentes, la línea de metro, los ejemplos y el desplegable de las 13 variables.
  - Un formulario (la URL) y un botón que clasifica con **los dos modelos a la vez**. Cada uno usa su preprocesamiento, cargado de `modelos/`: el RF con su pipeline (RobustScaler + One-Hot), la red con `preprocesador_red.joblib` (StandardScaler + One-Hot).
  - **Resultados lado a lado:** dos tarjetas con el nombre de la clase (Legítima/Phishing, vía `codificador_clases.joblib`) y la franja "Los modelos coinciden: …" / "Los modelos no coinciden". La terminal de la línea de metro resume: PHISHING, LEGÍTIMA o SIN ACUERDO (en ámbar).
  - **Probabilidad de la red** de la clase predicha: p si predice Phishing, 1 − p si predice Legítima. La del RF no se muestra (el enunciado no la pide).
  - **Tabla de métricas de test** de los dos modelos, leída de `metricas.json`, con el resultado de McNemar (también del JSON). Siempre visible.
  - Carga con `st.cache_resource` y rutas desde `Path(__file__).parent`. Los avisos de C++ de TensorFlow (oneDNN, CUDA) salen antes de que actúe `TF_CPP_MIN_LOG_LEVEL`, así que se redirige stderr mientras se importa Keras. La terminal del servidor queda limpia.
  - **Errores sin traza:** si falta un archivo, se nombra cuál y cómo regenerarlo; también hay mensajes para TensorFlow no instalado, archivo dañado, `metricas.json` mal formado, URL vacía, sin dominio o malformada.
- `requirements.txt` con versiones fijas: las de la app coinciden con `metricas.json`; las de los notebooks son las de tu PC (auditoría) salvo `scipy` e `ipykernel`, que son las del contenedor.
- `README.md` nuevo (qué es, estructura, entorno con `python -m venv`, instalación, ejecución, archivos de `modelos/`, cómo regenerarlos, pruebas, limitaciones). `COMO_EJECUTAR.md` se eliminó: su contenido está en el README, sin la ruta de OneDrive de un integrante.
- `pruebas/prueba_app.py`: prueba con `streamlit.testing.v1.AppTest`, sin navegador.

### Archivos tocados
| Archivo | Cambio |
|---|---|
| `app.py` | dos modelos, tarjetas, coincidencia, tabla de métricas, carga y errores |
| `requirements.txt` | versiones fijas, con TensorFlow y Keras |
| `README.md` | nuevo |
| `COMO_EJECUTAR.md` | eliminado (consolidado en el README) |
| `pruebas/prueba_app.py` | nuevo |
| `docs/PROGRESO.md` | este registro |

No se tocó el test ni se reentrenó nada; `modelos/` no cambió.

### Pruebas (AppTest; también en un entorno virtual limpio con `pip install -r requirements.txt`, `pip check` sin conflictos)

| Caso | Entrada | RF | Red | p red (clase predicha) | Coinciden |
|---|---|---|---|---|---|
| Legítima conocida | `https://www.wikipedia.org` | Legítima | Legítima | 0.952 | sí |
| Phishing típico | `http://secure-paypal-login-verify.com/account/update` | Phishing | Phishing | 1.000 | sí |
| Hosting compartido | `https://secure-bancopichincha-login.web.app` | Phishing | Phishing | 1.000 | sí |
| IP | `http://192.168.10.5:8080/admin` | Phishing | Phishing | 1.000 | sí |
| Punycode | `https://xn--pypal-4ve.com/signin` | Phishing | Phishing | 1.000 | sí |
| Vacía | `""` | — | — | — | aviso "Escriba o pegue una URL…" |
| Sin dominio | `hola mundo` | — | — | — | aviso "No se encontró un dominio…" |
| Malformada | `http://[::1` | — | — | — | aviso "La URL no tiene un formato válido…" |
| Desacuerdo | `club42.nl` | Phishing | Legítima | 0.748 | no |
| Desacuerdo | `https://www.google.com` | Legítima | Phishing | 0.629 | no |

Además: sin excepciones en ningún caso; la tabla de la app coincide con `metricas.json` (8 celdas, 4 decimales) en todas las pantallas; el botón de ejemplo funciona; con `preprocesador_red.joblib` oculto la app muestra "Faltan archivos en la carpeta modelos/: preprocesador_red.joblib…". Capturas revisadas en Chromium (escritorio 1280 px y móvil 400 px).

### Comportamientos raros (para la demo y la defensa)
- **Marcas legítimas:** `google.com` y `amazon.com` salen Phishing en la red (p = 0.63 y 0.62) y Legítima en el RF; `paypal.com` y `mail.google.com` salen Phishing en los dos. La variable `n_marcas` cuenta la marca aunque el dominio sea el oficial, y en la muestra las legítimas casi nunca contienen marcas. No usar esos dominios como "ejemplo legítimo" en la demo, o usarlos a propósito para explicar la limitación.
- **IP y punycode dan p = 1.000 en la red:** `es_ip`/`punycode` = 1 se convierte en 44.7 tras escalar (2 casos de cada uno en train) y la sigmoid se satura. El RF también dice Phishing. Es el riesgo anotado en las fases 2–3: el resultado es razonable, pero la certeza del 100 % no está respaldada por datos.

### Cosas a recordar
- `DEMO.md` describe la app del RDA1 (un solo modelo, probabilidades del RF como "99,4 %" o "75,6 % de confianza"). Hay que reescribirlo en la Fase 8.
- No probé la reejecución del notebook dentro del entorno virtual limpio (solo la app). La Fase 7 lo hará.

### Cómo ejecutar
Desde `phishguard/`: `python -m venv .venv`, activar, `python -m pip install -r requirements.txt`, `streamlit run app.py`. Detalle en `README.md`.

### Qué sigue
Fase 7: notebook-manual y reproducibilidad (glosario, "Cómo reproducir", ejecución limpia, zip de entrega).

---

## Fases 4 + 5 — Comparación en test y exportación

### Qué se hizo
- **Sección 7:** evaluación **única** en test de la red E1 (la misma que se exporta, sin reentrenar) y del RF exportado; umbral 0.5. Las probabilidades y predicciones de red, RF y logística se guardan en `modelos/predicciones_test.csv`, y todo lo demás (tabla, matrices, McNemar, errores, subgrupos) se calcula leyendo ese archivo. Solo una celda llama a `predict` sobre `X_test_red`.
- **Sección 8:** exportación a `modelos/` y celda de recarga con comprobaciones (`assert`) y una URL de punta a punta por `features.py`.
- **Una sola ruta para el RF:** las 4 copias de `modelo_phishguard.pkl` daban las mismas predicciones en las 5 000 filas (probabilidades iguales hasta 4e-16; la diferencia viene de `n_jobs=-1`). Queda solo `modelos/modelo_phishguard.pkl`. La carpeta `modelo/` pasó a llamarse `modelos/`.
- `app.py`: carga el RF desde `Path(__file__).parent / "modelos"` (funciona aunque se lance desde otro directorio; probado). Se quitó `import os`, que ya no se usaba.
- `notebooks/02_Modelado_PhishGuard.ipynb`: la celda de exportación guarda solo en `../modelos/modelo_phishguard.pkl`. Se vació su salida antigua, porque mostraba las rutas viejas; no se reejecutó el notebook 02.
- En el contenedor se instaló también `streamlit==1.67.0` (la versión de tu PC) para probar que `app.py` carga el modelo.

### Archivos tocados
| Archivo | Cambio |
|---|---|
| `Proyecto3_Redes_Neuronales.ipynb` | secciones 7 y 8 nuevas; `DIR_MODELO = modelos/`; índice; reejecutado completo sin errores (≈ 2 min 40 s) |
| `modelos/` | antes `modelo/`; nuevos: `modelo_red.keras`, `preprocesador_red.joblib`, `codificador_clases.joblib`, `metricas.json`, `predicciones_test.csv` |
| `modelo_phishguard.pkl`, `notebooks/modelo_phishguard.pkl`, `notebooks/modelo/` | eliminados (copias) |
| `app.py` | ruta del modelo |
| `notebooks/02_Modelado_PhishGuard.ipynb` | celda de exportación |
| `docs/PLAN_FASES.md`, `docs/PROGRESO.md` | ajuste y este registro |

### Métricas en test (1 000 filas, clase phishing, umbral 0.5)

| Modelo | accuracy | precision | recall | F1 | FP | FN |
|---|---|---|---|---|---|---|
| Red neuronal (E1) | 0.8530 | 0.9474 | 0.6545 | 0.7742 | 14 | 133 |
| Random Forest (RDA1) | 0.8390 | 0.9409 | 0.6208 | 0.7480 | 15 | 146 |
| Reg. logística (ref., solo notebook) | 0.8430 | 0.8851 | 0.6805 | 0.7695 | 34 | 123 |

Matrices: red `[[601, 14], [133, 252]]` · RF `[[600, 15], [146, 239]]`.

**McNemar exacta:** solo la red acierta 30, solo el RF acierta 16 → **p = 0.054**, sin diferencia significativa. De los desacuerdos en phishing, la red gana 19 y el RF 6; en legítimas, 11 frente a 10.

**Hosting compartido (auditoría 2.6):**

| Subgrupo | filas | phishing | recall red | recall RF |
|---|---|---|---|---|
| Dominio registrable en train | 167 | 164 | 1.000 | 1.000 |
| Fuera de ese grupo | 833 | 221 | 0.398 | 0.339 |
| `hosting_gratuito = 1` | 131 | 131 | 1.000 | 1.000 |
| `hosting_gratuito = 0` | 869 | 254 | 0.476 | 0.425 |

La red y el RF coinciden en el 95.4 % de las URLs (Spearman 0.80). Ninguno de los dos detecta 127 de las 385 URLs de phishing.

### Conclusión (resumen)
Empatan estadísticamente. La red es algo mejor en las cuatro métricas y la diferencia está en phishing fuera del hosting gratuito, con las mismas falsas alarmas. Ambas aprendieron lo mismo en lo esencial, y la limitación (recall bajo fuera del hosting compartido) es de las variables, no del modelo. El F1 de la red baja de 0.795 en validación a 0.774 en test, como se esperaba.

### Cosas a recordar
- `metricas.json` lleva la fecha de ejecución: cambia cada vez que se corre el notebook.
- Umbral del RF: `predict` elige phishing si p > 0.5 (comprobado con `assert`); la red, si p ≥ 0.5. Solo difieren en p = 0.5 exacto, que no ocurre en test.
- La salida del notebook muestra Python 3.13.18 (contenedor). Al reejecutarlo en tu PC, comprueba que la tabla de test y McNemar no cambian.
- Las rutas de `features.py`, `DEMO.md` y `COMO_EJECUTAR.md` no mencionaban `modelo/`; no se tocaron.

### Qué sigue
Fase 6 (app): cargar red + preprocesador + RF desde `modelos/`, dos tarjetas, coincidencia, tabla desde `metricas.json`, `requirements.txt` con las versiones de tu PC y README.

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
