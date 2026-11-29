<#
Purpose: Build the Formula Ultimate browser UI and start the Workbench server.
Usage: pwsh -NoProfile -File scripts/run_workbench.ps1 [-Port 8765] [-DataDir artifacts/workbench] [-SkipInstall] [-SkipBuild]

Parameters:
  -Port         TCP port for the server.
  -DataDir      Directory for Workbench data.
  -SkipInstall  Do not run npm ci when ui/node_modules is absent.
  -SkipBuild    Do not build the browser UI; ui/dist/index.html must exist.

The server binds to 127.0.0.1 only. Assistant API keys are read from the
environment by the server; this script never reads, prints, or stores them.
#>
param(
    [int]$Port = 8765,
    [string]$DataDir = 'artifacts/workbench',
    [switch]$SkipInstall,
    [switch]$SkipBuild
)

# Print an error and exit with a specific code. The PowerShell error cmdlet is
# not used because with ErrorActionPreference Stop it throws and exits 1.
function Stop-Workbench([string]$Message, [int]$Code) {
    [Console]::Error.WriteLine("run_workbench: $Message")
    exit $Code
}

if ($Port -lt 1 -or $Port -gt 65535) {
    Stop-Workbench 'Port must be between 1 and 65535.' 2
}

$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root

foreach ($commandName in @('npm', 'python')) {
    if (-not (Get-Command $commandName -ErrorAction SilentlyContinue)) {
        Stop-Workbench "$commandName was not found on PATH. Install it and make it available on PATH." 3
    }
}

if (-not $SkipInstall -and -not (Test-Path (Join-Path $Root 'ui/node_modules') -PathType Container)) {
    npm --prefix ui ci
    if ($LASTEXITCODE -ne 0) {
        Stop-Workbench "npm ci failed with exit code $LASTEXITCODE." $LASTEXITCODE
    }
}

if (-not $SkipBuild) {
    npm --prefix ui run build
    if ($LASTEXITCODE -ne 0) {
        Stop-Workbench "UI build failed with exit code $LASTEXITCODE." $LASTEXITCODE
    }
} elseif (-not (Test-Path (Join-Path $Root 'ui/dist/index.html') -PathType Leaf)) {
    Stop-Workbench 'Skipping the build requires ui/dist/index.html.' 4
}

python -c "import fastapi, uvicorn"
if ($LASTEXITCODE -ne 0) {
    Stop-Workbench 'Install the workbench extra: python -m pip install -e ".[workbench]"' 5
}

$SourcePath = Join-Path $Root 'src'
if ([string]::IsNullOrEmpty($env:PYTHONPATH)) {
    $env:PYTHONPATH = $SourcePath
} else {
    $env:PYTHONPATH = $SourcePath + [System.IO.Path]::PathSeparator + $env:PYTHONPATH
}

Write-Host "Formula Ultimate Workbench: http://127.0.0.1:$Port/  (Level-0 results only; Ctrl+C to stop)"
python -m formula_ultimate.workbench --host 127.0.0.1 --port $Port --data-dir $DataDir --static-dir (Join-Path $Root 'ui/dist')
exit $LASTEXITCODE
