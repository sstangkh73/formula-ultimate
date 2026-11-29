<#
Purpose: Build the Formula Ultimate browser UI and start the Workbench server.
Usage: pwsh -NoProfile -File scripts/run_workbench.ps1 [-Port 8765] [-DataDir artifacts/workbench] [-SkipInstall] [-SkipBuild] [-App]

Parameters:
  -Port         TCP port for the server.
  -DataDir      Directory for Workbench data.
  -SkipInstall  Do not run npm ci when ui/node_modules is absent.
  -SkipBuild    Do not build the browser UI; ui/dist/index.html must exist.
  -App          Open the workbench in its own Edge app window (no address bar
                or tabs). The UI is rebuilt only when its sources changed.
                The server runs in the background and stops when the window
                closes. Used by the desktop shortcut that
                scripts/install_workbench_shortcut.ps1 creates.

The server binds to 127.0.0.1 only. Assistant API keys are read from the
environment by the server; this script never reads, prints, or stores them.
#>
param(
    [int]$Port = 8765,
    [string]$DataDir = 'artifacts/workbench',
    [switch]$SkipInstall,
    [switch]$SkipBuild,
    [switch]$App
)

# Print an error and exit with a specific code. The PowerShell error cmdlet is
# not used because with ErrorActionPreference Stop it throws and exits 1.
# In -App mode the console is usually hidden, so the message is also shown in
# a popup window.
function Stop-Workbench([string]$Message, [int]$Code) {
    [Console]::Error.WriteLine("run_workbench: $Message")
    if ($App) {
        try {
            $shell = New-Object -ComObject WScript.Shell
            [void]$shell.Popup($Message, 0, 'Formula Ultimate Workbench', 16)
        } catch {
            # No popup available (for example a non-interactive session).
        }
    }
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

# Locate Microsoft Edge for the app window.
function Find-Edge {
    $candidates = @()
    foreach ($base in @(${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA)) {
        if (-not [string]::IsNullOrEmpty($base)) {
            $candidates += (Join-Path $base 'Microsoft\Edge\Application\msedge.exe')
        }
    }
    foreach ($candidate in $candidates) {
        if (Test-Path $candidate -PathType Leaf) { return $candidate }
    }
    $command = Get-Command msedge -ErrorAction SilentlyContinue
    if ($command) { return $command.Source }
    return $null
}

$EdgePath = $null
if ($App) {
    $EdgePath = Find-Edge
    if (-not $EdgePath) {
        Stop-Workbench 'Microsoft Edge (msedge.exe) was not found. Install Edge, or run without -App and open the address in any browser.' 6
    }
}

if (-not $SkipInstall -and -not (Test-Path (Join-Path $Root 'ui/node_modules') -PathType Container)) {
    npm --prefix ui ci
    if ($LASTEXITCODE -ne 0) {
        Stop-Workbench "npm ci failed with exit code $LASTEXITCODE." $LASTEXITCODE
    }
}

# True when ui/dist/index.html is missing or older than any UI source file.
function Test-UiBuildStale {
    $built = Join-Path $Root 'ui/dist/index.html'
    if (-not (Test-Path $built -PathType Leaf)) { return $true }
    $builtTime = (Get-Item $built).LastWriteTimeUtc
    $sources = @(Get-ChildItem (Join-Path $Root 'ui/src') -Recurse -File)
    foreach ($name in @('index.html', 'package.json', 'vite.config.ts')) {
        $path = Join-Path $Root "ui/$name"
        if (Test-Path $path -PathType Leaf) { $sources += Get-Item $path }
    }
    foreach ($source in $sources) {
        if ($source.LastWriteTimeUtc -gt $builtTime) { return $true }
    }
    return $false
}

$NeedBuild = -not $SkipBuild
if ($NeedBuild -and $App -and -not (Test-UiBuildStale)) {
    $NeedBuild = $false
}

if ($NeedBuild) {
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

$StaticDir = Join-Path $Root 'ui/dist'
$Url = "http://127.0.0.1:$Port/"

if (-not $App) {
    Write-Host "Formula Ultimate Workbench: $Url  (Level-0 results only; Ctrl+C to stop)"
    python -m formula_ultimate.workbench --host 127.0.0.1 --port $Port --data-dir $DataDir --static-dir $StaticDir
    exit $LASTEXITCODE
}

# ---- -App mode: background server plus an Edge app window ----

function Test-WorkbenchHealth {
    try {
        $response = Invoke-WebRequest -Uri "${Url}api/health" -TimeoutSec 2 -UseBasicParsing
        return $response.StatusCode -eq 200
    } catch {
        return $false
    }
}

# Edge processes that use this window's dedicated profile.
function Get-AppEdgeProcesses([string]$ProfileDir) {
    $pattern = '*' + $ProfileDir + '*'
    return @(Get-CimInstance Win32_Process -Filter "Name = 'msedge.exe'" |
        Where-Object { $_.CommandLine -like $pattern })
}

$DataDirFull = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($Root, $DataDir))
$LogDir = Join-Path $DataDirFull 'logs'
$ProfileDir = Join-Path $DataDirFull 'edge-app-profile'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
New-Item -ItemType Directory -Force -Path $ProfileDir | Out-Null
$OutLog = Join-Path $LogDir 'server.out.log'
$ErrLog = Join-Path $LogDir 'server.err.log'

$Server = $null
try {
    if (Test-WorkbenchHealth) {
        Write-Host "A workbench server already answers on port $Port; reusing it and leaving it running."
    } else {
        $serverArgs = "-m formula_ultimate.workbench --host 127.0.0.1 --port $Port " +
            "--data-dir `"$DataDirFull`" --static-dir `"$StaticDir`""
        $Server = Start-Process -FilePath 'python' -ArgumentList $serverArgs -WorkingDirectory $Root `
            -NoNewWindow -PassThru -RedirectStandardOutput $OutLog -RedirectStandardError $ErrLog
        $deadline = (Get-Date).AddSeconds(60)
        while (-not (Test-WorkbenchHealth)) {
            if ($Server.HasExited) {
                Stop-Workbench "The workbench server stopped while starting (exit code $($Server.ExitCode)). See $ErrLog" 7
            }
            if ((Get-Date) -gt $deadline) {
                Stop-Workbench "The workbench server did not answer within 60 s. See $ErrLog" 7
            }
            Start-Sleep -Milliseconds 500
        }
    }

    Write-Host "Formula Ultimate Workbench: $Url  (Level-0 results only; close the window to stop)"
    $edgeArgs = "--app=$Url --user-data-dir=`"$ProfileDir`" --no-first-run --no-default-browser-check"
    $edge = Start-Process -FilePath $EdgePath -ArgumentList $edgeArgs -PassThru

    # Wait until the window closes. Edge can hand the launch to another
    # process that already uses the profile, so wait on the profile too.
    Start-Sleep -Seconds 3
    while ((-not $edge.HasExited) -or ((Get-AppEdgeProcesses $ProfileDir).Count -gt 0)) {
        Start-Sleep -Seconds 1
    }
} finally {
    if ($Server -and -not $Server.HasExited) {
        & taskkill.exe /PID $Server.Id /T /F | Out-Null
    }
}
exit 0
