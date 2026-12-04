$ErrorActionPreference = 'Stop'
$repoPath = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $repoPath '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw 'Falta .venv. Crea el entorno e instala NumPy siguiendo app/README.md.'
}
Push-Location -LiteralPath $repoPath
try {
    & $pythonPath -m app.servidor @args
} finally {
    Pop-Location
}
