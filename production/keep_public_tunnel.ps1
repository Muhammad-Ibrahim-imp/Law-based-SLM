# Run in the foreground to keep the existing SD-1 demo reachable. Ctrl+C stops it.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $root
try {
    foreach ($file in @("production-data/sd1-srvus-demo-key", "production-data/srvus-known-hosts")) {
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing $file." }
    }
    # Holding this handle prevents two supervisors for this checkout.
    $lock = [IO.File]::Open((Join-Path $root "production-data/srvus-supervisor.lock"), "OpenOrCreate", "ReadWrite", "None")
    try {
        $delay = 5
        while ($true) {
            $started = Get-Date
            & ssh.exe -F none -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o GlobalKnownHostsFile=none -o UserKnownHostsFile=production-data/srvus-known-hosts -o IdentitiesOnly=yes -o ForwardAgent=no -o ExitOnForwardFailure=yes -o ConnectTimeout=12 -o ServerAliveInterval=20 -o ServerAliveCountMax=3 -i production-data/sd1-srvus-demo-key -R 1:127.0.0.1:8084 nomatch@srv.us
            if (((Get-Date) - $started).TotalMinutes -ge 1) { $delay = 5 }
            Write-Output "Tunnel disconnected. Reconnecting in $delay seconds."
            Start-Sleep -Seconds $delay
            $delay = [Math]::Min(60, $delay * 2)
        }
    } finally { $lock.Dispose() }
} finally { Pop-Location }
