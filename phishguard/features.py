"""
features.py — Extracción de variables a partir de una URL (proyecto PhishGuard).

Este módulo es el CONTRATO compartido entre las tres fases del proyecto:
  - Fase 1 (EDA): genera las variables para analizarlas.
  - Fase 2 (modelado): entrena el modelo con estas mismas variables.
  - Fase 3 (app web): calcula estas variables a partir de la URL que escribe el usuario.

Si se cambia cualquier función de este archivo, hay que volver a entrenar el modelo:
el modelo solo entiende las variables tal como se calculan aquí.

Decisión clave (justificada en el notebook de la Fase 1): solo se analiza el
NOMBRE DE HOST normalizado (sin "http(s)://", sin "www.", sin puerto y sin ruta).
En el dataset PhiUSIIL todas las URLs legítimas tienen la forma "https://www.dominio"
sin ruta; si el modelo viera el esquema, el "www." o la ruta, aprendería ese
formato del dataset y no el comportamiento real del phishing.
"""

import math
import re
from collections import Counter
from urllib.parse import urlparse

# Palabras que los atacantes usan para dar sensación de urgencia o legitimidad.
PALABRAS_SOSPECHOSAS = [
    "login", "signin", "secure", "account", "verify", "verification", "update",
    "confirm", "auth", "support", "wallet", "bank", "pay", "billing", "recover",
    "unlock", "webscr", "password", "free", "bonus", "gift",
]

# Marcas que se suplantan con frecuencia en campañas de phishing.
MARCAS_SUPLANTADAS = [
    "paypal", "apple", "microsoft", "office", "outlook", "netflix", "amazon",
    "facebook", "instagram", "whatsapp", "google", "metamask", "binance",
    "coinbase", "dhl", "chase", "wellsfargo",
]

# Plataformas que permiten publicar un sitio gratis en segundos (muy usadas para phishing).
HOSTING_GRATUITO = [
    "firebaseapp", "web.app", "godaddysites", "ipfs", "webflow", "weebly",
    "wixsite", "000webhost", "blogspot", "github.io", "netlify", "vercel",
    "glitch", "herokuapp", "repl.co", "pages.dev", "sites.google", "square.site",
    "duckdns", "ngrok", "workers.dev", "myshopify", "wordpress.com",
]

# Orden fijo de las columnas numéricas que recibe el modelo.
COLUMNAS_NUMERICAS = [
    "host_len",           # longitud del host
    "n_subdominios",      # niveles de subdominio
    "n_digitos",          # cantidad de dígitos
    "ratio_digitos",      # proporción de dígitos
    "n_guiones",          # cantidad de guiones "-"
    "long_max_etiqueta",  # parte más larga entre puntos
    "entropia",           # aleatoriedad de los caracteres (bits)
    "es_ip",              # 1 si el host es una dirección IP
    "punycode",           # 1 si usa "xn--" (caracteres internacionales disfrazados)
    "n_palabras_sospechosas",
    "n_marcas",
    "hosting_gratuito",
]
COLUMNA_CATEGORICA = "tld"
COLUMNAS_MODELO = COLUMNAS_NUMERICAS + [COLUMNA_CATEGORICA]


def normalizar_host(url: str) -> str:
    """Devuelve el host en minúsculas, sin esquema, sin 'www.', sin puerto y sin ruta.

    Acepta URLs con o sin esquema: 'paypal-login.com/x' y 'https://WWW.paypal-login.com:443/x'
    devuelven ambas 'paypal-login.com'.
    """
    url = str(url).strip()
    if "://" not in url:
        url = "http://" + url  # urlparse necesita un esquema para separar el host
    host = (urlparse(url).hostname or "").lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def _entropia(texto: str) -> float:
    """Entropía de Shannon en bits: mide qué tan aleatorio parece el texto."""
    if not texto:
        return 0.0
    n = len(texto)
    return -sum((c / n) * math.log2(c / n) for c in Counter(texto).values())


def extraer_features(url: str) -> dict:
    """Calcula las 13 variables del modelo (12 numéricas + TLD) a partir de una URL."""
    host = normalizar_host(url)
    es_ip = int(bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host)))
    partes = host.split(".") if host else [""]
    n_digitos = sum(ch.isdigit() for ch in host)

    return {
        "host_len": len(host),
        "n_subdominios": 0 if es_ip else max(len(partes) - 2, 0),
        "n_digitos": n_digitos,
        "ratio_digitos": round(n_digitos / len(host), 4) if host else 0.0,
        "n_guiones": host.count("-"),
        "long_max_etiqueta": max((len(p) for p in partes), default=0),
        "entropia": round(_entropia(host), 4),
        "es_ip": es_ip,
        "punycode": int("xn--" in host),
        "n_palabras_sospechosas": sum(p in host for p in PALABRAS_SOSPECHOSAS),
        "n_marcas": sum(m in host for m in MARCAS_SUPLANTADAS),
        "hosting_gratuito": int(any(h in host for h in HOSTING_GRATUITO)),
        "tld": "ip" if es_ip else (partes[-1] if len(partes) > 1 else "desconocido"),
    }


if __name__ == "__main__":
    # Prueba rápida: python features.py
    for ejemplo in ["https://www.kaggle.com", "paypal-secure-login.firebaseapp.com/verify",
                    "http://192.168.10.5:8080/admin", "https://www.levelup.com/"]:
        print(ejemplo, "->", extraer_features(ejemplo))
