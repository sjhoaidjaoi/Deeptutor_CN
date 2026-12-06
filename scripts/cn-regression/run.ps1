[CmdletBinding()]
param(
    [ValidateSet("QUICK", "CORE", "FULL", "LIVE")]
    [string]$Mode = "QUICK",
    [int]$StepTimeoutSeconds = 900
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
$nodeRoot = Join-Path ([Environment]::GetFolderPath("LocalApplicationData")) "DeepTutor\tools\node-v22.23.5-win-x64"
$node = Join-Path $nodeRoot "node.exe"
$npm = Join-Path $nodeRoot "npm.cmd"
$webRoot = Join-Path $repoRoot "web"
$tempRoot = Join-Path $repoRoot ".pytest_tmp\cn-regression"
$testHome = Join-Path $tempRoot "python-home"
$resultDir = Join-Path $repoRoot "docs-cn\phase-01\test-runs"
$resultFile = Join-Path $resultDir "$($Mode.ToLowerInvariant()).json"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Project Python environment not found: $python"
}
if (-not (Test-Path -LiteralPath $node)) {
    throw "Project Node.js 22 runtime not found: $node"
}

New-Item -ItemType Directory -Force -Path $tempRoot, $testHome, $resultDir | Out-Null
$env:TEMP = $tempRoot
$env:TMP = $tempRoot
$env:DEEPTUTOR_HOME = $repoRoot
$env:Path = "$nodeRoot;$env:Path"
$env:PYTHONPATH = "$(Join-Path $repoRoot 'scripts\cn-regression');$repoRoot"
$savedOpenAiApiKey = [Environment]::GetEnvironmentVariable("OPENAI_API_KEY", "Process")
$savedDashScopeApiKey = [Environment]::GetEnvironmentVariable("DASHSCOPE_API_KEY", "Process")

function Use-OfflineProviderSettings {
    $env:DEEPTUTOR_HOME = $testHome
    # Offline regressions must fail closed even if a test bypasses the shared
    # resolver fixture. These placeholders are intentionally not credentials.
    $env:OPENAI_API_KEY = "phase01-offline-placeholder"
    $env:DASHSCOPE_API_KEY = "phase01-offline-placeholder"
}

function Use-LiveProviderSettings {
    $env:DEEPTUTOR_HOME = $repoRoot
    if ($null -eq $savedOpenAiApiKey) {
        Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
    } else {
        $env:OPENAI_API_KEY = $savedOpenAiApiKey
    }
    if ($null -eq $savedDashScopeApiKey) {
        Remove-Item Env:DASHSCOPE_API_KEY -ErrorAction SilentlyContinue
    } else {
        $env:DASHSCOPE_API_KEY = $savedDashScopeApiKey
    }
}

function Invoke-Step {
    param(
        [string]$Name,
        [string]$File,
        [string[]]$Arguments,
        [string]$WorkingDirectory,
        [int]$TimeoutSeconds
    )

    $slug = ($Name -replace "[^A-Za-z0-9_.-]", "-").ToLowerInvariant()
    $stdout = Join-Path $tempRoot "$slug.stdout.log"
    $stderr = Join-Path $tempRoot "$slug.stderr.log"
    $watch = [System.Diagnostics.Stopwatch]::StartNew()
    $process = Start-Process `
        -FilePath $File `
        -ArgumentList $Arguments `
        -WorkingDirectory $WorkingDirectory `
        -RedirectStandardOutput $stdout `
        -RedirectStandardError $stderr `
        -NoNewWindow `
        -PassThru

    $finished = $process.WaitForExit($TimeoutSeconds * 1000)
    $timedOut = -not $finished
    if ($timedOut) {
        $process.Kill($true)
        $process.WaitForExit()
    }
    $watch.Stop()

    $log = @()
    if (Test-Path -LiteralPath $stdout) {
        $log += Get-Content -Tail 400 -LiteralPath $stdout
    }
    if (Test-Path -LiteralPath $stderr) {
        $log += Get-Content -Tail 400 -LiteralPath $stderr
    }
    $text = $log -join "`n"
    $countMatch = [regex]::Match(
        $text,
        "(?m)^(?=[^\r\n]*\bin \d+(?:\.\d+)?s\b)(?=[^\r\n]*\b(?:passed|failed|skipped|errors?|xfailed|xpassed)\b)[^\r\n]+$"
    )
    $collectMatch = [regex]::Match($text, "(?m)(\d+) tests collected")
    $nodeTests = [regex]::Match($text, "(?m)^# tests (\d+)")
    $nodePass = [regex]::Match($text, "(?m)^# pass (\d+)")
    $nodeFail = [regex]::Match($text, "(?m)^# fail (\d+)")
    $vitestSummary = [regex]::Match($text, "Tests\s+(?:(\d+) failed\s*\|\s*)?(\d+) passed\s*\((\d+)\)")
    $summaryLine = if ($countMatch.Success) { $countMatch.Value } else { $null }
    $metric = {
        param([string]$Label)
        if (-not $summaryLine) { return 0 }
        $match = [regex]::Match($summaryLine, "(?<![\d])(\d+) $Label\b")
        if ($match.Success) { return [int]$match.Groups[1].Value }
        return 0
    }
    $exitCode = if ($timedOut) { 124 } else { $process.ExitCode }
    $preview = ($log | Select-Object -Last 20) -join "`n"
    Write-Host ""
    Write-Host "[$Name] exit=$exitCode timeout=$timedOut seconds=$([math]::Round($watch.Elapsed.TotalSeconds,2))"
    if ($preview) {
        Write-Host $preview
    }

    return [ordered]@{
        name = $Name
        command = "$File $($Arguments -join ' ')"
        exit_code = $exitCode
        timed_out = $timedOut
        duration_seconds = [math]::Round($watch.Elapsed.TotalSeconds, 2)
        pytest_collected = if ($collectMatch.Success) { [int]$collectMatch.Groups[1].Value } else { $null }
        pytest_summary_line = $summaryLine
        pytest_passed = & $metric "passed"
        pytest_failed = & $metric "failed"
        pytest_skipped = & $metric "skipped"
        pytest_xfailed = & $metric "xfailed"
        pytest_xpassed = & $metric "xpassed"
        pytest_errors = if ($summaryLine) {
            $errorMatch = [regex]::Match($summaryLine, "(?<![\d])(\d+) errors?(?:\b|,)")
            if ($errorMatch.Success) { [int]$errorMatch.Groups[1].Value } else { 0 }
        } else { 0 }
        node_tests_total = if ($nodeTests.Success) { [int]$nodeTests.Groups[1].Value } else { $null }
        node_tests_passed = if ($nodePass.Success) { [int]$nodePass.Groups[1].Value } else { $null }
        node_tests_failed = if ($nodeFail.Success) { [int]$nodeFail.Groups[1].Value } else { $null }
        vitest_tests_total = if ($vitestSummary.Success) { [int]$vitestSummary.Groups[3].Value } else { $null }
        vitest_tests_passed = if ($vitestSummary.Success) { [int]$vitestSummary.Groups[2].Value } else { $null }
        vitest_tests_failed = if ($vitestSummary.Success -and $vitestSummary.Groups[1].Success) { [int]$vitestSummary.Groups[1].Value } else { 0 }
        output_tail = $preview
    }
}

function Add-Step {
    param([string]$Name, [string]$File, [string[]]$Arguments, [string]$WorkingDirectory, [int]$TimeoutSeconds)
    $script:steps += Invoke-Step @PSBoundParameters
}

function Add-QuickSteps {
    Use-OfflineProviderSettings
    Add-Step -Name "Python dependency consistency" -File $python -Arguments @("-m", "pip", "check") -WorkingDirectory $repoRoot -TimeoutSeconds 120
    Add-Step -Name "Empty message contract tests" -File $python -Arguments @("-m", "pytest", "-p", "pytest_offline_guard", "tests/core/test_turn_request_empty_input.py", "-q", "--basetemp", (Join-Path $tempRoot "empty")) -WorkingDirectory $repoRoot -TimeoutSeconds 120
    Add-Step -Name "Canonical route contract" -File $python -Arguments @("-m", "pytest", "-p", "pytest_offline_guard", "tests/api/test_canonical_route_surface.py::test_only_canonical_transport_and_resource_routes_are_registered", "-q", "--basetemp", (Join-Path $tempRoot "routes")) -WorkingDirectory $repoRoot -TimeoutSeconds 120
    Use-LiveProviderSettings
    Add-Step -Name "Generated API contracts" -File $npm -Arguments @("run", "contracts:check") -WorkingDirectory $webRoot -TimeoutSeconds 120
    Add-Step -Name "TypeScript typecheck" -File $npm -Arguments @("run", "typecheck") -WorkingDirectory $webRoot -TimeoutSeconds 300
}

$steps = @()

switch ($Mode) {
    "QUICK" {
        Add-QuickSteps
    }
    "CORE" {
        Add-QuickSteps
        Use-OfflineProviderSettings
        Add-Step -Name "Core Python tests" -File $python -Arguments @("-m", "pytest", "-p", "pytest_offline_guard", "tests/core", "-q", "--basetemp", (Join-Path $tempRoot "core")) -WorkingDirectory $repoRoot -TimeoutSeconds $StepTimeoutSeconds
        Add-Step -Name "Offline Agent workspace tool" -File $python -Arguments @("-m", "pytest", "-p", "pytest_offline_guard", "tests/phase01/test_agent_offline.py", "-q", "--basetemp", (Join-Path $tempRoot "agent-offline")) -WorkingDirectory $repoRoot -TimeoutSeconds $StepTimeoutSeconds
        Use-LiveProviderSettings
        Add-Step -Name "Frontend check-fast" -File $npm -Arguments @("run", "check:fast") -WorkingDirectory $webRoot -TimeoutSeconds $StepTimeoutSeconds
        Add-Step -Name "Web upload and index regression" -File $node -Arguments @(".\scripts\phase01-web-upload-check.mjs") -WorkingDirectory $webRoot -TimeoutSeconds $StepTimeoutSeconds
        Add-Step -Name "UI screenshot baseline" -File $node -Arguments @(".\scripts\phase01-ui-baseline.mjs") -WorkingDirectory $webRoot -TimeoutSeconds $StepTimeoutSeconds
    }
    "FULL" {
        Add-QuickSteps
        Use-OfflineProviderSettings
        Add-Step -Name "Full Python collection" -File $python -Arguments @("-m", "pytest", "-p", "pytest_offline_guard", "tests", "deeptutor/learning/tests", "--collect-only", "-q", "--basetemp", (Join-Path $tempRoot "collect")) -WorkingDirectory $repoRoot -TimeoutSeconds $StepTimeoutSeconds
        Add-Step -Name "Full Python suite (offline-wide; explicit live tests excluded)" -File $python -Arguments @("-m", "pytest", "-p", "pytest_offline_guard", "tests", "deeptutor/learning/tests", "-q", "--basetemp", (Join-Path $tempRoot "full"), "--ignore=tests/services/llm/test_llm_live.py", "--ignore=tests/integration/test_prompt_cache.py") -WorkingDirectory $repoRoot -TimeoutSeconds $StepTimeoutSeconds
        Use-LiveProviderSettings
        Add-Step -Name "Frontend check-fast" -File $npm -Arguments @("run", "check:fast") -WorkingDirectory $webRoot -TimeoutSeconds $StepTimeoutSeconds
        Add-Step -Name "Production build" -File $npm -Arguments @("run", "build") -WorkingDirectory $webRoot -TimeoutSeconds $StepTimeoutSeconds
        Add-Step -Name "UI screenshot baseline" -File $node -Arguments @(".\scripts\phase01-ui-baseline.mjs") -WorkingDirectory $webRoot -TimeoutSeconds $StepTimeoutSeconds
    }
    "LIVE" {
        if ($env:DEEPTUTOR_RUN_LIVE -ne "1") {
            throw "LIVE mode requires DEEPTUTOR_RUN_LIVE=1 and explicit operator approval."
        }
        Add-Step -Name "LIVE Agent workspace_list" -File $python -Arguments @("scripts/cn-regression/live_agent_check.py") -WorkingDirectory $repoRoot -TimeoutSeconds 240
    }
}

$failed = @($steps | Where-Object { $_.exit_code -ne 0 })
$result = [ordered]@{
    mode = $Mode
    generated_at = (Get-Date).ToUniversalTime().ToString("o")
    repo_root = $repoRoot
    step_count = $steps.Count
    failed_step_count = $failed.Count
    steps = $steps
    passed = $failed.Count -eq 0
}
$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $resultFile -Encoding utf8
Write-Host ""
Write-Host "Regression result: $resultFile"
Write-Host "Steps: $($steps.Count), failed: $($failed.Count)"
if ($failed.Count -gt 0) {
    exit 1
}
exit 0
