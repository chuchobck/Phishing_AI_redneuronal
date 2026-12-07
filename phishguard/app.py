"""
app.py — Aplicación web de PhishGuard (Proyecto 3).

Recibe una URL, calcula sus 13 variables con features.py (el mismo módulo usado
en el entrenamiento) y la clasifica a la vez con los dos modelos exportados en
modelos/:

- Modelo tradicional: el Random Forest del RDA1. Es un pipeline de scikit-learn
  que incluye su propio preprocesamiento (RobustScaler + One-Hot del TLD).
- Red neuronal (Keras): pasa antes por su preprocesador guardado
  (StandardScaler + One-Hot del TLD). Umbral 0.5.

La app no reentrena ni transforma nada a mano: carga los archivos exportados
por Proyecto3_Redes_Neuronales.ipynb y muestra los dos resultados lado a lado,
si coinciden y las métricas de prueba leídas de modelos/metricas.json.

Diseño: el dominio se dibuja como una línea de metro. Cada parte separada por
puntos es una estación, las que tienen rasgos típicos de phishing se encienden
y el veredicto de los dos modelos es la estación terminal.

Ejecutar con:  streamlit run app.py
"""

import html
import json
import logging
import os
from pathlib import Path
from urllib.parse import quote

# Deben fijarse ANTES de importar TensorFlow/Keras (funciona igual en Windows y Linux):
# - TF_CPP_MIN_LOG_LEVEL=3: solo errores graves del código C++ de TensorFlow.
# - TF_ENABLE_ONEDNN_OPTS=0: desactiva las optimizaciones oneDNN y su aviso al arrancar.
#   Puede cambiar la probabilidad de la red en la 7.ª cifra decimal, nunca la clase
#   (comprobado con las 1 000 filas de test: misma predicción en todas).
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import joblib
import pandas as pd
import streamlit as st

import features  # Normalización del host y extracción de las 13 variables

# Única carpeta de modelos, relativa a este archivo (funciona desde cualquier directorio)
DIR_MODELOS = Path(__file__).parent / "modelos"
ARCHIVOS = {
    "rf": "modelo_phishguard.pkl",           # pipeline: RobustScaler + One-Hot + Random Forest
    "red": "modelo_red.keras",               # red neuronal E1
    "prep_red": "preprocesador_red.joblib",  # StandardScaler + One-Hot de la red
    "clases": "codificador_clases.joblib",   # LabelEncoder: 0 = Legítima, 1 = Phishing
    "metricas": "metricas.json",             # métricas de prueba de los dos modelos
}
UMBRAL = 0.5  # la red predice Phishing si p >= 0.5

# Ejemplos para la prueba rápida y la sustentación
EJEMPLO_PHISHING = "paypal-secure-login.firebaseapp.com/verify"
EJEMPLO_LEGITIMA = "https://www.puce.edu.ec"

# Máximo de estaciones visibles antes de agrupar las intermedias
MAX_ESTACIONES = 6

# Nombres legibles de las 13 variables, en el orden de COLUMNAS_MODELO
NOMBRES_VARIABLES = {
    "host_len": "Longitud del dominio (caracteres)",
    "n_subdominios": "Niveles de subdominio",
    "n_digitos": "Cantidad de dígitos",
    "ratio_digitos": "Proporción de dígitos",
    "n_guiones": "Cantidad de guiones",
    "long_max_etiqueta": "Parte más larga entre puntos",
    "entropia": "Aleatoriedad de los caracteres (entropía, bits)",
    "es_ip": "Es una dirección IP",
    "punycode": "Usa punycode (xn--)",
    "n_palabras_sospechosas": "Palabras de urgencia o acceso",
    "n_marcas": "Marcas que suelen suplantarse",
    "hosting_gratuito": "Alojado en hosting gratuito",
    "tld": "Terminación del dominio (TLD)",
}
VARIABLES_SI_NO = {"es_ip", "punycode", "hosting_gratuito"}

st.set_page_config(
    page_title="PhishGuard — Detección de Phishing",
    page_icon="🛡️",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Estilos: mapa de metro nocturno (los colores base viven en .streamlit/config.toml)
# ---------------------------------------------------------------------------
ESTILOS = """
<style>
:root{
  --pg-fondo:#0B1230; --pg-panel:#131C42; --pg-apagado:#3A4470;
  --pg-hilo:rgba(242,239,230,.6);
  --pg-tinta:#F2EFE6; --pg-tenue:#A9B0CC;
  --pg-escarlata:#E21D2D; --pg-escarlata-texto:#FF8A80;
  --pg-verde:#22B14C; --pg-verde-bloque:#17803A; --pg-verde-texto:#6EE08F;
  --pg-ambar:#FFC20E; --pg-cobalto:#1E5BFF;
  --pg-cond:'Barlow Condensed','Arial Narrow',sans-serif;
  --pg-icono-alerta:url("data:image/svg+xml,__ICONO_ALERTA__");
  --pg-icono-info:url("data:image/svg+xml,__ICONO_INFO__");
}
::selection{background:var(--pg-cobalto);color:#fff}
html{scrollbar-color:var(--pg-apagado) var(--pg-fondo)}
input{caret-color:var(--pg-cobalto)}
:focus-visible{outline:2px solid var(--pg-cobalto)!important;outline-offset:2px}

header[data-testid="stHeader"]{display:none}
[data-testid="stMainBlockContainer"]{max-width:1240px;padding:28px 40px 48px}
[data-testid="InputInstructions"]{display:none}

/* Controles nativos con voz de señalética: filetes de porcelana y foco cobalto */
[data-testid="stTextInput"] input{font-size:18px;height:54px;padding:0 18px}
[data-testid="stTextInputRootElement"]{border-color:var(--pg-hilo)}
[data-testid="stTextInputRootElement"]:focus-within{border-color:var(--pg-cobalto)!important}
[data-testid="stTextInput"] label p{font-family:var(--pg-cond);font-weight:700;font-size:15px;
  letter-spacing:.12em;text-transform:uppercase;color:var(--pg-tenue)}
[data-testid="stFormSubmitButton"] button{height:54px}
[data-testid="stFormSubmitButton"] button > div{flex-direction:row-reverse;gap:10px}
[data-testid="stFormSubmitButton"] button p{font-family:var(--pg-cond);font-weight:700;font-size:19px;
  letter-spacing:.1em;text-transform:uppercase}
.stButton button{min-height:44px;background:transparent;border-color:var(--pg-hilo)}
.stButton button > div{justify-content:flex-start;width:100%}
.stButton button p{font-size:16px}
[data-testid="stExpander"] details{border-color:var(--pg-hilo)}
[data-testid="stExpander"] summary p{font-family:var(--pg-cond);font-weight:700;font-size:17px;
  letter-spacing:.1em;text-transform:uppercase}

/* Cabecera */
.pg-cab{display:flex;align-items:center;gap:16px;padding-bottom:22px;margin-bottom:6px;
  border-bottom:1px solid var(--pg-hilo)}
.pg-marca{position:relative;width:34px;height:34px;flex:none}
.pg-marca::before{content:"";position:absolute;left:-6px;right:-6px;top:14px;height:6px;
  border-radius:3px;background:var(--pg-escarlata)}
.pg-marca::after{content:"";position:absolute;inset:0;border-radius:50%;
  border:6px solid var(--pg-tinta);background:var(--pg-fondo)}
.pg-app{font-family:var(--pg-cond);font-weight:800;font-size:34px;letter-spacing:.06em;line-height:1}
.pg-promesa{margin-left:auto;text-align:right;color:var(--pg-tenue);font-size:16px;line-height:1.4;white-space:nowrap}

.pg-etiqueta{font-family:var(--pg-cond);font-weight:700;font-size:15px;letter-spacing:.12em;
  text-transform:uppercase;color:var(--pg-tenue);margin:4px 0 0}

/* Encabezado del recorrido */
.pg-titulo{display:flex;align-items:baseline;gap:18px;flex-wrap:wrap;margin:18px 0 4px}
.pg-titulo h2{font-family:var(--pg-cond);font-weight:700;font-size:28px;letter-spacing:.08em;
  text-transform:uppercase;margin:0;padding:0;color:var(--pg-tinta)}
.pg-titulo code{background:none;color:var(--pg-tinta);font-family:inherit;font-size:20px;padding:0;
  word-break:break-all}

/* Línea de metro */
.pg-ruta{display:grid;grid-template-columns:minmax(0,1fr) 300px;align-items:stretch;
  --linea:var(--pg-escarlata);--bloque:var(--pg-escarlata)}
.pg-ruta.pg-legitima{--linea:var(--pg-verde);--bloque:var(--pg-verde-bloque)}
.pg-ruta.pg-vacia{--linea:var(--pg-apagado)}
.pg-linea{position:relative;min-height:270px}
.pg-via{position:absolute;left:0;right:0;top:108px;height:12px;border-radius:6px 0 0 6px;
  background:var(--linea);animation:pg-trazar .9s cubic-bezier(.16,1,.3,1) both}
.pg-vacia .pg-via{background:repeating-linear-gradient(90deg,var(--pg-apagado) 0 22px,transparent 22px 34px);animation:none}
.pg-estaciones{position:relative;display:flex;justify-content:space-around;list-style:none;
  margin:0;padding:0 12px}
.pg-est{display:grid;grid-template-areas:"nombre" "punto" "rasgos";grid-template-rows:96px 36px auto;
  justify-items:center;text-align:center;flex:1 1 0;min-width:0;padding:0 6px;margin:0;
  animation:pg-aparecer .5s cubic-bezier(.16,1,.3,1) both;animation-delay:calc(.25s + var(--i) * .12s)}
.pg-nombre{grid-area:nombre;align-self:end;margin-bottom:12px;font-size:20px;font-weight:600;
  max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pg-punto{grid-area:punto;width:36px;height:36px;border-radius:50%;background:var(--pg-fondo);
  border:8px solid var(--pg-tinta);box-sizing:border-box}
.pg-rasgos{grid-area:rasgos;display:flex;flex-direction:column;gap:4px;margin-top:14px;
  font-family:var(--pg-cond);font-weight:600;font-size:15px;letter-spacing:.08em;text-transform:uppercase;
  color:var(--pg-tenue);line-height:1.25}
.pg-rasgos .r-alerta{color:var(--pg-escarlata-texto)}
.pg-rasgos .r-atencion{color:var(--pg-ambar)}
.pg-alerta .pg-punto{border-color:var(--pg-escarlata);background:var(--pg-tinta)}
.pg-atencion .pg-punto{border-color:var(--pg-ambar)}
.pg-agrupada .pg-punto{border-style:double;border-width:10px}
.pg-vacia .pg-punto{border-color:var(--pg-apagado)}
.pg-vacia .pg-nombre,.pg-vacia .pg-rasgos{color:var(--pg-tenue)}

/* Estación terminal: el veredicto */
.pg-terminal{border-radius:10px;background:var(--bloque);color:#fff;padding:26px 28px;
  display:flex;flex-direction:column;justify-content:center;
  animation:pg-aparecer .6s cubic-bezier(.16,1,.3,1) both;animation-delay:.7s}
.pg-veredicto{font-family:var(--pg-cond);font-weight:800;font-size:40px;letter-spacing:.04em;line-height:1}
.pg-cifra{font-family:var(--pg-cond);font-weight:800;font-size:96px;line-height:.9;margin-top:14px;
  font-variant-numeric:tabular-nums}
.pg-cifra small{font-size:44px;margin-left:4px}
.pg-etq{margin-top:10px;font-size:16px;line-height:1.35}
.pg-vacia .pg-terminal{background:transparent;border:2px dashed var(--pg-apagado);color:var(--pg-tenue);animation:none}
.pg-vacia .pg-veredicto{font-size:30px}

/* Pie del resultado: un filete de porcelana y avisos sin caja */
.pg-pie{border-top:1px solid var(--pg-hilo);margin-top:22px;padding-top:16px;display:flex;
  flex-direction:column;gap:10px}
.pg-aviso{display:flex;gap:12px;align-items:flex-start;font-size:17px;line-height:1.45}
.pg-aviso::before{content:"";flex:none;width:22px;height:22px;margin-top:1px;background:currentColor;
  -webkit-mask:var(--pg-icono-alerta) center/contain no-repeat;mask:var(--pg-icono-alerta) center/contain no-repeat}
.pg-aviso.pg-peligro{color:var(--pg-escarlata-texto);font-weight:600}
.pg-aviso.pg-precaucion{color:var(--pg-ambar);font-weight:600}
.pg-aviso.pg-nota{color:var(--pg-tenue);font-size:15px}
.pg-aviso.pg-nota::before{width:20px;height:20px;-webkit-mask-image:var(--pg-icono-info);mask-image:var(--pg-icono-info)}

/* Tabla de variables */
.pg-tabla{width:100%;border-collapse:collapse;font-size:16px;font-variant-numeric:tabular-nums}
.pg-tabla th{font-family:var(--pg-cond);font-weight:700;letter-spacing:.1em;text-transform:uppercase;
  font-size:14px;color:var(--pg-tenue);text-align:left;padding:8px 10px;border-bottom:1px solid var(--pg-hilo)}
.pg-tabla td{padding:8px 10px;border-bottom:1px solid var(--pg-apagado)}
.pg-tabla td:nth-child(2){color:var(--pg-tenue);font-size:14px}
.pg-tabla td:last-child,.pg-tabla th:last-child{text-align:right;font-weight:600}

/* Los dos modelos no coinciden: línea y terminal en ámbar */
.pg-ruta.pg-dividida{--linea:var(--pg-ambar);--bloque:var(--pg-ambar)}
.pg-dividida .pg-terminal{color:var(--pg-fondo)}

/* Coincidencia y tarjetas de los dos modelos */
.pg-acuerdo{display:flex;align-items:center;gap:12px;margin-top:24px;padding:12px 18px;border-radius:10px;
  font-family:var(--pg-cond);font-weight:700;font-size:20px;letter-spacing:.08em;text-transform:uppercase}
.pg-acuerdo::before{content:"";flex:none;width:14px;height:14px;border-radius:50%;background:currentColor}
.pg-acuerdo.pg-si{color:var(--pg-tinta);border:1px solid var(--pg-hilo)}
.pg-acuerdo.pg-si.pg-c-phishing::before{background:var(--pg-escarlata)}
.pg-acuerdo.pg-si.pg-c-legitima::before{background:var(--pg-verde)}
.pg-acuerdo.pg-no{color:var(--pg-ambar);border:1px solid var(--pg-ambar);background:rgba(255,194,14,.10)}
.pg-modelos{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:16px}
.pg-modelo{border:1px solid var(--pg-hilo);border-top:8px solid var(--tono);border-radius:10px;
  padding:18px 24px 20px;display:flex;flex-direction:column}
.pg-modelo.pg-c-phishing{--tono:var(--pg-escarlata);--tono-texto:var(--pg-escarlata-texto)}
.pg-modelo.pg-c-legitima{--tono:var(--pg-verde);--tono-texto:var(--pg-verde-texto)}
.pg-modelo-tipo{font-family:var(--pg-cond);font-weight:700;font-size:15px;letter-spacing:.12em;
  text-transform:uppercase;color:var(--pg-tenue)}
.pg-modelo-nombre{font-size:20px;font-weight:600;margin-top:2px}
.pg-modelo-clase{font-family:var(--pg-cond);font-weight:800;font-size:44px;letter-spacing:.04em;
  line-height:1;margin-top:14px;color:var(--tono-texto)}
.pg-modelo-prob{font-family:var(--pg-cond);font-weight:800;font-size:56px;line-height:1;margin-top:12px;
  font-variant-numeric:tabular-nums}
.pg-modelo-prob small{font-size:28px;margin-left:3px}
.pg-modelo-detalle{margin-top:auto;padding-top:14px;color:var(--pg-tenue);font-size:15px;line-height:1.4}

/* Métricas de prueba */
.pg-metricas td:nth-child(2){color:var(--pg-tinta);font-size:16px}
.pg-metricas td:not(:first-child),.pg-metricas th:not(:first-child){text-align:right;font-weight:600}
.pg-fuente{color:var(--pg-tenue);font-size:15px;line-height:1.45;margin:10px 0 0}

@keyframes pg-trazar{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes pg-aparecer{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.pg-via,.pg-est,.pg-terminal{animation:none}}

/* Móvil: la línea pasa a ser vertical y el veredicto va primero */
@media (max-width:760px){
  [data-testid="stMainBlockContainer"]{padding:20px 16px 40px}
  .pg-cab{flex-wrap:wrap}
  .pg-promesa{margin-left:0;text-align:left;white-space:normal;font-size:15px}
  .pg-ruta{grid-template-columns:1fr;gap:20px}
  .pg-terminal{order:-1}
  .pg-linea{min-height:0}
  .pg-via{left:12px;right:auto;top:8px;bottom:8px;width:12px;height:auto;border-radius:6px}
  .pg-vacia .pg-via{background:repeating-linear-gradient(180deg,var(--pg-apagado) 0 22px,transparent 22px 34px)}
  .pg-estaciones{flex-direction:column;gap:26px;padding:8px 0}
  .pg-est{grid-template-areas:"punto nombre" "punto rasgos";grid-template-columns:36px 1fr;
    grid-template-rows:auto auto;justify-items:start;text-align:left;column-gap:16px}
  .pg-nombre{align-self:center;margin:0;white-space:normal;word-break:break-all}
  .pg-punto{align-self:start}
  .pg-rasgos{margin-top:4px}
  .pg-cifra{font-size:80px}
  .pg-modelos{grid-template-columns:1fr}
}
</style>
"""

# Íconos de los avisos como SVG codificado: st.html descarta un <style> que contenga "<svg"
_SVG_ALERTA = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
    "stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'>"
    "<path d='M12 3 2 20h20L12 3z'/><path d='M12 10v4'/><path d='M12 17h.01'/></svg>"
)
_SVG_INFO = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
    "stroke-width='2.2' stroke-linecap='round'>"
    "<circle cx='12' cy='12' r='9'/><path d='M12 11v5'/><path d='M12 8h.01'/></svg>"
)
ESTILOS = ESTILOS.replace("__ICONO_ALERTA__", quote(_SVG_ALERTA)).replace(
    "__ICONO_INFO__", quote(_SVG_INFO)
)


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------
class ArchivosFaltantes(Exception):
    """Falta algún archivo exportado en modelos/."""


def silenciar_logs_tensorflow():
    """Baja a ERROR los registros de Python de TensorFlow y absl (avisos de deprecación, GPU…).

    Usa solo el módulo logging: no toca stderr, así que no interfiere con la terminal
    ni con los manejadores de logging de Streamlit en Windows.
    """
    logging.getLogger("tensorflow").setLevel(logging.ERROR)
    try:
        import absl.logging  # absl-py se instala con TensorFlow

        absl.logging.set_verbosity(absl.logging.ERROR)
    except ImportError:
        pass


@st.cache_resource(show_spinner="Cargando los modelos (la primera vez tarda unos segundos)…")
def cargar_modelos() -> dict:
    """Carga una sola vez (caché entre interacciones) todo lo exportado en modelos/."""
    faltan = [nombre for nombre in ARCHIVOS.values() if not (DIR_MODELOS / nombre).exists()]
    if faltan:
        raise ArchivosFaltantes(faltan)

    silenciar_logs_tensorflow()
    import keras  # importación diferida: TensorFlow tarda en cargar

    silenciar_logs_tensorflow()  # TensorFlow puede reajustar sus niveles al importarse
    red = keras.models.load_model(DIR_MODELOS / ARCHIVOS["red"], compile=False)

    with open(DIR_MODELOS / ARCHIVOS["metricas"], encoding="utf-8") as archivo:
        metricas = json.load(archivo)

    return {
        "rf": joblib.load(DIR_MODELOS / ARCHIVOS["rf"]),
        "red": red,
        "prep_red": joblib.load(DIR_MODELOS / ARCHIVOS["prep_red"]),
        "clases": joblib.load(DIR_MODELOS / ARCHIVOS["clases"]),
        "metricas": metricas,
    }


def predecir(modelos: dict, df_input: pd.DataFrame) -> dict:
    """Clasifica una fila con los dos modelos, cada uno con su propio preprocesamiento."""
    clases = modelos["clases"]

    # Modelo tradicional: el pipeline aplica RobustScaler + One-Hot y luego el Random Forest
    pred_rf = int(modelos["rf"].predict(df_input)[0])

    # Red neuronal: StandardScaler + One-Hot guardados, luego la red (salida sigmoid = p de phishing)
    x_red = modelos["prep_red"].transform(df_input).astype("float32")
    p_phishing = float(modelos["red"].predict(x_red, verbose=0)[0, 0])
    pred_red = int(p_phishing >= UMBRAL)

    return {
        "rf": {"pred": pred_rf, "clase": str(clases.inverse_transform([pred_rf])[0])},
        "red": {
            "pred": pred_red,
            "clase": str(clases.inverse_transform([pred_red])[0]),
            "p_phishing": p_phishing,
            # Probabilidad de la clase predicha: p si predice Phishing, 1 − p si predice Legítima
            "prob_clase": p_phishing if pred_red == 1 else 1 - p_phishing,
        },
    }


# ---------------------------------------------------------------------------
# Presentación (no afecta a la predicción)
# ---------------------------------------------------------------------------
def calcular_estaciones(host: str, v: dict) -> list[dict]:
    """Divide el dominio en estaciones y marca los rasgos típicos de phishing.

    Usa las mismas listas de features.py. Es una ayuda visual: no es la
    explicación interna del Random Forest, que decide con las 13 variables.
    """
    # Cada rasgo es (texto, tono): "alerta" en escarlata, "atencion" en ámbar
    if v["es_ip"]:
        return [{"nombre": host, "tono": "alerta", "rasgos": [("dirección IP", "alerta")]}]

    partes = host.split(".")
    tramos, pos = [], 0
    for parte in partes:
        tramos.append((pos, pos + len(parte)))
        pos += len(parte) + 1

    estaciones = [{"nombre": p, "tono": "normal", "rasgos": []} for p in partes]

    def marcar(i, tono, rasgo):
        est = estaciones[i]
        if rasgo not in (texto for texto, _ in est["rasgos"]):
            est["rasgos"].append((rasgo, tono))
        if tono == "alerta" or est["tono"] == "normal":
            est["tono"] = tono

    # El hosting gratuito puede abarcar varias partes (p. ej. "web.app")
    for plataforma in features.HOSTING_GRATUITO:
        inicio = host.find(plataforma)
        if inicio >= 0:
            fin = inicio + len(plataforma)
            for i, (a, b) in enumerate(tramos):
                if a < fin and inicio < b:
                    marcar(i, "alerta", "hosting gratuito")

    for i, parte in enumerate(partes):
        marcas = [m for m in features.MARCAS_SUPLANTADAS if m in parte]
        if marcas:
            marcar(i, "alerta", "marca: " + ", ".join(marcas))
        palabras = [p for p in features.PALABRAS_SOSPECHOSAS if p in parte]
        if palabras:
            marcar(i, "alerta", "urgencia: " + ", ".join(palabras))
        if parte.startswith("xn--"):
            marcar(i, "alerta", "punycode")
        guiones = parte.count("-")
        if guiones >= 2:
            marcar(i, "atencion", f"{guiones} guiones")
        digitos = sum(c.isdigit() for c in parte)
        if digitos >= 3:
            marcar(i, "atencion", f"{digitos} dígitos")

    if len(partes) > 1 and not estaciones[-1]["rasgos"]:
        estaciones[-1]["rasgos"].append(("terminación", "normal"))

    # Dominios con muchos subdominios: agrupar las estaciones intermedias
    if len(estaciones) > MAX_ESTACIONES:
        ocultas = estaciones[2:-3]
        tono = "normal"
        if any(e["tono"] == "alerta" for e in ocultas):
            tono = "alerta"
        elif any(e["tono"] == "atencion" for e in ocultas):
            tono = "atencion"
        # Solo el tipo de rasgo ("marca", "urgencia"…) para no saturar la estación
        tipos = {}
        for e in ocultas:
            for texto, tono_rasgo in e["rasgos"]:
                tipo = texto.split(":")[0]
                if tipos.get(tipo) != "alerta":
                    tipos[tipo] = tono_rasgo
        grupo = {
            "nombre": f"+{len(ocultas)} partes",
            "tono": tono,
            "rasgos": sorted(tipos.items()),
            "agrupada": True,
        }
        estaciones = estaciones[:2] + [grupo] + estaciones[-3:]
    return estaciones


def html_estaciones(estaciones: list[dict]) -> str:
    filas = []
    for i, est in enumerate(estaciones):
        clases = f"pg-est pg-{est['tono']}" + (" pg-agrupada" if est.get("agrupada") else "")
        nombre = html.escape(est["nombre"])
        rasgos = "".join(
            f'<span class="r-{tono}">{html.escape(texto)}</span>' for texto, tono in est["rasgos"]
        )
        filas.append(
            f'<li class="{clases}" style="--i:{i}">'
            f'<span class="pg-nombre" title="{nombre}">{nombre}</span>'
            f'<span class="pg-punto"></span>'
            f'<span class="pg-rasgos">{rasgos}</span></li>'
        )
    return f'<ol class="pg-estaciones">{"".join(filas)}</ol>'


def formato_porcentaje(p: float) -> str:
    if p >= 0.9995:  # "100,0" no cabe en la terminal y aporta un decimal falso
        return "100"
    return f"{p * 100:.1f}".replace(".", ",")


def mostrar_ruta(host: str, v: dict, resultado: dict):
    """Dibuja el dominio como línea de metro; la terminal resume a los dos modelos."""
    pred_rf, pred_red = resultado["rf"]["pred"], resultado["red"]["pred"]
    if pred_rf != pred_red:
        clase, veredicto = "pg-dividida", "SIN ACUERDO"
        etiqueta = "Un modelo indica phishing y el otro, legítima. Trate el enlace como sospechoso."
    elif pred_rf == 1:
        clase, veredicto = "pg-phishing", "PHISHING"
        etiqueta = "Los dos modelos coinciden."
    else:
        clase, veredicto = "pg-legitima", "LEGÍTIMA"
        etiqueta = "Los dos modelos coinciden."

    st.html(
        f'<div class="pg-titulo"><h2>Recorrido del dominio</h2><code>{html.escape(host)}</code></div>'
        f'<div class="pg-ruta {clase}" role="img" aria-label="Resultado: {veredicto}. {etiqueta}">'
        f'<div class="pg-linea"><div class="pg-via"></div>{html_estaciones(calcular_estaciones(host, v))}</div>'
        f'<div class="pg-terminal"><span class="pg-veredicto">{veredicto}</span>'
        f'<span class="pg-etq">{etiqueta}</span></div></div>'
    )


def mostrar_modelos(resultado: dict):
    """Resultados lado a lado: si coinciden y la clase de cada modelo."""
    rf, red = resultado["rf"], resultado["red"]
    coinciden = rf["pred"] == red["pred"]

    def tono(pred):
        return "pg-c-phishing" if pred == 1 else "pg-c-legitima"

    if coinciden:
        acuerdo = (f'<div class="pg-acuerdo pg-si {tono(rf["pred"])}" data-coinciden="si">'
                   f'Los modelos coinciden: {html.escape(rf["clase"])}</div>')
    else:
        acuerdo = '<div class="pg-acuerdo pg-no" data-coinciden="no">Los modelos no coinciden</div>'
    prob = formato_porcentaje(red["prob_clase"])
    st.html(
        f"{acuerdo}"
        '<div class="pg-modelos">'
        f'<section class="pg-modelo {tono(rf["pred"])}" data-modelo="rf" data-clase="{html.escape(rf["clase"])}">'
        '<span class="pg-modelo-tipo">Modelo tradicional</span>'
        '<span class="pg-modelo-nombre">Random Forest</span>'
        f'<span class="pg-modelo-clase">{html.escape(rf["clase"].upper())}</span>'
        '<span class="pg-modelo-detalle">Preprocesamiento propio dentro del pipeline: '
        "RobustScaler + One-Hot del TLD.</span></section>"
        f'<section class="pg-modelo {tono(red["pred"])}" data-modelo="red" data-clase="{html.escape(red["clase"])}" '
        f'data-prob="{red["prob_clase"]:.6f}">'
        '<span class="pg-modelo-tipo">Red neuronal</span>'
        '<span class="pg-modelo-nombre">Keras · 32 neuronas ReLU + salida sigmoid</span>'
        f'<span class="pg-modelo-clase">{html.escape(red["clase"].upper())}</span>'
        f'<span class="pg-modelo-prob">{prob}<small>%</small></span>'
        f'<span class="pg-modelo-detalle">Probabilidad de que el enlace sea «{html.escape(red["clase"])}» '
        f"(umbral {str(UMBRAL).replace('.', ',')}). Preprocesamiento propio: StandardScaler + One-Hot del TLD.</span>"
        "</section></div>"
    )


def mostrar_metricas(metricas: dict):
    """Tabla de métricas de prueba de los dos modelos, leída de modelos/metricas.json."""
    filas_metricas = [("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"), ("f1", "F1")]
    try:
        rf, red = metricas["random_forest"]["test"], metricas["red_neuronal"]["test"]
        filas = "".join(
            f'<tr><td>{nombre}</td>'
            f'<td data-modelo="rf" data-metrica="{clave}">{rf[clave]:.4f}</td>'
            f'<td data-modelo="red" data-metrica="{clave}">{red[clave]:.4f}</td></tr>'
            for clave, nombre in filas_metricas
        ).replace(".", ",")
        n_test = metricas["datos"]["filas_test"]
        p_valor = metricas["mcnemar"]["p_valor"]
    except (KeyError, TypeError, ValueError):
        avisos(("El archivo <b>modelos/metricas.json</b> no tiene el formato esperado. "
                "Vuelva a generarlo con el notebook.", "precaucion"))
        return

    if p_valor < 0.05:
        lectura = "la diferencia entre los dos modelos es estadísticamente significativa"
    else:
        lectura = "la diferencia entre los dos modelos no es estadísticamente significativa: empatan"
    n_test_texto = f"{n_test:,}".replace(",", " ")      # 1 000
    p_texto = f"{p_valor:.3f}".replace(".", ",")         # 0,054
    fuente = (
        f"Medidas en {n_test_texto} dominios de prueba que ningún modelo vio al entrenar (umbral 0,5). "
        f"Prueba de McNemar: p = {p_texto}, {lectura}. Fuente: modelos/metricas.json."
    )
    st.html(
        '<div class="pg-titulo"><h2>Desempeño en el conjunto de prueba</h2></div>'
        '<table class="pg-tabla pg-metricas"><thead><tr><th>Métrica (clase phishing)</th>'
        "<th>Random Forest</th><th>Red neuronal</th></tr></thead>"
        f'<tbody>{filas}</tbody></table><p class="pg-fuente">{fuente}</p>'
    )


def mostrar_ruta_vacia():
    """Estado inicial: una línea sin trazar a la espera de un enlace."""
    estaciones = [
        {"nombre": "subdominio", "tono": "normal", "rasgos": []},
        {"nombre": "dominio", "tono": "normal", "rasgos": []},
        {"nombre": "terminación", "tono": "normal", "rasgos": []},
    ]
    st.html(
        '<div class="pg-titulo"><h2>Recorrido del dominio</h2></div>'
        '<div class="pg-ruta pg-vacia">'
        f'<div class="pg-linea"><div class="pg-via"></div>{html_estaciones(estaciones)}</div>'
        '<div class="pg-terminal"><span class="pg-veredicto">SIN ANALIZAR</span>'
        '<span class="pg-etq">Pegue un enlace y presione «Analizar enlace» para trazar su recorrido.'
        "</span></div></div>"
    )


NOTA_PRIMER_FILTRO = (
    "PhishGuard analiza solo el dominio y funciona como un primer filtro: "
    "un resultado no garantiza que el sitio sea seguro. Verifique siempre el remitente."
)


def avisos(*mensajes: tuple[str, str]):
    """Pie con filete de porcelana. Tipos: peligro (phishing), precaucion (error), nota."""
    # El texto va en un solo <span> para que las negritas no se separen como elementos flex
    lineas = "".join(
        f'<div class="pg-aviso pg-{tipo}"><span>{texto}</span></div>' for texto, tipo in mensajes
    )
    st.html(f'<div class="pg-pie" role="note">{lineas}</div>')


def mostrar_variables(v: dict):
    filas = []
    for columna in features.COLUMNAS_MODELO:
        valor = v[columna]
        if columna in VARIABLES_SI_NO:
            valor = "Sí" if valor else "No"
        filas.append(
            f"<tr><td>{NOMBRES_VARIABLES[columna]}</td><td>{columna}</td>"
            f"<td>{html.escape(str(valor))}</td></tr>"
        )
    st.html(
        '<table class="pg-tabla"><thead><tr><th>Variable</th><th>Nombre en el modelo</th>'
        f'<th>Valor</th></tr></thead><tbody>{"".join(filas)}</tbody></table>'
    )


def usar_ejemplo(url: str):
    """Rellena el campo con un ejemplo y pide analizarlo en la misma acción."""
    st.session_state["url"] = url
    st.session_state["analizar_ejemplo"] = True


# ---------------------------------------------------------------------------
# Página
# ---------------------------------------------------------------------------
st.html(ESTILOS)

st.html(
    '<header class="pg-cab"><span class="pg-marca" aria-hidden="true"></span>'
    '<span class="pg-app">PHISHGUARD</span>'
    '<span class="pg-promesa">Revisa el dominio de un enlace antes de hacer clic. '
    "No abre la página ni descarga nada.</span></header>"
)

try:
    modelos = cargar_modelos()
except ArchivosFaltantes as faltantes:
    avisos((
        "Faltan archivos en la carpeta <b>modelos/</b>: "
        + ", ".join(f"<b>{html.escape(n)}</b>" for n in faltantes.args[0])
        + ". Ejecute las secciones 7 y 8 de <b>Proyecto3_Redes_Neuronales.ipynb</b> para generarlos.",
        "precaucion",
    ))
    st.stop()
except ImportError:
    avisos(("No se pudo cargar TensorFlow/Keras. Instale las dependencias con "
            "<b>pip install -r requirements.txt</b>.", "precaucion"))
    st.stop()
except Exception as error:  # archivo dañado o de otra versión: mensaje claro, sin traza
    avisos((f"No se pudieron cargar los modelos de <b>modelos/</b> ({html.escape(type(error).__name__)}). "
            "Vuelva a generarlos con el notebook.", "precaucion"))
    st.stop()

# Formulario: campo de URL y botón de análisis
with st.form("formulario_url", border=False):
    col_url, col_boton = st.columns([5, 1.4], vertical_alignment="bottom")
    with col_url:
        st.text_input(
            "URL o dominio a analizar",
            key="url",
            placeholder="https://ejemplo.com/iniciar-sesion",
        )
    with col_boton:
        boton_analizar = st.form_submit_button(
            "Analizar enlace", type="primary", icon=":material/arrow_forward:",
            use_container_width=True,
        )

# Ejemplos de prueba rápida: un clic rellena el campo y lo analiza
st.html('<p class="pg-etiqueta">Ejemplos para probar</p>')
col_ej1, col_ej2, _ = st.columns([1.35, 1, 1])
with col_ej1:
    st.button(
        EJEMPLO_PHISHING, on_click=usar_ejemplo, args=(EJEMPLO_PHISHING,),
        icon=":material/trip_origin:", use_container_width=True,
        help="Ejemplo de enlace de phishing",
    )
with col_ej2:
    st.button(
        EJEMPLO_LEGITIMA, on_click=usar_ejemplo, args=(EJEMPLO_LEGITIMA,),
        icon=":material/trip_origin:", use_container_width=True,
        help="Ejemplo de sitio legítimo",
    )


def analizar(url_input: str):
    """Valida la entrada, clasifica con los dos modelos y muestra el resultado."""
    if not url_input.strip():
        mostrar_ruta_vacia()
        avisos(("Escriba o pegue una URL antes de analizar. Ejemplo: <b>paypal.com</b>", "precaucion"))
        return

    try:
        # Paso 1: normalización y extracción de características (features.py)
        host_normalizado = features.normalizar_host(url_input)
        vector_features = features.extraer_features(url_input)
    except ValueError:
        # urlparse lanza ValueError con URLs malformadas (p. ej. "http://[::1")
        mostrar_ruta_vacia()
        avisos(("La URL no tiene un formato válido. Revísela e intente de nuevo.", "precaucion"))
        return

    # Un dominio real no tiene espacios y tiene al menos un punto (o es una IP)
    if not host_normalizado or " " in host_normalizado or "." not in host_normalizado:
        mostrar_ruta_vacia()
        avisos((
            "No se encontró un dominio en el texto ingresado. "
            "Ejemplos válidos: <b>paypal.com</b> o <b>https://www.puce.edu.ec</b>",
            "precaucion",
        ))
        return

    try:
        # Paso 2: DataFrame de una fila con las columnas en el orden de los modelos
        df_input = pd.DataFrame([vector_features])[features.COLUMNAS_MODELO]
        # Paso 3: inferencia con los dos modelos, cada uno con su preprocesamiento
        resultado = predecir(modelos, df_input)
    except Exception as error:
        mostrar_ruta_vacia()
        avisos((f"Ocurrió un error al analizar la URL ({html.escape(type(error).__name__)}). "
                "Intente con otro enlace.", "precaucion"))
        return

    # Paso 4: resultados lado a lado
    mostrar_ruta(host_normalizado, vector_features, resultado)
    mostrar_modelos(resultado)

    mensajes = []
    if resultado["rf"]["pred"] == 1 or resultado["red"]["pred"] == 1:
        mensajes.append(("No ingrese contraseñas, credenciales ni datos bancarios en este dominio.", "peligro"))
    if resultado["rf"]["pred"] != resultado["red"]["pred"]:
        mensajes.append(("Los modelos no coinciden: el dominio tiene rasgos mixtos. "
                         "Verifique el remitente antes de abrirlo.", "precaucion"))
    mensajes.append((
        NOTA_PRIMER_FILTRO
        + " Las estaciones marcadas son rasgos del dominio; los modelos deciden con las 13 variables.",
        "nota",
    ))
    avisos(*mensajes)

    with st.expander("Ver las 13 variables que reciben los dos modelos"):
        mostrar_variables(vector_features)


# Inferencia y resultados
debe_analizar = boton_analizar or st.session_state.pop("analizar_ejemplo", False)
if debe_analizar:
    analizar(st.session_state.get("url", ""))
else:
    mostrar_ruta_vacia()
    avisos((NOTA_PRIMER_FILTRO, "nota"))

# Siempre visible: métricas de prueba de los dos modelos (de modelos/metricas.json)
mostrar_metricas(modelos["metricas"])
