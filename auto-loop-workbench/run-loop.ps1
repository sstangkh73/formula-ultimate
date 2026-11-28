<#
  Claude + Codex autonomous loop for the Formula Ultimate Workbench goal (Work 300).
  Adapted from auto-loop/run-loop.ps1 (Work 148). Protected: the loop stops if this file changes.

  Usage (from anywhere):
    pwsh -File auto-loop-workbench/run-loop.ps1 [-MaxIterations 20] [-MaxHours 8] [-MaxTurnsPerIteration 150]
                                                [-Branch loop/workbench-ui] [-PreflightOnly]
  Stop:  create auto-loop-workbench/STOP (checked before each iteration) or press Ctrl+C.

  The loop, not Claude, decides when the goal is met: verify.ps1 must exit 0 on a clean,
  committed tree. AGENTS.md still applies in every iteration. The loop never stages,
  commits, pushes, or runs git init itself. It stops when a new commit message breaks the
  rules in PROMPT.md ("Commit messages").
#>
param(
    [int]$MaxIterations = 20,
    [double]$MaxHours = 8,
    [int]$MaxTurnsPerIteration = 150,
    [string]$Branch = 'loop/workbench-ui',
    [switch]$PreflightOnly
)

$ErrorActionPreference = 'Stop'
$LoopDir = $PSScriptRoot
. (Join-Path $LoopDir 'tools/agent-health.ps1')
$Root = Split-Path $LoopDir -Parent
Set-Location $Root
$Rel = 'auto-loop-workbench'

function Invoke-Git { $out = & git @args 2>&1; if ($LASTEXITCODE -ne 0) { throw "git $args failed: $out" }; $out }

# ---- preflight -------------------------------------------------------------
$top = (Invoke-Git rev-parse --show-toplevel | Out-String).Trim()
if ((Resolve-Path $top).Path -ne (Resolve-Path $Root).Path) { throw "$Rel must sit at the repository root ($top)" }
if ($Branch -notmatch '^loop/[A-Za-z0-9._/-]+$') { throw "Branch must be named loop/<name>" }

$needed = @('git', 'python', 'node', 'npm')
if (-not $PreflightOnly) { $needed += @('claude', 'codex') }
foreach ($cmd in $needed) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "command '$cmd' not found - see $Rel/README.md" }
}
& python -c "import fastapi, httpx, uvicorn" 2>$null
if ($LASTEXITCODE -ne 0) { throw "python packages fastapi, httpx and uvicorn are required (see $Rel/README.md)" }
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe")
if (-not ($edge | Where-Object { Test-Path $_ })) { throw 'Microsoft Edge is required for Gate 5' }

$dirty = Invoke-Git status --porcelain
if ($dirty) { throw "working tree is not clean - commit or stash first:`n$($dirty -join "`n")" }

$current = (Invoke-Git rev-parse --abbrev-ref HEAD | Out-String).Trim()
$MainSha = (Invoke-Git rev-parse main | Out-String).Trim()
if ($current -ne $Branch) { throw "on branch '$current'; switch to '$Branch' first (it is created by Work 300)" }

# Files the agent must never change. Every tracked test that exists now is protected,
# and so is the whole research loop; new test files may be added.
$Protected = @(
    "$Rel/GOAL.md", "$Rel/GOAL.th.md", "$Rel/PROMPT.md", "$Rel/PROMPT.th.md",
    "$Rel/README.md", "$Rel/README.th.md", "$Rel/verify.ps1", "$Rel/run-loop.ps1",
    "$Rel/tools/codex.sh", "$Rel/tools/agent-health.ps1", "$Rel/.gitignore", 'AGENTS.md', 'AGENTS.th.md'
) + @(Invoke-Git ls-files "$Rel/acceptance" auto-loop tests .github)
$Hashes = @{}
foreach ($f in $Protected) {
    if (-not (Test-Path $f)) { throw "protected file missing at start: $f" }
    $Hashes[$f] = (Get-FileHash $f).Hash
}
Write-Host "preflight: $($Protected.Count) protected files hashed; main at $MainSha"

# Allowed tools for the headless agent. Anything else is refused automatically.
$AllowedTools = @(
    'Read', 'Edit', 'Write', 'Glob', 'Grep',
    "Bash(bash $Rel/tools/codex.sh:*)",
    'Bash(git status:*)', 'Bash(git diff:*)', 'Bash(git log:*)', 'Bash(git show:*)',
    'Bash(git add:*)', 'Bash(git commit:*)', 'Bash(git rev-parse:*)', 'Bash(git ls-files:*)',
    'Bash(python:*)', 'Bash(node:*)', 'Bash(npm:*)', 'Bash(npx:*)',
    "Bash(pwsh -NoProfile -File $Rel/verify.ps1)", "Bash(pwsh -NoProfile -File $Rel/verify.ps1 -RegressionOnly)",
    'Bash(ls:*)', 'Bash(mkdir:*)', 'Bash(wc:*)', 'Bash(date:*)'
)
$DisallowedTools = @(
    'Bash(git add -A:*)', 'Bash(git add .:*)', 'Bash(git add --all:*)', 'Bash(git add -u:*)',
    'Bash(git commit -a:*)', 'Bash(git commit --amend:*)', 'Bash(git push:*)', 'Bash(git reset:*)',
    'Bash(git checkout:*)', 'Bash(git switch:*)', 'Bash(git rebase:*)', 'Bash(git stash:*)',
    'Bash(git clean:*)', 'Bash(git init:*)', 'Bash(npm publish:*)', 'Bash(npm login:*)',
    'Bash(npm config:*)', 'WebFetch', 'WebSearch'
)

$env:BASH_DEFAULT_TIMEOUT_MS = '1800000'
$env:BASH_MAX_TIMEOUT_MS = '1800000'

$State = Join-Path $LoopDir '.loop'
New-Item -ItemType Directory -Force $State | Out-Null

function Invoke-Verify {
    $out = & pwsh -NoProfile -File (Join-Path $LoopDir 'verify.ps1') 2>&1 | Out-String
    $code = $LASTEXITCODE
    "exit=$code  ($(Get-Date -Format s))`n$out" | Set-Content (Join-Path $State 'last-verify.txt') -Encoding utf8
    return $code
}

# Commit-message rules from PROMPT.md. Returns a list of problems (empty = fine).
function Test-CommitMessage([string]$Sha) {
    $problems = @()
    $subject = (Invoke-Git log -1 --format=%s $Sha | Out-String).Trim()
    $body = (Invoke-Git log -1 --format=%b $Sha | Out-String)
    if ($subject -notmatch '\(Work \d{3,}\)$') { $problems += 'subject does not end with (Work NNN)' }
    $core = ($subject -replace '\s*\(Work \d+\)$', '').Trim()
    if (@($core -split '\s+' | Where-Object { $_ }).Count -lt 6) { $problems += 'subject has fewer than six words' }
    if ($core -match '(?i)\b(auto[- ]?(loop)?[- ]?\d+|iteration[- ]?\d+|iter[- ]?\d+|wip)\b') { $problems += 'subject names the loop or a counter' }
    if ($core -match '(?i)^(update|fix|changes|misc|auto[- ]?loop)\.?$') { $problems += 'subject is a generic word' }
    $lines = @($body -split "`n" | Where-Object { $_.Trim() })
    if ($lines.Count -lt 4) { $problems += 'body has fewer than four non-empty lines' }
    foreach ($key in 'Summary:', 'Changes:', 'Validation:') {
        if ($body -notmatch [regex]::Escape($key)) { $problems += "body lacks '$key'" }
    }
    return $problems
}

function Assert-Guards([string]$StartHead, [string]$Before) {
    foreach ($f in $Protected) {
        if (-not (Test-Path $f) -or (Get-FileHash $f).Hash -ne $Hashes[$f]) {
            throw "protected file changed: $f - loop stopped (inspect with git diff / git log)"
        }
    }
    $touched = @(Invoke-Git diff --name-only $StartHead HEAD) | Where-Object { $_ -in $Protected }
    if ($touched) { throw "a commit touched protected files: $($touched -join ', ') - loop stopped" }
    $now = (Invoke-Git rev-parse --abbrev-ref HEAD | Out-String).Trim()
    if ($now -ne $Branch) { throw "branch changed to '$now' - loop stopped" }
    & git merge-base --is-ancestor $StartHead HEAD
    if ($LASTEXITCODE -ne 0) { throw "history was rewritten (start head is no longer an ancestor) - loop stopped" }
    if ((Invoke-Git rev-parse main | Out-String).Trim() -ne $MainSha) { throw "main moved - loop stopped" }
    foreach ($sha in @(Invoke-Git rev-list "$Before..HEAD")) {
        if (-not $sha) { continue }
        $bad = Test-CommitMessage $sha
        if ($bad) {
            $msg = "commit $($sha.Substring(0,7)) breaks the commit-message rules: $($bad -join '; ')"
            Add-Content (Join-Path $State 'history.txt') "STOPPED: $msg  $(Get-Date -Format s)"
            throw "$msg - loop stopped (write a follow-up commit or ask a human; history is not rewritten)"
        }
    }
}

if ($PreflightOnly) {
    $code = Invoke-Verify
    Write-Host "preflight complete; verify exit=$code (see $Rel/.loop/last-verify.txt). No agent was started."
    exit 0
}

# Work 301: prove the headless agent can log in before spending ~10 minutes on verify.
$probe = 'Reply with the single word OK.' | claude -p --max-turns 1 2>&1 | Out-String
$why = Get-AgentFailureReason -Output $probe -ExitCode $LASTEXITCODE
if ($why) {
    Add-Content (Join-Path $State 'history.txt') "STOPPED: preflight agent probe: $why  $(Get-Date -Format s)"
    Write-Host "preflight agent probe failed: $why`n$probe" -ForegroundColor Red
    exit 5
}
Write-Host 'preflight: agent probe answered'

$StartHead = (Invoke-Git rev-parse HEAD | Out-String).Trim()
if ((Invoke-Verify) -eq 0){ Write-Host 'verify already passes - nothing to do'; exit 0 }

$deadline = (Get-Date).AddHours($MaxHours)
$history = Join-Path $State 'history.txt'
for ($i = 1; $i -le $MaxIterations; $i++) {
    if (Test-Path (Join-Path $LoopDir 'STOP')) { Write-Host 'STOP file found - stopping'; exit 2 }
    if ((Get-Date) -gt $deadline) { Write-Host 'time budget reached - stopping'; exit 2 }

    Write-Host "`n=== iteration $i / $MaxIterations   $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" -ForegroundColor Cyan
    $before = (Invoke-Git rev-parse HEAD | Out-String).Trim()
    $log = Join-Path $State ('iter-{0:D3}.log' -f $i)
    $prompt = (Get-Content (Join-Path $LoopDir 'PROMPT.md') -Raw) +
        "`n`n---`nLoop context: iteration $i of $MaxIterations, branch $Branch, HEAD $before."
    $prompt | claude -p --permission-mode acceptEdits --max-turns $MaxTurnsPerIteration `
        --allowedTools @AllowedTools --disallowedTools @DisallowedTools 2>&1 | Tee-Object -FilePath $log
    $agentExit = $LASTEXITCODE

    Assert-Guards $StartHead $before
    $after = (Invoke-Git rev-parse HEAD | Out-String).Trim()
    $dirty = Invoke-Git status --porcelain
    # Work 301: an iteration that did nothing because the agent could not run stops the loop.
    if ($after -eq $before -and -not $dirty) {
        $why = Get-AgentFailureReason -Output (Get-Content $log -Raw) -ExitCode $agentExit
        if ($why) {
            Add-Content $history "STOPPED: iteration ${i}: $why  $(Get-Date -Format s)"
            Write-Host "agent could not work in iteration ${i}: $why" -ForegroundColor Red
            exit 5
        }
    }
    $code = Invoke-Verify
    $line = "iter=$i head=$after commits=$((Invoke-Git rev-list --count "$before..$after" | Out-String).Trim()) dirty=$([bool]$dirty) verify=$code  $(Get-Date -Format s)"
    Add-Content $history $line
    Write-Host $line

    if (Test-Path (Join-Path $LoopDir 'BLOCKED')) {
        Write-Host "agent wrote $Rel/BLOCKED - a human decision is needed:" -ForegroundColor Yellow
        Get-Content (Join-Path $LoopDir 'BLOCKED')
        exit 4
    }
    if ($code -eq 0 -and -not $dirty) { Write-Host "goal met - verify passed on a clean tree in iteration $i" -ForegroundColor Green; exit 0 }
    if ($code -eq 0) { Write-Host 'verify passed but the tree has uncommitted changes - next iteration must record and commit them' -ForegroundColor Yellow }
}

Write-Host "iteration budget reached and the goal is not met - see $Rel/progress.md and $Rel/.loop/" -ForegroundColor Yellow
exit 1
