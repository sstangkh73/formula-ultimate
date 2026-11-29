<#
Purpose: Create a desktop shortcut that opens the Formula Ultimate Workbench
         as its own app window (scripts/run_workbench.ps1 -App).
Usage: pwsh -NoProfile -File scripts/install_workbench_shortcut.ps1 [-Destination <folder>] [-Port 8765]

Parameters:
  -Destination  Folder for the shortcut. Default: the current user's Desktop.
  -Port         Port passed to run_workbench.ps1. Default 8765.

Exit codes: 0 created, 2 bad port, 3 pwsh not found, 4 destination missing.
The shortcut contains no API keys; the app reads keys from the user's
environment variables when it starts.
#>
param(
    [string]$Destination = [Environment]::GetFolderPath('Desktop'),
    [int]$Port = 8765
)

function Stop-Shortcut([string]$Message, [int]$Code) {
    [Console]::Error.WriteLine("install_workbench_shortcut: $Message")
    exit $Code
}

if ($Port -lt 1 -or $Port -gt 65535) {
    Stop-Shortcut 'Port must be between 1 and 65535.' 2
}

$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
$RunScript = Join-Path $Root 'scripts\run_workbench.ps1'

$pwsh = Get-Command pwsh -ErrorAction SilentlyContinue
if (-not $pwsh) {
    Stop-Shortcut 'PowerShell 7 (pwsh) was not found on PATH.' 3
}
if (-not (Test-Path $Destination -PathType Container)) {
    Stop-Shortcut "Destination folder does not exist: $Destination" 4
}

$ShortcutPath = Join-Path $Destination 'Formula Ultimate Workbench.lnk'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($ShortcutPath)
$shortcut.TargetPath = $pwsh.Source
$shortcut.Arguments = "-NoProfile -WindowStyle Hidden -File `"$RunScript`" -App -Port $Port"
$shortcut.WorkingDirectory = $Root
$shortcut.Description = 'Formula Ultimate Workbench (Level-0 simulator)'

$edge = Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'
if (Test-Path $edge -PathType Leaf) {
    $shortcut.IconLocation = "$edge,0"
}
$shortcut.Save()

Write-Host "Created $ShortcutPath"
exit 0
