# Guion de demo — PhishGuard (Fase 3)

Duración objetivo: **7 minutos** (rango permitido: 5 a 10). Presenta: Carlos Galarza.

## Antes de empezar (5 minutos antes)

1. Abrir una terminal en la carpeta `phishguard` y ejecutar:
   ```
   py -m streamlit run app.py
   ```
   La app abre en `http://localhost:8501`. No necesita internet: las fuentes y el modelo están en la carpeta.
2. Analizar una URL cualquiera una vez para que el modelo quede cargado en memoria.
3. Recargar la página (F5) para empezar desde la pantalla inicial.
4. Tener a mano el informe en PDF (Figura 3 a 5) por si falla el proyector.

---

## 1. El problema (1 minuto)

> "El phishing es un sitio falso que imita a un banco, a PayPal o a un correo institucional para robar contraseñas. El enlace llega por correo, SMS o WhatsApp y la persona tiene segundos para decidir si hace clic.
>
> PhishGuard responde una pregunta concreta: **¿se puede estimar si un enlace es phishing mirando solo su dominio, sin abrir la página?** Analizar solo el texto del dominio es seguro, porque no se visita el sitio, y es instantáneo. Sirve como alerta temprana, no reemplaza a un antivirus."

## 2. El modelo (1,5 minutos)

> "Usamos el dataset PhiUSIIL, con 235 795 URLs. En la Fase 1 encontramos que las URLs legítimas del dataset siempre tienen la forma `https://www.dominio`, así que un modelo que viera la URL completa aprendería ese formato y no el phishing. Por eso trabajamos **solo con el dominio normalizado**: sin `http`, sin `www.` y sin ruta.
>
> De ese dominio salen **13 variables**: longitud, subdominios, dígitos, guiones, entropía, si usa hosting gratuito, palabras de urgencia como *login* o *verify*, marcas suplantadas y la terminación (TLD).
>
> En la Fase 2 se compararon Regresión Logística y **Random Forest** con validación cruzada estratificada de 5 particiones. El modelo final es un Random Forest guardado como un pipeline de scikit-learn: incluye el escalado y la codificación, así que la app le pasa las variables tal cual.
>
> Resultados en el conjunto de prueba: **accuracy 0.8390, recall 0.6208, F1 0.7480, ROC-AUC 0.8576**."

## 3. Demo en vivo (3 minutos)

Mostrar la pantalla inicial: el campo, el botón y la línea punteada "sin analizar".

**a) Phishing.** Clic en el ejemplo `paypal-secure-login.firebaseapp.com/verify`.

> "La app dibuja el dominio como una línea de metro. Cada parte entre puntos es una estación. La primera se marca en rojo porque contiene la marca *paypal* y las palabras *login*, *secure* y *pay*. La segunda porque *firebaseapp* es hosting gratuito. El veredicto es **phishing con 99,4 %** y aparece la advertencia de no ingresar contraseñas."

Abrir el desplegable **"Ver las 13 variables que recibe el modelo"**:

> "Estas son exactamente las 13 variables que recibe el Random Forest. Las estaciones marcadas son una ayuda visual: quien decide es el modelo con estas variables."

**b) Legítima.** Clic en el ejemplo `https://www.puce.edu.ec`.

> "Aquí la línea sale verde: **legítimo con 75,6 % de confianza**. La app siempre recuerda que es un primer filtro."

**c) Una URL escrita en vivo** (elegir una de estas, ya probadas):

| URL | Resultado del modelo |
|---|---|
| `http://secure-bancopichincha-login.web.app` | Phishing, 99,7 % |
| `http://192.168.10.5:8080/admin` | Phishing, 85,0 % (usa una IP) |
| `https://www.wikipedia.org` | Legítimo, 88,4 % de confianza |
| `https://github.com` | Legítimo, 73,3 % de confianza |

**d) Robustez (opcional).** Escribir `hola mundo` y presionar Analizar: la app avisa que no encontró un dominio y no se cae.

## 4. Limitaciones y mejoras (1 minuto)

> "Tres limitaciones honestas:
> 1. **Solo mira el dominio.** Una página de phishing alojada en un sitio legítimo comprometido no se detecta.
> 2. **Recall de 0.62.** De cada 100 sitios de phishing del conjunto de prueba, el modelo detecta unos 62 y **se le escapan unos 38**. Por eso es un primer filtro y no una garantía.
> 3. **Sesgo del dataset.** Sitios legítimos en hosting gratuito o con TLD poco comunes pueden dar falsas alarmas, y la confianza en sitios legítimos conocidos es moderada (por ejemplo 66 % en google.com).
>
> Mejoras posibles: reentrenar con datos más recientes, ajustar el umbral de decisión para subir el recall, y combinar el análisis del dominio con listas negras o reputación del dominio."

## 5. Preguntas probables del docente

**1. ¿Por qué Random Forest si la Regresión Logística tuvo mejor recall?**
Es cierto: la Regresión Logística tuvo recall 0.6805 y ROC-AUC 0.8743, contra 0.6208 y 0.8576 del Random Forest. El equipo eligió Random Forest por su **precisión de 0.9409**: cuando dice "phishing" casi siempre acierta, así que genera pocas falsas alarmas sobre sitios legítimos. Es un compromiso. Si la prioridad absoluta fuera no dejar pasar ningún phishing, la Regresión Logística o bajar el umbral del Random Forest serían opciones a evaluar.

**2. ¿Por qué no usan la URL completa ni el contenido de la página?**
Porque en el dataset todas las URLs legítimas tienen el mismo formato (`https://www.` sin ruta) y el modelo aprendería ese patrón en vez del phishing. Además, descargar el HTML de un sitio sospechoso sería inseguro y lento.

**3. ¿Cómo se asegura que la app calcule las variables igual que en el entrenamiento?**
La app usa el mismo archivo `features.py` que los notebooks, y el modelo es un pipeline que incluye el escalado y la codificación. La app no transforma nada a mano: arma un DataFrame con las columnas en el orden de `COLUMNAS_MODELO` y llama a `predict_proba`.

**4. ¿Qué pasa si llega un TLD que el modelo nunca vio?**
El One-Hot del TLD usa `handle_unknown="ignore"`: un TLD nuevo se codifica como ceros y la predicción sigue funcionando con las demás variables.

**5. ¿Qué significa el porcentaje que muestra la app?**
Es la probabilidad que estima el Random Forest. Cada uno de los 150 árboles da su propia probabilidad (la proporción ponderada de cada clase en la hoja donde cae el dominio) y el bosque **promedia** esas 150 probabilidades. No es la proporción de árboles que votan por cada clase: para `puce.edu.ec` la probabilidad de phishing es 24,4 %, pero solo el 5,3 % de los árboles vota phishing. Si dice phishing, se muestra la probabilidad de phishing. Si dice legítimo, se muestra la confianza de legitimidad. No es una certeza: es una estimación con el desempeño reportado en el informe.

---

## Si algo falla

- **La app no abre:** revisar que la terminal esté en la carpeta `phishguard` y volver a ejecutar `py -m streamlit run app.py`.
- **"No module named streamlit":** ejecutar `py -m pip install -r requirements.txt` (requiere Python 3.11 o superior).
- **Sin proyector o sin tiempo:** mostrar las Figuras 3, 4 y 5 del informe en PDF.
