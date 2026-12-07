# PhishGuard

Aplicación web que estima si un enlace es **phishing** mirando solo su **dominio**, sin abrir la página. Cada URL se clasifica a la vez con dos modelos y se muestran lado a lado:

- **Modelo tradicional:** Random Forest del RDA1 (pipeline de scikit-learn con `RobustScaler` + One-Hot del TLD).
- **Red neuronal:** Keras, 192 entradas → 32 neuronas ReLU → 1 neurona sigmoid, con su propio preprocesador (`StandardScaler` + One-Hot del TLD). Umbral 0.5.

La app indica si los dos modelos **coinciden**, muestra la probabilidad de la red y la tabla de métricas de prueba de ambos, leída de `modelos/metricas.json`.

Proyecto 3 de Inteligencia Artificial (PUCE). Grupo: Wismar Benítez · James Arguello · Carlos Galarza.

## Estructura

```
phishguard/
├── app.py                              aplicación web (Streamlit)
├── features.py                         URL → 13 variables (lo usan la app y los notebooks)
├── Proyecto3_Redes_Neuronales.ipynb    notebook-manual: red, comparación y exportación
├── requirements.txt                    dependencias con versiones fijas
├── data/phishguard_muestra.csv         5 000 dominios (muestra del RDA1)
├── modelos/                            archivos que carga la app (ver abajo)
├── pruebas/prueba_app.py               prueba automática de la app, sin navegador
├── DEMO.md                             guion de la demo (3 minutos)
├── armar_entrega.ps1                   arma Entrega_Proyecto3.zip (ver docs/CONTENIDO_ENTREGA.md)
├── notebooks/                          notebooks del RDA1 (01 EDA, 02 modelado)
├── static/fonts/, .streamlit/          fuentes y tema visual
└── docs/                               auditoría (citada en el notebook) y documentos de trabajo
```

## Instalación (solo la primera vez)

Requiere **Python 3.13**. Abrir una terminal en la carpeta `phishguard/`:

```
python -m venv .venv
```

Activar el entorno. En Windows (PowerShell):

```
.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```
source .venv/bin/activate
```

Instalar las dependencias (descarga unos 600 MB por TensorFlow):

```
python -m pip install -r requirements.txt
```

En Windows con varias versiones de Python, crear el entorno con `py -3.13 -m venv .venv`. Si PowerShell no permite ejecutar `Activate.ps1`, se puede usar el entorno sin activarlo: `.venv\Scripts\python -m pip install -r requirements.txt` y `.venv\Scripts\python -m streamlit run app.py`.

## Ejecutar la app

Con el entorno activado:

```
streamlit run app.py
```

Se abre en el navegador: <http://localhost:8501>. La primera carga tarda unos segundos (TensorFlow); después queda en caché. La app baja al mínimo los mensajes de TensorFlow; en Linux pueden quedar una o dos líneas informativas ("Could not find cuda drivers…") que no son errores. Para cerrar: `Ctrl + C` en la terminal. La app funciona sin internet y se puede lanzar desde cualquier carpeta (`streamlit run ruta/a/app.py`).

## Archivos de `modelos/` que necesita la app

| Archivo | Contenido |
|---|---|
| `modelo_phishguard.pkl` | Random Forest con su preprocesador (pipeline) |
| `modelo_red.keras` | red neuronal entrenada |
| `preprocesador_red.joblib` | `StandardScaler` + One-Hot de la red, ajustados con train |
| `codificador_clases.joblib` | `LabelEncoder`: 0 = Legítima, 1 = Phishing |
| `metricas.json` | métricas de prueba de ambos modelos, McNemar y versiones |

`split_rda1.csv` y `predicciones_test.csv` no los usa la app: documentan la división train/test y las predicciones de prueba. Si falta un archivo, la app lo nombra y no se cae.

## Regenerar los modelos

Con el entorno activado, ejecutar el notebook completo desde la carpeta `phishguard/` (Restart & Run All), o:

```
python -m jupyter nbconvert --to notebook --execute --inplace Proyecto3_Redes_Neuronales.ipynb
```

Las secciones 7 y 8 escriben `modelos/` (unos 3 minutos en CPU). Con la semilla 42 se obtiene la misma red en un mismo equipo; en otra CPU pueden variar los últimos decimales. `modelo_phishguard.pkl` es el del RDA1 y el notebook solo lo verifica; lo genera `notebooks/02_Modelado_PhishGuard.ipynb`.

## Probar la app sin navegador

```
python pruebas/prueba_app.py
```

Analiza URLs legítimas, de phishing, en hosting compartido, con IP, con punycode, vacías e inválidas. Comprueba que no haya excepciones, que la tabla coincida con `metricas.json` y que un archivo faltante dé un mensaje claro.

## Armar el ZIP de entrega

En Windows, desde PowerShell:

```
powershell -ExecutionPolicy Bypass -File .\armar_entrega.ps1
```

Crea `Entrega_Proyecto3.zip` junto al script, con una carpeta `phishguard/` y solo los archivos listados en `docs/CONTENIDO_ENTREGA.md`. No incluye el informe del RDA1, cachés ni el entorno virtual.

## Limitaciones

Solo mira el dominio: es un primer filtro, no una garantía. En prueba, los dos modelos detectan el 100 % del phishing en plataformas de hosting gratuito, pero menos de la mitad fuera de ellas. Dominios que son la propia marca (por ejemplo `google.com` o `paypal.com`) pueden salir como phishing porque contienen una marca que se suele suplantar. Con una IP o punycode, la red da 100 % porque esas variables son muy raras en el entrenamiento. Detalle en la sección 9 del notebook.
