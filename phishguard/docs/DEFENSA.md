# Defensa — PhishGuard, Proyecto 3 (red neuronal frente a Random Forest)

Material de estudio para **Wismar, James y Carlos**. Cada respuesta cita la sección del notebook `Proyecto3_Redes_Neuronales.ipynb` (abreviado "NB §") donde se puede comprobar. Todas las cifras salen de ese notebook o de `modelos/metricas.json`.

---

## 1. Resumen de una página

**Problema.** Decidir si una URL es phishing mirando **solo el nombre del dominio**, sin abrir la página (NB §1).

**Datos.** PhiUSIIL (235 795 URLs). Usamos la muestra del RDA1: 5 000 dominios, 38,5 % phishing, con el mismo split del RDA1: **4 000 train / 1 000 test**, estratificado, `random_state=42` (NB §3). Ningún host está en ambos conjuntos.

**Variables.** 13 calculadas desde el dominio con `features.py`: 12 numéricas (longitud, subdominios, dígitos, guiones, entropía, IP, punycode, palabras de urgencia, marcas, hosting gratuito…) y el TLD. Solo el nombre: las columnas originales del dataset tenían fuga, por ejemplo `URLSimilarityIndex` acierta el 99,68 % sola (NB §2.3).

**Dos soluciones.**

| | Modelo tradicional | Red neuronal |
|---|---|---|
| Modelo | Random Forest del RDA1 (150 árboles, profundidad 15, `class_weight='balanced'`) | Keras: 192 entradas → **Dense 32 ReLU** → Dense 1 sigmoid (6 209 parámetros) |
| Preprocesamiento | RobustScaler + One-Hot del TLD (dentro del pipeline) | StandardScaler + One-Hot del TLD, ajustados solo con train |
| Entrenamiento | 4 000 filas | 3 200 filas (las últimas 800 son validación); Adam, batch 32, **25 epochs** |

**Resultados en test** (1 000 dominios, clase phishing, umbral 0,5; NB §7.1):

| Modelo | Accuracy | Precision | Recall | F1 | Falsas alarmas | Phishing no detectado |
|---|---|---|---|---|---|---|
| Red neuronal | 0,8530 | 0,9474 | 0,6545 | 0,7742 | 14 | 133 |
| Random Forest | 0,8390 | 0,9409 | 0,6208 | 0,7480 | 15 | 146 |
| Reg. logística (referencia) | 0,8430 | 0,8851 | 0,6805 | 0,7695 | 34 | 123 |

**Veredicto (McNemar, NB §7.2).** En las 46 URLs donde discrepan, la red acierta 30 y el RF 16: **p = 0,054**. No es significativo: **empatan**. La red es algo mejor en las cuatro métricas, pero no podemos afirmar que sea mejor.

**Cinco frases que todos deben saber decir de memoria**
1. "Usamos solo el nombre del dominio, porque las otras columnas del dataset tenían fuga y daban un 99 % falso."
2. "La red es una capa oculta de 32 neuronas ReLU con salida sigmoid, entrenada 25 epochs porque ahí la pérdida de validación llega a su mínimo."
3. "Todas las decisiones de la red se tomaron con validación; el test se usó una sola vez, al final."
4. "La red es un poco mejor en las cuatro métricas, pero McNemar da p = 0,054: estadísticamente empatan."
5. "Los dos detectan el 100 % del phishing en hosting gratuito y menos de la mitad fuera de él: el límite está en las variables, no en el modelo."

---

## 2. Guion de defensa (≈ 8 minutos)

| Tiempo | Quién | Qué explica | Dónde |
|---|---|---|---|
| 0:00–1:45 | **Wismar** | Problema, dataset, fuga de datos y por qué solo el dominio; split 4 000/1 000; el Random Forest del RDA1 y su control de reproducción | NB §1–4 |
| 1:45–4:00 | **James** | Preparación (StandardScaler solo con train, one-hot); regla de elección escrita antes de entrenar; los 5 experimentos; curvas y por qué 25 epochs | NB §5–6 (tabla 6.6 y curvas) |
| 4:00–5:00 | **Carlos** | Comparación en test: tabla, matrices de confusión, McNemar (empate), hosting compartido | NB §7 |
| 5:00–8:00 | **Carlos** (James maneja el teclado si hace falta) | **Demo en vivo** | App |

**Frases de transición**
- Wismar → James: "Con los mismos datos y el mismo split, James explica cómo construimos la red."
- James → Carlos: "Con la red elegida solo con validación, Carlos la compara con el Random Forest en el test."

### Demo (3 minutos) — guion detallado en `DEMO.md`

1. **`https://www.wikipedia.org`** → los dos dicen Legítima; la red, 95,2 %. Explicar que es la probabilidad de la clase predicha (1 − p).
2. **`http://secure-paypal-login-verify.com/account/update`** → los dos dicen Phishing (red 100 %). Señalar las estaciones: marca *paypal* y palabras de urgencia.
3. **`https://secure-bancopichincha-login.web.app`** (o el botón de ejemplo `firebaseapp`) → Phishing en los dos. "En test detectaron el 100 % del phishing en hosting gratuito."
4. **`club42.nl`** → **no coinciden**: RF Phishing, red Legítima (74,8 %). La línea se vuelve ámbar y la app pide tratarlo como sospechoso.
5. **Limitación: `google.com`** → la red dice Phishing (62,9 %) y el RF Legítima. La variable de marcas cuenta *google* aunque sea el dominio oficial (NB §9).

Cerrar señalando la tabla de abajo: "Las métricas se leen de `metricas.json`; McNemar 0,054: empate."

---

## 3. Banco de preguntas (con respuesta corta)

### A. Red neuronal

**1. ¿Qué arquitectura tiene la red?**
Es `Sequential`: 192 entradas (12 numéricas + 180 columnas one-hot del TLD), una capa `Dense` de 32 neuronas con ReLU y una salida `Dense` de 1 neurona con sigmoid. Tiene 6 209 parámetros: 192×32 + 32 en la capa oculta y 32 + 1 en la salida. NB §6.7.

**2. ¿Por qué ReLU en la capa oculta?**
`max(0, x)` da no linealidad: sin ella, apilar capas equivale a una regresión lineal. Es barata y su gradiente no se apaga para valores positivos, a diferencia de sigmoid o tanh. NB §6.7 y glosario §0.

**3. ¿Por qué sigmoid en la salida?**
Convierte la suma de la última neurona en un valor entre 0 y 1, que leemos como probabilidad de phishing. Con umbral 0,5 decidimos la clase. Es la pareja natural de `binary_crossentropy`. NB §6.7.

**4. ¿Qué es `binary_crossentropy`?**
La pérdida para dos clases: −[y·log(p) + (1−y)·log(1−p)]. Castiga mucho una probabilidad alta en la clase equivocada. Es lo que Adam minimiza y lo que muestran las curvas de "pérdida". NB §6.7.

**5. ¿Qué hace Adam?**
Es el optimizador. Con el gradiente que calcula la backpropagation, actualiza cada peso con un paso adaptado según el promedio de sus gradientes recientes (momento) y su magnitud. Usamos la tasa por defecto, 0,001. NB §6.3 y §6.7.

**6. ¿Qué es la backpropagation?**
El cálculo, con la regla de la cadena, de cuánto contribuyó cada peso al error, desde la salida hacia atrás. Da el gradiente que Adam usa para corregir los pesos en cada batch. Glosario §0.

**7. ¿Qué es un epoch y qué es un batch?**
Un epoch es una pasada completa por las 3 200 filas de ajuste. Un batch son 32 filas: con cada uno se calcula el gradiente y se actualizan los pesos una vez. Son 100 actualizaciones por epoch y 2 500 en los 25 epochs. NB §6.7.

**8. ¿Qué es el sobreajuste y cómo lo vieron?**
Es cuando el modelo memoriza el entrenamiento y empeora en datos nuevos. Se ve cuando la pérdida de train sigue bajando y la de validación se aplana y sube. En E1 eso pasa hacia el epoch 10–25: en el epoch 100 la validación sube a 0,374 mientras train baja a 0,289. NB §6.6.

**9. ¿Cómo se leen sus curvas?**
Al principio las dos pérdidas bajan juntas. Al inicio la de validación queda incluso por debajo de la de train, porque la de train promedia todo el epoch. Luego se separan: train sigue bajando y validación tiene su mínimo (0,341 en el epoch 25) y sube despacio. En E3, con dos capas, el mínimo llega en el epoch 9 y sube hasta 0,478. NB §6.6.

**10. ¿Por qué 25 epochs?**
Porque es el epoch con la menor `val_loss` de E1 en una exploración de 100 epochs; esa regla quedó escrita antes de entrenar (NB §6.1). Luego reentrenamos desde cero con 25 epochs fijos, sin EarlyStopping, y da exactamente la misma pérdida que la exploración. NB §6.7.

**11. ¿Por qué una sola capa de 32 y no algo más grande?**
E2 (64 neuronas) tuvo F1 de validación 0,7984 frente a 0,7945 de E1: una diferencia menor que 0,01, que es ruido. Por la regla de empate gana la más simple. E3 (64-32) fue peor (0,7882) y sobreajustó antes. NB §6.4.

**12. ¿Por qué `set_random_seed(42)` antes de cada red?**
Para que todas partan de los mismos pesos iniciales y el mismo barajado. Así las diferencias se deben al cambio probado y no al azar, y el resultado es reproducible. NB §6.3; reentreno con diferencia 0 en §6.6.

### B. Preprocesamiento

**13. ¿Por qué StandardScaler y por qué solo con train?**
La red aprende mejor con entradas de escala parecida: sin escalar, `host_len` (decenas) dominaría a `ratio_digitos` (0 a 1). Se ajusta solo con train porque usar el test filtraría su media y desviación a la preparación. NB §5 (la celda comprueba que la media es la de train).

**14. ¿Qué es one-hot y por qué en el TLD?**
Convierte el TLD en una columna 0/1 por cada valor visto en train (180). Codificarlo como 0, 1, 2… inventaría un orden que no existe. Un TLD nuevo deja todas sus columnas en 0: hay 13 casos así en test. NB §5.

**15. ¿Qué es la fuga de datos (leakage) y cómo la evitaron?**
Es darle al modelo información que no tendrá al predecir de verdad. Evitamos dos fugas: las columnas del dataset que casi son la etiqueta (`URLSimilarityIndex`, 99,68 % sola) y el formato de las URLs legítimas, todas con `https://www.` (NB §2.2–2.3). Además, todo el preprocesamiento se ajusta solo con train (NB §5).

**16. ¿Por qué el test se usa una sola vez?**
Si lo miráramos para elegir arquitectura o epochs, su resultado dejaría de medir datos nuevos y saldría optimista. Toda decisión de la red se tomó con validación. Hay una sola llamada a `predict` sobre el test, y sus resultados se guardan en `predicciones_test.csv`. NB §6 (intro) y §7.

**17. ¿Qué filas usa `validation_split=0.2`?**
Las últimas 800 de train, que Keras separa antes de barajar: 36,8 % de phishing frente a 38,9 % en las 3 200 de ajuste. Lo comprobamos: la pérdida en esas 800 filas coincide con la `val_loss` de Keras. NB §6.2 y §6.7.

**18. ¿La validación influyó en el escalador?**
Sí, un poco: el StandardScaler se ajustó con las 4 000 filas de train, incluidas las 800 que luego son validación. Seguimos el procedimiento del enunciado. Lo que protege las métricas finales es que el test no participa. NB §5 ("Dos cosas que conviene saber explicar").

### C. Comparación

**19. ¿Qué miden accuracy, precision, recall y F1?**
- Accuracy: aciertos sobre el total.
- Precision: de lo marcado como phishing, cuánto lo era (red 0,947).
- Recall: del phishing real, cuánto se detectó (red 0,655).
- F1: media armónica de precision y recall; solo es alta si ambas lo son.

NB §7.1.

**20. ¿Cómo se lee la matriz de confusión?**
Filas = clase real, columnas = predicción. Red: [[601, 14], [133, 252]], es decir 14 falsas alarmas y 133 phishing no detectados. RF: [[600, 15], [146, 239]]. NB §7.1 y `metricas.json`.

**21. ¿Qué error cuesta más en phishing?**
El falso negativo: un phishing que pasa como legítimo deja al usuario expuesto a perder contraseñas o dinero. La falsa alarma solo molesta. La red tiene menos falsos negativos (133 frente a 146) y un costo menor para cualquier peso k que se dé a ese error. NB §7.3.

**22. ¿Qué es la prueba de McNemar y por qué la usaron?**
Compara dos clasificadores sobre las mismas filas usando solo los desacuerdos. Si fueran igual de buenos, cada desacuerdo caería de un lado o del otro con probabilidad 0,5. Usamos la versión exacta (binomial) porque los datos son pareados. NB §7.2.

**23. ¿Por qué dicen que empatan si la red tiene mejores métricas?**
Porque la diferencia sale de solo 46 desacuerdos (30 contra 16), y un reparto así aparece por azar alrededor de 5 veces de cada 100 (p = 0,054). Con 1 000 URLs no basta para afirmar que la red es mejor. NB §7.2 y §7.5.

**24. ¿En qué se diferencian, entonces?**
Casi todo es phishing fuera del hosting gratuito: la red detecta 19 casos que el RF deja pasar, y el RF solo 6 que pierde la red. En falsas alarmas quedan parejos (14 frente a 15). Coinciden en el 95,4 % de las URLs. NB §7.2 y §7.4.

**25. ¿Qué encontraron con el hosting compartido?**
En dominios de plataformas compartidas (`web.app`, `firebaseapp.com`…), los dos detectan el 100 % del phishing (164 de 164; con `hosting_gratuito = 1`, 131 de 131). Fuera de ellas, el recall cae a 0,40 en la red y 0,34 en el RF. NB §7.4.

**26. ¿La red aprendió lo mismo que el RF?**
En lo esencial, sí: coinciden en el 95,4 % de las URLs, la correlación de Spearman entre sus probabilidades es 0,80 y comparten el mismo punto débil. Hay 127 phishing que no detecta ninguno de los dos. NB §7.4.

### D. App

**27. ¿Qué pasa cuando el usuario presiona "Analizar enlace"?**
1. `features.py` normaliza el host y calcula las 13 variables.
2. El RF las pasa por su pipeline (RobustScaler + One-Hot) y da la clase.
3. La red las pasa por `preprocesador_red.joblib` (StandardScaler + One-Hot) y da p.
4. La app muestra las dos clases lado a lado, si coinciden y la probabilidad de la red.

Ver `app.py`, función `predecir`.

**28. ¿Qué probabilidad muestra la app?**
La de la clase que predice la red: p si p ≥ 0,5 (Phishing) y 1 − p si predice Legítima. Por eso wikipedia.org muestra 95,2 %: p = 0,048 de phishing. NB §9 (celda de casos).

**29. ¿Qué carga la app de `modelos/`?**
- `modelo_phishguard.pkl` (RF con su preprocesador).
- `modelo_red.keras` (la red).
- `preprocesador_red.joblib` (su escalador y one-hot).
- `codificador_clases.joblib` (0 = Legítima, 1 = Phishing).
- `metricas.json` (la tabla de la app).

Todo se carga una sola vez con `st.cache_resource`. NB §8.

**30. ¿Por qué hay que usar exactamente el mismo preprocesamiento?**
La red aprendió con datos escalados con la media y la desviación de train. Si la app escalara distinto, la red recibiría números que nunca vio y daría resultados sin sentido, sin mostrar error. NB §8 verifica que lo recargado da las mismas 1 000 predicciones.

### E. Decisiones

**31. ¿Por qué el Random Forest es el modelo tradicional?**
El enunciado pide el modelo que el grupo eligió en el RDA1, sin cambios. Lo elegimos por su precision (pocas falsas alarmas). En validación cruzada sobre train tiene 0,917 frente a 0,877 de la logística. NB §1 y §4.

**32. ¿Qué es la regla de empate de 0,01?**
Si dos redes difieren en menos de 0,01 de F1 de validación, gana la de menos parámetros. La validación tiene unos 294 phishing, y un acierto más o menos mueve el F1 cerca de 0,002: diferencias menores de 0,01 son ruido. Quedó escrita antes de entrenar. NB §6.1.

**33. ¿Por qué eligieron con F1 y no con accuracy o con `val_loss`?**
El F1 equilibra precision y recall de la clase que importa; con 37 % de phishing, la accuracy premia decir "legítima" de más. La `val_loss` mide probabilidades, no las decisiones con umbral 0,5 que ve el usuario (la usamos solo para elegir los epochs). NB §6.1.

**34. ¿Por qué descartaron `class_weight='balanced'` en la red?**
Desplaza el equilibrio entre precision y recall casi igual que mover el umbral, y el enunciado fija el umbral en 0,5. Además, cambia la escala de la pérdida, así que no se compara bien con los otros experimentos. NB §6.5 (decisión E4–E5).

**35. ¿Por qué no adoptaron Dropout (E4)?**
Retrasó el sobreajuste (mínimo en el epoch 37 en vez del 25), pero no bajó la pérdida mínima (0,3425 frente a 0,3410) y el F1 cayó 0,006. La regla pedía subir 0,01. Con una red pequeña detenida en el epoch correcto, no había sobreajuste que corregir. NB §6.5.

**36. ¿Por qué no adoptaron el recorte a ±5 (E5)?**
Bajó el F1 en 0,007 (ruido) y cambió 320 valores de train, no solo los de IP y punycode. Con 2 ejemplos de cada uno, la validación no puede medir si ayuda en esos casos. NB §6.5 y §9.

### F. Limitaciones

**37. ¿Por qué google.com sale como phishing en la red?**
Porque `n_marcas` cuenta *google* aunque sea el dominio oficial, y en la muestra casi ninguna legítima contiene marcas. Por eso un 1 en esa variable vale 9,1 tras escalar y pesa mucho. Pasa igual con amazon.com (0,62); paypal.com sale phishing en los dos modelos. NB §9.

**38. ¿Por qué la red da 100 % con una IP o con punycode?**
En train solo hay 2 dominios con IP y 2 con punycode. Al estandarizar, ese 1 se convierte en 44,7 y satura la sigmoid. El veredicto es razonable, pero esa certeza no está respaldada por datos. NB §5 y §9.

**39. ¿Qué limita usar solo el nombre del dominio?**
Un phishing con dominio propio y nombre corriente se parece a uno legítimo. En la muestra, 184 combinaciones de las 13 variables aparecen con las dos etiquetas (1 487 filas): ningún modelo puede separarlas. NB §9.

**40. ¿Qué mejorarían?**
Más ejemplos de dominios oficiales de marcas y de IP/punycode, variables de reputación o antigüedad del dominio, y elegir el umbral con validación para subir el recall. NB §9.

### G. Preguntas trampa o incómodas (respuesta honesta)

**T1. "¿Por qué la red no es claramente mejor si es más moderna?"**
Porque las dos ven las mismas 13 variables y el límite está ahí. Todas las redes probadas llegan a la misma pérdida mínima (≈ 0,341), sea cual sea su tamaño. La red gana algo en recall, pero sin significancia (p = 0,054). NB §6.4 y §7.5.

**T2. "En el RDA1 eligieron el RF mirando el test, ¿no es fuga?"**
Sí, es una debilidad del RDA1: su justificación citaba cifras de test. Lo revisamos: en validación cruzada sobre train, el RF también tiene más precision que la logística (0,917 frente a 0,877), así que la elección se sostiene sin el test. En este proyecto la red se eligió solo con validación. NB §4.

**T3. "La logística tiene más recall que los dos. ¿Por qué no es su modelo?"**
Es cierto: tiene recall 0,68, pero con 34 falsas alarmas, más del doble. El enunciado pide comparar con el modelo elegido en el RDA1, que es el RF. La logística queda como referencia en el notebook. NB §4 y §7.1.

**T4. "Con p = 0,054, casi es significativo. ¿Por qué no dicen que gana la red?"**
Porque fijamos 0,05 como límite, como es habitual, y no lo cruzó; cambiar el criterio después de ver el resultado sería hacer trampa. Lo honesto es decir "tendencia a favor de la red, sin significancia". NB §7.5.

**T5. "¿No es injusto que la red entrene con 3 200 filas y el RF con 4 000?"**
Sí, es una pequeña desventaja para la red, y la declaramos. No la reentrenamos con 4 000 porque entonces el modelo exportado sería otro y no tendríamos validación para comprobarlo. Aun así, la red quedó igual o algo mejor. NB §6.2 y §7.

**T6. "¿Por qué no llegan al 99 % como otros trabajos con este dataset?"**
Porque ese 99 % viene de columnas con fuga (`URLSimilarityIndex`, 99,68 % sola) y del formato `https://www.` de las legítimas. Nosotros solo usamos lo que la app puede calcular de una URL nueva. NB §2.3.

**T7. "La red da 100 % de phishing con una IP. ¿Confían en eso?"**
No en el número: el veredicto es razonable, pero el 100 % sale de la saturación por un valor de 44,7, con solo 2 ejemplos en train. Lo documentamos como limitación en lugar de esconderlo. NB §9.

**T8. "¿La validación de la red está 'contaminada' por el escalador?"**
Un poco: el StandardScaler vio las 800 filas de validación al ajustarse. Afecta solo a la media y la desviación, no a la etiqueta, y el test no participó. Ajustar con 3 200 filas habría sido más estricto. NB §5.

**T9. "Si los modelos no coinciden, ¿a cuál le hago caso?"**
A ninguno por separado: la app pide tratar el enlace como sospechoso. En test coinciden en el 95,4 % de las URLs. Cuando discrepan, suele ser un dominio con rasgos mixtos, como club42.nl. NB §7.4 y app.

---

## 4. Plan B y lista de comprobación

### Si falla la demo en vivo

1. **No improvisar arreglos delante del docente.** Decir: "Mostramos los mismos casos con capturas de la app y el notebook".
2. **Capturas actuales** en `docs/capturas_demo/`, en el orden del guion:
   - `1_legitima_wikipedia.png`
   - `2_phishing_tipico.png`
   - `3_hosting_compartido.png`
   - `4_desacuerdo_club42.png`
   - `5_limitacion_google.png`

   Las de `capturas/` son de la app del RDA1: **no usarlas**.
3. **Notebook abierto** (ya ejecutado, con salidas guardadas):
   - §7.1: tabla y matrices.
   - §7.2: McNemar.
   - §7.4: hosting compartido.
   - §9: celda con google.com, amazon.com, IP y punycode con los modelos exportados.
   - §6.6: curvas.
4. **`modelos/metricas.json`** abierto en un editor: es la fuente de la tabla de la app.
5. Si falla solo TensorFlow (por ejemplo, no carga la red), la app muestra un mensaje claro en lugar de una traza. Explicarlo y pasar a las capturas.

### Lista de comprobación del día

- [ ] Equipo cargado y conectado; proyector probado.
- [ ] Terminal en `phishguard/` con el entorno activado (`.venv\Scripts\Activate.ps1`).
- [ ] `streamlit run app.py` lanzado **10 minutos antes**; una URL analizada para que TensorFlow quede en caché; página recargada (F5).
- [ ] `python pruebas/prueba_app.py` ejecutado esa mañana: "TODAS LAS PRUEBAS PASARON".
- [ ] Notebook abierto en §7 (sin reejecutarlo en vivo: tarda unos 3 minutos).
- [ ] `modelos/metricas.json` abierto en un editor.
- [ ] `docs/capturas_demo/` abierta en una ventana aparte (plan B).
- [ ] `DEMO.md` y este archivo impresos o en el teléfono.
- [ ] URLs de la demo copiadas en un bloc de notas, para pegarlas sin errores de tipeo:
  - `https://www.wikipedia.org`
  - `http://secure-paypal-login-verify.com/account/update`
  - `https://secure-bancopichincha-login.web.app`
  - `club42.nl`
  - `https://www.google.com`
- [ ] Simulacro hecho: cada integrante respondió 10 preguntas de este banco de una parte que **no** presenta.
