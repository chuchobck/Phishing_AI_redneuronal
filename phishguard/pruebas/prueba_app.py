"""Prueba automática de app.py sin navegador (streamlit.testing.v1.AppTest).

Ejecutar desde la carpeta phishguard/:   python pruebas/prueba_app.py

Para cada caso imprime la clase del Random Forest, la clase de la red, la
probabilidad de la red y si coinciden. Comprueba que no haya excepciones, que la
tabla de métricas coincida con modelos/metricas.json y que la app avise con un
mensaje claro si falta un archivo exportado.
"""

import json
import re
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parent.parent
APP = str(RAIZ / "app.py")
METRICAS = json.loads((RAIZ / "modelos" / "metricas.json").read_text(encoding="utf-8"))

CASOS = [
    ("Legítima conocida", "https://www.wikipedia.org"),
    ("Phishing típico", "http://secure-paypal-login-verify.com/account/update"),
    ("Hosting compartido", "https://secure-bancopichincha-login.web.app"),
    ("Dirección IP", "http://192.168.10.5:8080/admin"),
    ("Punycode (xn--)", "https://xn--pypal-4ve.com/signin"),
    ("Entrada vacía", ""),
    ("Texto sin dominio", "hola mundo"),
    ("URL malformada", "http://[::1"),
    # Casos extra: los modelos no coinciden (comportamiento a conocer para la demo)
    ("Desacuerdo (RF)", "club42.nl"),
    ("Desacuerdo (red)", "https://www.google.com"),
]


def htmls(at):
    return "\n".join(e.proto.body for e in at.get("html"))


def leer_resultado(at):
    cuerpo = htmls(at)
    rf = re.search(r'data-modelo="rf" data-clase="([^"]+)"', cuerpo)
    red = re.search(r'data-modelo="red" data-clase="([^"]+)" data-prob="([^"]+)"', cuerpo)
    acuerdo = re.search(r'data-coinciden="(si|no)"', cuerpo)
    avisos = [re.sub("<[^>]+>", "", a) for a in re.findall(r'pg-aviso pg-(?:precaucion|peligro)"><span>(.*?)</span>', cuerpo)]
    return {
        "rf": rf.group(1) if rf else "—",
        "red": red.group(1) if red else "—",
        "prob_red": float(red.group(2)) if red else None,
        "coinciden": acuerdo.group(1) if acuerdo else "—",
        "avisos": avisos,
    }


def comprobar_metricas(at):
    cuerpo = htmls(at)
    celdas = dict(((m, k), float(v.replace(",", "."))) for m, k, v in
                  re.findall(r'data-modelo="(rf|red)" data-metrica="(\w+)">([\d,]+)<', cuerpo))
    esperado = {("rf", k): METRICAS["random_forest"]["test"][k] for k in ["accuracy", "precision", "recall", "f1"]}
    esperado |= {("red", k): METRICAS["red_neuronal"]["test"][k] for k in ["accuracy", "precision", "recall", "f1"]}
    assert set(celdas) == set(esperado), f"faltan celdas: {set(esperado) - set(celdas)}"
    for clave, valor in esperado.items():
        assert celdas[clave] == round(valor, 4), (clave, celdas[clave], valor)
    return len(celdas)


def sin_excepciones(at, caso):
    assert not at.exception, f"{caso}: excepción en pantalla -> {[e.message for e in at.exception]}"
    assert not at.error, f"{caso}: st.error en pantalla"


at = AppTest.from_file(APP, default_timeout=180).run()
sin_excepciones(at, "inicio")
print(f"Pantalla inicial: sin excepciones; tabla de métricas con {comprobar_metricas(at)} celdas = metricas.json")

print(f"\n{'Caso':20s} {'Entrada':52s} {'RF':10s} {'Red':10s} {'p red':>7s}  Coinciden  Avisos")
for nombre, url in CASOS:
    at.text_input(key="url").set_value(url)
    at.button[0].click().run()          # botón "Analizar enlace" del formulario
    sin_excepciones(at, nombre)
    comprobar_metricas(at)
    r = leer_resultado(at)
    p = f"{r['prob_red']:.3f}" if r["prob_red"] is not None else "—"
    print(f"{nombre:20s} {repr(url):52s} {r['rf']:10s} {r['red']:10s} {p:>7s}  {r['coinciden']:9s}  "
          + (" | ".join(r["avisos"]) if r["avisos"] else ""))

# Botón de ejemplo (rellena el campo y analiza en un clic)
at.button[1].click().run()
sin_excepciones(at, "botón de ejemplo")
r = leer_resultado(at)
print(f"\nBotón de ejemplo '{at.text_input(key='url').value}': RF {r['rf']}, red {r['red']} "
      f"(p = {r['prob_red']:.3f}), coinciden: {r['coinciden']}")

# Falta un archivo exportado: mensaje claro, sin traza
oculto = RAIZ / "modelos" / "preprocesador_red.joblib"
temporal = oculto.with_suffix(".joblib.oculto")
oculto.rename(temporal)
try:
    import streamlit as st
    st.cache_resource.clear()
    at2 = AppTest.from_file(APP, default_timeout=180).run()
    sin_excepciones(at2, "archivo faltante")
    avisos = leer_resultado(at2)["avisos"]
    assert avisos and "preprocesador_red.joblib" in avisos[0], avisos
    print(f"\nArchivo faltante -> {avisos[0]}")
finally:
    temporal.rename(oculto)

print("\nTODAS LAS PRUEBAS PASARON")
sys.exit(0)
