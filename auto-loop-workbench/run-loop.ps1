<#
  Claude + Codex autonomous loop for the Formula Ultimate Workbench goal (Work 300).
  Adapted from auto-loop/run-loop.ps1 (Work 148). Protected: the loop stops if this file changes.

  Usage (from anywhere):
    pwsh -File auto-loop-workbench/run-loop.ps1 [-MaxIterations 20] [-MaxHours 8] [-MaxTurnsPerIteration 150]
                                                [-Branch loop/workbench-ui] [-PreflightOnly]
  Stop:  create auto-loop-workbench/STOP (checked before each iteration and every minute
         while waiting) or press Ctrl+C.
  Agents (Work 307): Claude leads. While Claude is out of quota, Codex leads and the runner
  commits for it after checking its request and running verify -RegressionOnly. While both
  are out, the runner waits for the earliest reset (time budget extended by the wait).
  Exit codes: 0 goal met, 1 iteration budget, 2 STOP or time budget, 4 BLOCKED,
  5 no agent can run (login or crash), 6 wait beyond -MaxWaitHours or no progress.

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
    [double]$MaxWaitHours = 168,
    [switch]$PreflightOnly
)

$ErrorActionPreference = 'Stop'
$LoopDir = $PSScriptRoot
. (Join-Path $LoopDir 'tools/agent-health.ps1')
. (Join-Path $LoopDir 'tools/codex-lead.ps1')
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
    "$Rel/tools/codex.sh", "$Rel/tools/agent-health.ps1", "$Rel/tools/codex-lead.ps1", "$Rel/.gitignore", 'AGENTS.md', 'AGENTS.th.md'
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
    $subject = (Invoke-Git log -1 --format=%s $Sha | Out-String).Trim()
    $body = (Invoke-Git log -1 --format=%b $Sha | Out-String)
    return @(Test-CommitMessageText -Subject $subject -Body $body)
}

# Work 307: the same rules on message text, so a Codex commit request is checked before the runner commits.
function Test-CommitMessageText([string]$Subject, [string]$Body) {
    $problems = @()
    $subject = $Subject
    $body = $Body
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

# ---- agents: preflight probes (Work 301), failover and wait-and-resume (Work 307) ----
$history = Join-Path $State 'history.txt'
function Write-History([string]$Text) { Add-Content $history "$Text  $(Get-Date -Format s)" }

$Agents = @{
    claude = @{ Name = 'claude'; BlockedUntil = [datetime]::MinValue; Unavailable = $false; Why = '' }
    codex  = @{ Name = 'codex';  BlockedUntil = [datetime]::MinValue; Unavailable = $false; Why = '' }
}
function Set-AgentFailure([string]$Name, [string]$Kind, [string]$Text, [string]$Where) {
    $a = $Agents[$Name]
    $why = Get-AgentFailureReason -Output $Text -ExitCode 1
    switch ($Kind) {
        'limit' {
            $a.BlockedUntil = Get-AgentRetryAt -Output $Text
            $a.Why = $why
            Write-History "AGENT-LIMIT: $Name at ${Where}: $why; retry after $($a.BlockedUntil.ToString('s', [cultureinfo]::InvariantCulture))"
            Write-Host "$Name is out of quota ($why) - retry after $($a.BlockedUntil.ToString('yyyy-MM-dd HH:mm', [cultureinfo]::InvariantCulture))" -ForegroundColor Yellow
        }
        'login' {
            $a.Unavailable = $true
            $a.Why = $why
            Write-History "AGENT-LOGIN: $Name at ${Where}: $why; not used for the rest of this run"
            Write-Host "$Name cannot log in ($why) - not used for the rest of this run" -ForegroundColor Red
        }
        default {
            $a.Unavailable = $true
            $a.Why = "probe failed: $why"
            Write-History "AGENT-DOWN: $Name at ${Where}: $why; not used for the rest of this run"
            Write-Host "$Name probe failed ($why) - not used for the rest of this run" -ForegroundColor Red
        }
    }
}
function Test-AgentReady([string]$Name) {
    $a = $Agents[$Name]
    return (-not $a.Unavailable) -and ((Get-Date) -ge $a.BlockedUntil)
}
# tools/codex.sh writes this file when Codex reports a usage or rate limit during a Claude iteration.
$CodexLimitFile = Join-Path $State 'codex-limit.txt'
function Read-CodexLimitFile {
    if (Test-Path $CodexLimitFile) {
        $t = Get-Content $CodexLimitFile -Raw
        Remove-Item $CodexLimitFile -Force
        Set-AgentFailure 'codex' 'limit' $t 'tools/codex.sh'
    }
}

$probeText = 'Reply with the single word OK.'
$out = $probeText | claude -p --max-turns 1 2>&1 | Out-String
$kind = Get-AgentFailureKind -Output $out -ExitCode $LASTEXITCODE
if ($kind) { Set-AgentFailure 'claude' $kind $out 'preflight' } else { Write-Host 'preflight: claude probe answered' }
$out = $probeText | codex exec --sandbox read-only - 2>&1 | Out-String
$kind = Get-AgentFailureKind -Output (Get-OutputTail $out) -ExitCode $LASTEXITCODE
if ($kind) { Set-AgentFailure 'codex' $kind (Get-OutputTail $out) 'preflight' } else { Write-Host 'preflight: codex probe answered' }
if ($Agents.claude.Unavailable -and $Agents.codex.Unavailable) {
    Write-History "STOPPED: preflight: no agent can run (claude: $($Agents.claude.Why); codex: $($Agents.codex.Why))"
    Write-Host 'no agent can run - log the agents in again and restart the loop' -ForegroundColor Red
    exit 5
}

# ---- Codex lead mode: the runner commits on Codex's behalf (Work 307) ----
$CommitReq = Join-Path $State 'codex-commit'
function Get-ChangedPaths {
    $paths = @()
    foreach ($l in @(& git status --porcelain -uall 2>$null)) {
        if (-not $l) { continue }
        $p = $l.Substring(3)
        if ($p -match ' -> ') { $p = ($p -split ' -> ')[-1] }
        $paths += $p.Trim('"')
    }
    return $paths
}
function Invoke-CodexCommitRequest {
    # Returns '' after a successful commit, otherwise the reason nothing was committed.
    $filesTxt = Join-Path $CommitReq 'files.txt'
    $msgTxt = Join-Path $CommitReq 'message.txt'
    if (-not (Test-Path $filesTxt) -or -not (Test-Path $msgTxt)) { return 'no commit request was written (files.txt and message.txt)' }
    $files = @(Get-Content $filesTxt | ForEach-Object { ($_ -replace '\\', '/').Trim() } | Where-Object { $_ })
    $ignored = @()
    if ($files) { $ignored = @(& git check-ignore -- @files 2>$null | ForEach-Object { $_ -replace '\\', '/' }) }
    $problems = @(Test-CodexCommitRequest -Files $files -Changed (Get-ChangedPaths) -Protected $Protected -Ignored $ignored)
    $msg = Get-Content $msgTxt -Raw
    $msgLines = @($msg -split "`r?`n")
    $problems += @(Test-CommitMessageText -Subject $msgLines[0].Trim() -Body (($msgLines | Select-Object -Skip 1) -join "`n"))
    if (@(& git diff --cached --name-only)) { $problems += 'the index already has staged changes' }
    if ($problems) { return "commit request rejected: $($problems -join '; ')" }
    & pwsh -NoProfile -File (Join-Path $LoopDir 'verify.ps1') -RegressionOnly *> (Join-Path $State 'last-regression.txt')
    if ($LASTEXITCODE -ne 0) { return "verify.ps1 -RegressionOnly failed (exit $LASTEXITCODE, see $Rel/.loop/last-regression.txt)" }
    & git add -- @files
    if ($LASTEXITCODE -ne 0) { return 'git add failed' }
    $staged = @(& git diff --cached --name-only)
    $extra = @($staged | Where-Object { $_ -notin $files })
    & git diff --cached --check *> $null
    $whitespace = $LASTEXITCODE -ne 0
    if ($extra -or $whitespace) {
        & git restore --staged -- @staged
        if ($extra) { return "staging picked up unrequested files: $($extra -join ', ')" }
        return 'git diff --cached --check found whitespace errors'
    }
    & git commit -q -F $msgTxt
    if ($LASTEXITCODE -ne 0) { & git restore --staged -- @staged; return 'git commit failed' }
    Move-Item $CommitReq (Join-Path $State ("codex-commit-done-{0}" -f (Get-Date -Format 'yyyyMMdd-HHmmss')))
    Write-History "RUNNER-COMMIT: $((Invoke-Git rev-parse --short HEAD | Out-String).Trim()) for Codex"
    return ''
}

$StartHead = (Invoke-Git rev-parse HEAD | Out-String).Trim()
if ((Invoke-Verify) -eq 0) { Write-Host 'verify already passes - nothing to do'; exit 0 }

$deadline = (Get-Date).AddHours($MaxHours)
$codexFeedback = ''
$idleAttempts = 0
for ($i = 1; $i -le $MaxIterations; $i++) {
    if (Test-Path (Join-Path $LoopDir 'STOP')) { Write-Host 'STOP file found - stopping'; exit 2 }
    if ((Get-Date) -gt $deadline) { Write-Host 'time budget reached - stopping'; exit 2 }
    Read-CodexLimitFile

    # Pick the agent: Claude leads; Codex takes over while Claude is out; wait when both are out.
    $agent = if (Test-AgentReady 'claude') { 'claude' } elseif (Test-AgentReady 'codex') { 'codex' } else { '' }
    if (-not $agent) {
        if ($Agents.claude.Unavailable -and $Agents.codex.Unavailable) {
            Write-History 'STOPPED: no agent can run (both unavailable for this run)'
            Write-Host 'no agent can run - see history.txt' -ForegroundColor Red
            exit 5
        }
        $until = @($Agents.Values | Where-Object { -not $_.Unavailable } | ForEach-Object { $_.BlockedUntil } | Sort-Object)[0]
        $span = $until - (Get-Date)
        if ($span.TotalHours -gt $MaxWaitHours) {
            Write-History "STOPPED: next agent reset $($until.ToString('s', [cultureinfo]::InvariantCulture)) is beyond -MaxWaitHours $MaxWaitHours"
            Write-Host "both agents are out until $($until.ToString('yyyy-MM-dd HH:mm', [cultureinfo]::InvariantCulture)), beyond -MaxWaitHours - stopping" -ForegroundColor Yellow
            exit 6
        }
        Write-History "WAIT: both agents out of quota; sleeping until $($until.ToString('s', [cultureinfo]::InvariantCulture))"
        Write-Host "both agents are out of quota - waiting until $($until.ToString('yyyy-MM-dd HH:mm', [cultureinfo]::InvariantCulture)) (create $Rel/STOP to stop)" -ForegroundColor Yellow
        $slept = Get-Date
        while ((Get-Date) -lt $until) {
            if (Test-Path (Join-Path $LoopDir 'STOP')) { Write-Host 'STOP file found - stopping'; exit 2 }
            Start-Sleep -Seconds 60
        }
        $deadline = $deadline + ((Get-Date) - $slept)
        Write-History "RESUME: waited $([int]((Get-Date) - $slept).TotalMinutes) min; time budget extended to $($deadline.ToString('s', [cultureinfo]::InvariantCulture))"
        $i--; continue
    }
    if (++$idleAttempts -gt 50) { Write-History 'STOPPED: 50 agent attempts in a row made no progress'; exit 6 }

    Write-Host "`n=== iteration $i / $MaxIterations   agent=$agent   $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" -ForegroundColor Cyan
    $before = (Invoke-Git rev-parse HEAD | Out-String).Trim()
    $log = Join-Path $State ('iter-{0:D3}-{1}-{2}.log' -f $i, $agent, (Get-Date -Format 'HHmmss'))
    $prompt = (Get-Content (Join-Path $LoopDir 'PROMPT.md') -Raw) +
        "`n`n---`nLoop context: iteration $i of $MaxIterations, branch $Branch, HEAD $before, lead agent $agent."
    if ($agent -eq 'claude') {
        if (-not (Test-AgentReady 'codex')) {
            $prompt += "`nCodex is unavailable ($($Agents.codex.Why)) until $($Agents.codex.BlockedUntil.ToString('s', [cultureinfo]::InvariantCulture)). Do not call tools/codex.sh in this iteration; write the code yourself under the PROMPT step 6 exception and record it."
        }
        $prompt | claude -p --permission-mode acceptEdits --max-turns $MaxTurnsPerIteration `
            --allowedTools @AllowedTools --disallowedTools @DisallowedTools 2>&1 | Tee-Object -FilePath $log
    } else {
        if (Test-Path $CommitReq) { Remove-Item $CommitReq -Recurse -Force }
        New-Item -ItemType Directory -Force $CommitReq | Out-Null
        $prompt += Get-CodexLeadAddendum -Rel $Rel -Feedback $codexFeedback
        $prompt | codex exec --sandbox workspace-write - 2>&1 | Tee-Object -FilePath $log
    }
    $agentExit = $LASTEXITCODE

    Assert-Guards $StartHead $before
    Read-CodexLimitFile
    $tail = Get-OutputTail (Get-Content $log -Raw)
    $changed = ((Invoke-Git rev-parse HEAD | Out-String).Trim() -ne $before) -or [bool](Invoke-Git status --porcelain)
    $kind = Get-AgentFailureKind -Output $tail -ExitCode $agentExit
    # A productive iteration that exited cleanly is never treated as a failure because of words in its summary.
    if ($changed -and $agentExit -eq 0) { $kind = '' }
    if ($changed -and $kind -eq 'crash') { $kind = '' }
    if ($kind -eq 'crash') {
        Write-History "STOPPED: iteration ${i}: $agent $(Get-AgentFailureReason -Output $tail -ExitCode $agentExit)"
        Write-Host "agent could not work in iteration ${i}: $(Get-AgentFailureReason -Output $tail -ExitCode $agentExit)" -ForegroundColor Red
        exit 5
    }
    if ($kind) {
        Set-AgentFailure $agent $kind $tail "iteration $i"
        if (-not $changed) { $i--; continue }
        Write-Host "$agent stopped mid-iteration; its uncommitted work is left for the next agent" -ForegroundColor Yellow
    }

    if ($agent -eq 'codex' -and -not $kind) {
        $codexFeedback = Invoke-CodexCommitRequest
        if ($codexFeedback) {
            Write-History "CODEX-COMMIT-REJECTED: iteration ${i}: $codexFeedback"
            Write-Host "runner did not commit Codex's work: $codexFeedback" -ForegroundColor Yellow
        }
    }

    $after = (Invoke-Git rev-parse HEAD | Out-String).Trim()
    $dirty = Invoke-Git status --porcelain
    if ($after -ne $before) { $idleAttempts = 0 }
    $code = Invoke-Verify
    $line = "iter=$i agent=$agent head=$after commits=$((Invoke-Git rev-list --count "$before..$after" | Out-String).Trim()) dirty=$([bool]$dirty) verify=$code  $(Get-Date -Format s)"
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
