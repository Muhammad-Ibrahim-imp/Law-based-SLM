param(
    [string]$OAuthClientFile,
    [switch]$Prepare,
    [string]$Python = "python",
    [ValidateRange(1024,65535)]
    [int]$Port = 8082,
    [string]$PublicOrigin,
    [string]$Database = "production-data/chat.sqlite3",
    [string]$ModelId = "qwen3.5:2b",
    [string]$QdrantOrigin = "http://127.0.0.1:6333",
    [string]$QdrantPath,
    [string]$QdrantCollection = "legal_chunks",
    [string]$EmbeddingModel = "nomic-embed-text",
    [string]$EmbeddingRevision = "tag",
    [switch]$TrustLoopbackProxy
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $PSScriptRoot ".venv"
$appPython = Join-Path $venv "Scripts/python.exe"

if ($Prepare) {
    if (-not (Test-Path -LiteralPath $appPython)) {
        & $Python -m venv --system-site-packages $venv
        if ($LASTEXITCODE -ne 0) { throw "Could not create the production preview environment." }
    }
    & $appPython -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")
    if ($LASTEXITCODE -ne 0) { throw "Could not install the production preview dependencies." }
    if (-not $OAuthClientFile) { return }
}

if (-not (Test-Path -LiteralPath $appPython)) { throw "Run this launcher with -Prepare first." }
$origin = if ($PublicOrigin) { $PublicOrigin } else { "http://127.0.0.1:$Port" }
$client = $null
if ($OAuthClientFile) {
    try {
        $client = (Get-Content -Raw -LiteralPath $OAuthClientFile | ConvertFrom-Json).web
    } catch {
        throw "Could not read the Google Web client JSON."
    }
    if (-not $client.client_id -or -not $client.client_secret -or "$origin/auth/callback" -cnotin $client.redirect_uris) {
        throw "Use a Google Web client that lists $origin/auth/callback as a redirect URI."
    }
}

$variables = @{
    SD1_PUBLIC_ORIGIN = $origin
    SD1_GOOGLE_CLIENT_ID = $client.client_id
    SD1_GOOGLE_CLIENT_SECRET = $client.client_secret
    SD1_OLLAMA_ORIGIN = "http://127.0.0.1:11434"
    SD1_MODEL_ID = $ModelId
    LEGAL_QDRANT_URL = $QdrantOrigin
    LEGAL_QDRANT_COLLECTION = $QdrantCollection
    LEGAL_EMBEDDING_MODEL = $EmbeddingModel
    LEGAL_EMBEDDING_DIMENSION = "768"
    LEGAL_EMBEDDING_REVISION = $EmbeddingRevision
    SD1_DATABASE = $Database
}
if ($QdrantPath) { $variables.LEGAL_QDRANT_PATH = $QdrantPath }
$previous = @{}
foreach ($name in $variables.Keys) {
    $previous[$name] = [Environment]::GetEnvironmentVariable($name)
}
Push-Location -LiteralPath $root
try {
    foreach ($name in $variables.Keys) {
        [Environment]::SetEnvironmentVariable($name, $variables[$name])
    }
    $uvicornArguments = @(
        "-m", "uvicorn", "production.app:create_app", "--factory", "--host", "127.0.0.1", "--port", $Port,
        "--workers", "1", "--limit-concurrency", "160", "--no-access-log", "--timeout-graceful-shutdown", "30"
    )
    if ($TrustLoopbackProxy) {
        $uvicornArguments += @("--proxy-headers", "--forwarded-allow-ips", "127.0.0.1")
    } else {
        $uvicornArguments += "--no-proxy-headers"
    }
    & $appPython @uvicornArguments
    if ($LASTEXITCODE -ne 0) { throw "The local preview exited with code $LASTEXITCODE." }
} finally {
    foreach ($name in $variables.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name])
    }
    Pop-Location
}
