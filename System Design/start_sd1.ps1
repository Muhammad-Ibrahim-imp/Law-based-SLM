param(
    [ValidateRange(1, 65535)][int]$Port = 8001,
    [ValidateRange(1, 65535)][int]$OllamaPort = 11435,
    [ValidateRange(1, 30)][int]$OllamaParallel = 2,
    [ValidateRange(1, 30)][int]$MaxActive = 30,
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
if ($Port -eq $OllamaPort) {
    throw "SD-1 and Ollama need different ports."
}

$ollama = (Get-Command ollama.exe).Source
$oldHost = $env:OLLAMA_HOST
$oldParallel = $env:OLLAMA_NUM_PARALLEL
$oldNoPrune = $env:OLLAMA_NOPRUNE
$oldPort = $env:SD1_OLLAMA_PORT
$log = Join-Path ([IO.Path]::GetTempPath()) ("sd1-ollama-" + [guid]::NewGuid().ToString("N"))
$runner = $null

try {
    $env:OLLAMA_HOST = "127.0.0.1:$OllamaPort"
    $env:OLLAMA_NUM_PARALLEL = "$OllamaParallel"
    $env:OLLAMA_NOPRUNE = "true"
    $env:SD1_OLLAMA_PORT = "$OllamaPort"
    $runnerOptions = @{
        FilePath = $ollama
        ArgumentList = "serve"
        WindowStyle = "Hidden"
        RedirectStandardOutput = "$log.out"
        RedirectStandardError = "$log.err"
        PassThru = $true
    }
    $runner = Start-Process @runnerOptions
    $ready = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        if ($runner.HasExited) {
            throw "Ollama could not start on port $OllamaPort. See $log.err."
        }
        try {
            $models = Invoke-RestMethod "http://127.0.0.1:$OllamaPort/api/tags" -TimeoutSec 2
            $ready = $true
            break
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }
    if (-not $ready -or $runner.HasExited) {
        throw "Ollama startup did not complete. See $log.err."
    }
    if ("qwen3.5:0.8b" -notin $models.models.name) {
        throw "This Ollama instance cannot see qwen3.5:0.8b. Check its model folder and permissions. See $log.err."
    }

    Write-Host "Ollama on port $OllamaPort requests up to $OllamaParallel parallel generations."
    & $Python (Join-Path $PSScriptRoot "sd1_api.py") --port $Port --max-active $MaxActive
    if ($LASTEXITCODE -ne 0) {
        throw "SD-1 exited with code $LASTEXITCODE."
    }
} finally {
    if ($null -ne $runner -and -not $runner.HasExited) {
        Stop-Process -InputObject $runner
    }
    $env:OLLAMA_HOST = $oldHost
    $env:OLLAMA_NUM_PARALLEL = $oldParallel
    $env:OLLAMA_NOPRUNE = $oldNoPrune
    $env:SD1_OLLAMA_PORT = $oldPort
}
