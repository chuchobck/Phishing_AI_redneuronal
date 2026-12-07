# armar_entrega.ps1 — Arma Entrega_Proyecto3.zip con el contenido de docs/CONTENIDO_ENTREGA.md
#
# Uso (PowerShell, desde cualquier carpeta):
#     powershell -ExecutionPolicy Bypass -File .\armar_entrega.ps1
#
# El ZIP queda junto a este script y contiene una carpeta "phishguard/" con los archivos de la
# entrega. No usa rutas absolutas: todo es relativo a la carpeta donde está el script.

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

# Clases de .NET para crear el ZIP (necesarias en Windows PowerShell 5.1)
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$Raiz = $PSScriptRoot                                   # carpeta phishguard/
$NombreZip = "Entrega_Proyecto3.zip"
$DestinoZip = Join-Path $Raiz $NombreZip

# Archivos sueltos (rutas relativas a phishguard/)
$Archivos = @(
    "Proyecto3_Redes_Neuronales.ipynb",
    "app.py",
    "features.py",
    "requirements.txt",
    "README.md",
    "DEMO.md",
    "data/phishguard_muestra.csv",
    ".streamlit/config.toml",
    "pruebas/prueba_app.py",
    "notebooks/01_EDA_PhishGuard.ipynb",
    "notebooks/02_Modelado_PhishGuard.ipynb",
    "docs/AUDITORIA_FASE0.md",
    "modelos/modelo_red.keras",
    "modelos/preprocesador_red.joblib",
    "modelos/modelo_phishguard.pkl",
    "modelos/codificador_clases.joblib",
    "modelos/metricas.json",
    "modelos/predicciones_test.csv",
    "modelos/split_rda1.csv"
)

# Carpetas que se copian completas (sin __pycache__ ni .ipynb_checkpoints)
$Carpetas = @("static")
$Excluir = @("__pycache__", ".ipynb_checkpoints")

# 1) Comprobar que no falta nada antes de empezar
$Faltan = @($Archivos + $Carpetas | Where-Object { -not (Test-Path -LiteralPath (Join-Path $Raiz $_)) })
if ($Faltan.Count -gt 0) {
    Write-Error ("Faltan archivos para la entrega: " + ($Faltan -join ", ") +
                 ". Ejecute el notebook (secciones 7 y 8) para generar los de modelos/.")
}

# 2) Copiar a una carpeta temporal con la misma estructura
$Temporal = Join-Path ([System.IO.Path]::GetTempPath()) ("entrega_phishguard_" + [guid]::NewGuid().ToString("N"))
$Base = Join-Path $Temporal "phishguard"
New-Item -ItemType Directory -Path $Base -Force | Out-Null

try {
    foreach ($Relativa in $Archivos) {
        $Origen = Join-Path $Raiz $Relativa
        $Destino = Join-Path $Base $Relativa
        New-Item -ItemType Directory -Path (Split-Path $Destino -Parent) -Force | Out-Null
        Copy-Item -LiteralPath $Origen -Destination $Destino
    }

    foreach ($Carpeta in $Carpetas) {
        $Origen = Join-Path $Raiz $Carpeta
        Get-ChildItem -LiteralPath $Origen -Recurse -File -Force | Where-Object {
            $partes = $_.FullName.Substring($Origen.Length).Split([System.IO.Path]::DirectorySeparatorChar)
            -not ($partes | Where-Object { $Excluir -contains $_ })
        } | ForEach-Object {
            $Relativa = Join-Path $Carpeta $_.FullName.Substring($Origen.Length).TrimStart('\', '/')
            $Destino = Join-Path $Base $Relativa
            New-Item -ItemType Directory -Path (Split-Path $Destino -Parent) -Force | Out-Null
            Copy-Item -LiteralPath $_.FullName -Destination $Destino
        }
    }

    # 3) Crear el ZIP (ZipFile incluye carpetas que empiezan con punto, como .streamlit)
    if (Test-Path -LiteralPath $DestinoZip) { Remove-Item -LiteralPath $DestinoZip -Force }
    [System.IO.Compression.ZipFile]::CreateFromDirectory(
        $Base, $DestinoZip, [System.IO.Compression.CompressionLevel]::Optimal, $true)

    # 4) Resumen
    $Zip = [System.IO.Compression.ZipFile]::OpenRead($DestinoZip)
    try {
        $Entradas = @($Zip.Entries | Where-Object { $_.Name -ne "" })
        Write-Host ("Creado {0}: {1} archivos, {2:N1} MB" -f $NombreZip, $Entradas.Count,
                    ((Get-Item -LiteralPath $DestinoZip).Length / 1MB))
        $Entradas | ForEach-Object { Write-Host ("  " + $_.FullName) }
    }
    finally {
        $Zip.Dispose()
    }
}
finally {
    Remove-Item -LiteralPath $Temporal -Recurse -Force -ErrorAction SilentlyContinue
}
