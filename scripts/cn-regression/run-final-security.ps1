[CmdletBinding()]
param(
    [int]$TimeoutSeconds = 600
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$python = Join-Path $repo ".venv\Scripts\python.exe"
$preflight = Join-Path $PSScriptRoot "r3_preflight.py"
$suite = Join-Path $PSScriptRoot "r3_security_suite.py"
$output = Join-Path $repo "docs-cn\phase-01-r3"
$runRoot = Join-Path $repo (".pytest_tmp\r3-final-" + [Guid]::NewGuid().ToString("N"))

if (-not (Test-Path -LiteralPath $python)) {
    throw "Existing project interpreter not found: $python"
}
if (-not (Test-Path -LiteralPath $preflight) -or -not (Test-Path -LiteralPath $suite)) {
    throw "R3 security scripts are missing"
}

New-Item -ItemType Directory -Force -Path $output, $runRoot | Out-Null
& $python $preflight --scratch $runRoot --json (Join-Path $output "environment-preflight.json") --require-offline
if ($LASTEXITCODE -ne 0) {
    Write-Host "R3 preflight is BLOCKED. No security tests were started." -ForegroundColor Yellow
    $preflightData = Get-Content -LiteralPath (Join-Path $output "environment-preflight.json") -Raw | ConvertFrom-Json
    if ($preflightData.symlink_preflight_status -ne "PASS") {
        Write-Host "Required: enable Developer Mode so the real file, directory, and long-path symlink checks pass." -ForegroundColor Yellow
    }
    if ($preflightData.offline_preflight_status -ne "PASS") {
        Write-Host "Required: disconnect Wi-Fi, Ethernet, hotspot, and VPN adapters; keep local loopback available." -ForegroundColor Yellow
    }
    exit 3
}

& $python $suite --timeout $TimeoutSeconds
exit $LASTEXITCODE
