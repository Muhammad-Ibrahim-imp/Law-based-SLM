param(
    [ValidateRange(1,126)]
    [int]$Parallel = 126,
    [ValidateRange(4096,262144)]
    [int]$ContextTokens = 4096,
    [ValidateSet("f16", "q8_0", "q4_0")]
    [string]$CacheType = "q8_0"
)

$ErrorActionPreference = "Stop"
$ollama = Get-Command ollama -CommandType Application -ErrorAction Stop
$variables = @{
    OLLAMA_HOST = "127.0.0.1:11434"
    OLLAMA_NUM_PARALLEL = [string]$Parallel
    OLLAMA_MAX_QUEUE = "126"
    OLLAMA_CONTEXT_LENGTH = [string]$ContextTokens
    OLLAMA_FLASH_ATTENTION = "1"
    OLLAMA_KV_CACHE_TYPE = $CacheType
}
$previous = @{}
foreach ($name in $variables.Keys) {
    $previous[$name] = [Environment]::GetEnvironmentVariable($name)
}

try {
    foreach ($name in $variables.Keys) {
        [Environment]::SetEnvironmentVariable($name, $variables[$name])
    }
    Write-Output "Ollama: $Parallel requested generation slots, 126 queued requests, $ContextTokens tokens per slot."
    & $ollama.Source serve
    if ($LASTEXITCODE -ne 0) { throw "Ollama exited with code $LASTEXITCODE. Quit the tray instance before using this launcher." }
} finally {
    foreach ($name in $variables.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name])
    }
}
