"""
app.py — Aplicación web de PhishGuard (Fase 3).

Recibe una URL, calcula sus variables con features.py (el mismo módulo usado
en el entrenamiento) y la clasifica con el pipeline de Random Forest exportado
en la Fase 2. La lógica de predicción no se modifica aquí: la app solo
prepara la entrada, llama al modelo y presenta el resultado.

Diseño: el dominio se dibuja como una línea de metro. Cada parte separada por
puntos es una estación, las que tienen rasgos típicos de phishing se encienden
y el veredicto del modelo es la estación terminal.

Ejecutar con:  streamlit run app.py
"""

import html
from pathlib import Path
from urllib.parse import quote

import joblib
import pandas as pd
import streamlit as st

import features  # Normalización del host y extracción de las 13 variables

# Única carpeta de modelos, relativa a este archivo (funciona desde cualquier directorio)
DIR_MODELOS = Path(__file__).parent / "modelos"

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
  --pg-verde:#22B14C; --pg-verde-bloque:#17803A;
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
@st.cache_resource
def cargar_modelo():
    """Carga el pipeline una sola vez (caché entre interacciones)."""
    ruta = DIR_MODELOS / "modelo_phishguard.pkl"
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el modelo en '{ruta}'.")
    return joblib.load(ruta)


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


def mostrar_ruta(host: str, v: dict, es_phishing: bool, prob_phishing: float, prob_legitima: float):
    """Dibuja el dominio como línea de metro con el veredicto como terminal."""
    if es_phishing:
        clase, veredicto = "pg-phishing", "PHISHING"
        cifra, etiqueta = formato_porcentaje(prob_phishing), "probabilidad estimada de phishing"
    else:
        clase, veredicto = "pg-legitima", "LEGÍTIMO"
        cifra, etiqueta = formato_porcentaje(prob_legitima), "confianza de que el sitio es legítimo"

    st.html(
        f'<div class="pg-titulo"><h2>Recorrido del dominio</h2><code>{html.escape(host)}</code></div>'
        f'<div class="pg-ruta {clase}" role="img" '
        f'aria-label="Resultado: {veredicto}, {cifra} por ciento">'
        f'<div class="pg-linea"><div class="pg-via"></div>{html_estaciones(calcular_estaciones(host, v))}</div>'
        f'<div class="pg-terminal"><span class="pg-veredicto">{veredicto}</span>'
        f'<span class="pg-cifra">{cifra}<small>%</small></span>'
        f'<span class="pg-etq">{etiqueta}</span></div></div>'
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

try:
    pipeline = cargar_modelo()
except Exception as error:  # Sin modelo la app no puede funcionar
    avisos((f"No se pudo cargar el modelo: {html.escape(str(error))}", "precaucion"))
    st.stop()

st.html(
    '<header class="pg-cab"><span class="pg-marca" aria-hidden="true"></span>'
    '<span class="pg-app">PHISHGUARD</span>'
    '<span class="pg-promesa">Revisa el dominio de un enlace antes de hacer clic. '
    "No abre la página ni descarga nada.</span></header>"
)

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

# Inferencia y resultados
debe_analizar = boton_analizar or st.session_state.pop("analizar_ejemplo", False)
url_input = st.session_state.get("url", "")

if not debe_analizar:
    mostrar_ruta_vacia()
    avisos((NOTA_PRIMER_FILTRO, "nota"))
    st.stop()

if not url_input.strip():
    mostrar_ruta_vacia()
    avisos(("Escriba o pegue una URL antes de analizar. Ejemplo: <b>paypal.com</b>", "precaucion"))
    st.stop()

try:
    # Paso 1: normalización y extracción de características (features.py)
    host_normalizado = features.normalizar_host(url_input)
    vector_features = features.extraer_features(url_input)
except ValueError:
    # urlparse lanza ValueError con URLs malformadas (p. ej. "http://[::1")
    mostrar_ruta_vacia()
    avisos(("La URL no tiene un formato válido. Revísela e intente de nuevo.", "precaucion"))
    st.stop()

# Un dominio real no tiene espacios y tiene al menos un punto (o es una IP)
if not host_normalizado or " " in host_normalizado or "." not in host_normalizado:
    mostrar_ruta_vacia()
    avisos((
        "No se encontró un dominio en el texto ingresado. "
        "Ejemplos válidos: <b>paypal.com</b> o <b>https://www.puce.edu.ec</b>",
        "precaucion",
    ))
    st.stop()

try:
    # Paso 2: DataFrame de una fila con las columnas en el orden del modelo
    df_input = pd.DataFrame([vector_features])[features.COLUMNAS_MODELO]

    # Paso 3: inferencia con el pipeline (escalado + One-Hot + Random Forest)
    prediccion = pipeline.predict(df_input)[0]
    probabilidades = pipeline.predict_proba(df_input)[0]
except Exception as error:
    mostrar_ruta_vacia()
    avisos((f"Ocurrió un error al analizar la URL: {html.escape(str(error))}", "precaucion"))
    st.stop()

prob_legitima, prob_phishing = probabilidades[0], probabilidades[1]
es_phishing = prediccion == 1

# Paso 4: veredicto
mostrar_ruta(host_normalizado, vector_features, es_phishing, prob_phishing, prob_legitima)

nota_resultado = (
    NOTA_PRIMER_FILTRO
    + " Las estaciones marcadas son rasgos del dominio; el modelo decide con las 13 variables.",
    "nota",
)
if es_phishing:
    avisos(
        ("No ingrese contraseñas, credenciales ni datos bancarios en este dominio.", "peligro"),
        nota_resultado,
    )
else:
    avisos(nota_resultado)

with st.expander("Ver las 13 variables que recibe el modelo"):
    mostrar_variables(vector_features)
