# Guion de demo — PhishGuard (Proyecto 3: red neuronal frente a Random Forest)

Duración objetivo: **3 minutos** de demo en vivo, dentro de la presentación del grupo.

## Antes de empezar (5 minutos antes)

1. Abrir una terminal en la carpeta `phishguard/`, activar el entorno y lanzar la app:
   ```
   .venv\Scripts\Activate.ps1
   streamlit run app.py
   ```
   Se abre en `http://localhost:8501`. No necesita internet.
2. Analizar una URL cualquiera una vez: la primera carga de TensorFlow tarda unos segundos y después queda en caché.
3. Recargar la página (F5) para empezar desde la pantalla inicial.
4. Tener abierto el notebook `Proyecto3_Redes_Neuronales.ipynb` en la sección 7 por si preguntan por las cifras.

---

## Guion (3 minutos)

**Apertura (20 s)** — pantalla inicial.

> "PhishGuard estima si un enlace es phishing mirando solo su dominio, sin abrir la página. Ahora cada URL pasa a la vez por dos modelos: el **Random Forest** del RDA1 y una **red neuronal** en Keras. Cada uno con su propio preprocesamiento, cargado de la carpeta `modelos/`."

Señalar abajo la tabla **"Desempeño en el conjunto de prueba"**:

> "Estas métricas se leen de `metricas.json`, no están escritas a mano. La red es algo mejor en las cuatro, pero la prueba de McNemar da p = 0,054: **estadísticamente empatan**."

**1. Legítima — `wikipedia.org` (30 s).** Escribir `https://www.wikipedia.org` y presionar **Analizar enlace**.

> "La línea sale verde y la franja dice **'Los modelos coinciden: Legítima'**. La tarjeta de la red muestra **95,2 %**: es la probabilidad de la clase que predice. Como predice legítima, es 1 − p."

**2. Phishing típico (30 s).** Escribir `http://secure-paypal-login-verify.com/account/update`.

> "Las estaciones marcan la marca *paypal* y palabras de urgencia como *login*, *secure* y *verify*. Los dos modelos dicen **Phishing**; la red con 100 %. La app advierte que no se ingresen contraseñas."

**3. Hosting compartido (30 s).** Clic en el ejemplo `paypal-secure-login.firebaseapp.com/verify` (o escribir `https://secure-bancopichincha-login.web.app`).

> "*firebaseapp* y *web.app* son plataformas para publicar un sitio gratis en segundos. En el test, los dos modelos detectaron **el 100 %** del phishing alojado ahí. Fuera de esas plataformas detectan menos de la mitad: es nuestra principal limitación."

**4. Desacuerdo — `club42.nl` (40 s).** Escribir `club42.nl`.

> "Aquí la línea se vuelve ámbar: **'Los modelos no coinciden'**. El Random Forest dice **Phishing** y la red **Legítima** con 74,8 %. Es un dominio corto con dígitos, sin marcas ni hosting gratuito: rasgos mixtos. Los modelos coinciden en el 95 % de las URLs de prueba; cuando no, la app pide tratar el enlace como sospechoso."

**Cierre (30 s)** — limitación honesta:

> "Una limitación que conviene conocer: si escribimos `google.com`, la red dice **Phishing** (62,9 %) y el Random Forest, Legítima. La variable 'marca suplantada' cuenta *google* aunque sea el dominio oficial, y en los datos casi ninguna legítima tenía marcas. Por eso PhishGuard es un **primer filtro**, no una garantía."

(Solo mostrar `google.com` si queda tiempo; si no, mencionarlo.)

---

## Resultados ya probados (por si hay que improvisar)

| URL | Random Forest | Red | Prob. red (clase predicha) | ¿Coinciden? |
|---|---|---|---|---|
| `https://www.wikipedia.org` | Legítima | Legítima | 95,2 % | sí |
| `http://secure-paypal-login-verify.com/account/update` | Phishing | Phishing | 100 % | sí |
| `https://secure-bancopichincha-login.web.app` | Phishing | Phishing | 100 % | sí |
| `paypal-secure-login.firebaseapp.com/verify` | Phishing | Phishing | 100 % | sí |
| `club42.nl` | Phishing | Legítima | 74,8 % | **no** |
| `https://www.google.com` | Legítima | Phishing | 62,9 % | **no** |
| `http://192.168.10.5:8080/admin` | Phishing | Phishing | 100 % | sí |
| `hola mundo` | — | — | — | aviso: no se encontró un dominio |

Evitar como "ejemplo legítimo": `google.com`, `amazon.com`, `paypal.com`, `mail.google.com` (contienen marcas; ver notebook, sección 9).

## Preguntas probables durante la demo

**¿Por qué la red da 100 % con una IP?**
En train solo hay 2 dominios con IP. Al estandarizar, ese 1 se convierte en 44,7 y la sigmoid se satura. El veredicto es razonable, pero esa certeza no está respaldada por datos (notebook, sección 9).

**¿La app usa el mismo preprocesamiento que el notebook?**
Sí. Carga el pipeline del Random Forest (RobustScaler + One-Hot) y, para la red, el `preprocesador_red.joblib` guardado (StandardScaler + One-Hot ajustados con train). Las variables salen de `features.py`, el mismo archivo que usan los notebooks.

**¿Por qué no se muestra la probabilidad del Random Forest?**
El enunciado pide la clase de cada modelo y la probabilidad de la red. Mostrar solo una evita comparar dos probabilidades que se calculan de forma distinta (votos de árboles frente a salida sigmoid).

**¿Cuál es mejor?**
Empatan estadísticamente (McNemar p = 0,054). La red detecta algo más de phishing fuera del hosting gratuito con las mismas falsas alarmas, pero la diferencia no es significativa con 1 000 URLs.
