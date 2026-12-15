param(
    [string]$Python,
    [int]$Port = 8000
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$run = Join-Path $root 'results/laya_routing/c-20261115-finalist-02'
$runtime = Join-Path $run 'runtime/3a38cbe83f6ef556f3125fb0065fdc5a55d05792'
$checkpoint = Join-Path $run 'final/final-inference'
$model = 'qwen3.5:0.8b'

if (-not $Python) {
    $Python = Join-Path $run '.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $Python)) {
        $Python = 'python'
    }
}
if (-not (Test-Path -LiteralPath (Join-Path $runtime 'laya/train.py'))) {
    throw "Laya runtime missing at $runtime"
}
if (-not (Test-Path -LiteralPath (Join-Path $checkpoint 'model.safetensors'))) {
    throw "Laya checkpoint missing at $checkpoint"
}

$ollama = Invoke-RestMethod 'http://127.0.0.1:11434/api/tags' -TimeoutSec 5
if ($model -notin $ollama.models.name) {
    throw "Ollama model missing. Run ollama pull $model."
}

$oldPythonPath = $env:PYTHONPATH
Push-Location $root
try {
    $env:PYTHONPATH = $runtime
    & $Python -m scripts.serve_law --router $checkpoint --ollama-model $model --port $Port
    if ($LASTEXITCODE -ne 0) {
        throw "Prototype server exited with code $LASTEXITCODE."
    }
} finally {
    $env:PYTHONPATH = $oldPythonPath
    Pop-Location
}
