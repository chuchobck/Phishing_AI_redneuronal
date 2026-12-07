# Contenido de la entrega — Proyecto 3 PhishGuard

El ZIP `Entrega_Proyecto3.zip` se arma con `armar_entrega.ps1`, desde la carpeta `phishguard/`. Al descomprimirlo queda una carpeta `phishguard/` lista para crear el entorno y ejecutar.

## Qué va en el ZIP

| Ruta (dentro de `phishguard/`) | Para qué sirve |
|---|---|
| `Proyecto3_Redes_Neuronales.ipynb` | notebook-manual, ejecutado y con salidas guardadas |
| `app.py` | aplicación web (Streamlit) con los dos modelos |
| `features.py` | URL → 13 variables (lo usan la app y los notebooks) |
| `requirements.txt` | dependencias con versiones fijas |
| `README.md` | qué es, instalación, ejecución, regeneración de modelos |
| `DEMO.md` | guion de la demo de 3 minutos |
| `modelos/modelo_red.keras` | red neuronal |
| `modelos/preprocesador_red.joblib` | StandardScaler + One-Hot de la red |
| `modelos/modelo_phishguard.pkl` | Random Forest del RDA1 (pipeline con su preprocesador) |
| `modelos/codificador_clases.joblib` | LabelEncoder: 0 = Legítima, 1 = Phishing |
| `modelos/metricas.json` | métricas de prueba, McNemar y metadatos |
| `modelos/predicciones_test.csv` | predicciones de prueba de los modelos (sección 7) |
| `modelos/split_rda1.csv` | división train/test del RDA1 |
| `data/phishguard_muestra.csv` | los 5 000 dominios de la muestra |
| `static/fonts/*.woff2` | fuentes de la app (funciona sin internet) |
| `.streamlit/config.toml` | tema visual y servidor de las fuentes |
| `pruebas/prueba_app.py` | prueba automática de la app (AppTest) |
| `notebooks/01_EDA_PhishGuard.ipynb`, `notebooks/02_Modelado_PhishGuard.ipynb` | origen de la muestra y del Random Forest; el README y el notebook (secciones 2.3 y 10) los citan |

## Qué NO va

| Ruta | Motivo |
|---|---|
| `Informe_PhishGuard.pdf`, `Informe_PhishGuard.docx`, `Informe_PhishGuard_backup.docx` | informe del RDA1, ya entregado |
| `capturas/` | capturas de la app del RDA1 (ya no reflejan la app actual) |
| `docs/` (`AUDITORIA_FASE0.md`, `PLAN_FASES.md`, `PROGRESO.md`, `CONTENIDO_ENTREGA.md`) | documentos de trabajo del grupo. Ningún archivo del ZIP los cita: las cifras de la auditoría que usa el notebook se recalculan o se explican en él |
| `armar_entrega.ps1`, `Entrega_Proyecto3.zip` | herramienta de armado y su propio resultado |
| `__pycache__/`, `.ipynb_checkpoints/` | archivos temporales de Python y Jupyter |
| `.venv/` | entorno virtual: se recrea con `requirements.txt` |
| `../respaldo_RDA1_2026-12-06/` | respaldo local, fuera de `phishguard/` |

## Cómo armarlo

En Windows, desde PowerShell, en la carpeta `phishguard/`:

```
powershell -ExecutionPolicy Bypass -File .rmar_entrega.ps1
```

Crea `Entrega_Proyecto3.zip` junto al script (25 archivos), con una carpeta `phishguard/`.

## Comprobación después de armar el ZIP

1. Descomprimir en otra carpeta.
2. `python -m venv .venv`, activar, `python -m pip install -r requirements.txt`.
3. `python pruebas/prueba_app.py` debe terminar con "TODAS LAS PRUEBAS PASARON".
4. `streamlit run app.py` debe abrir la app.
