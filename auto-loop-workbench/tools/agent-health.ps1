<#
  Agent health checks for the workbench loop (Work 301, extended in Work 307).
  Bug report: docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md
  Protected: the loop stops if this file changes.

  Get-AgentFailureKind    -> 'login', 'limit', 'crash' or '' for the output and exit code
                             of `claude -p` or `codex exec`.
  Get-AgentFailureReason  -> a short human reason, or '' when the agent looks healthy.
  Get-AgentRetryAt        -> when to try an agent again after a 'limit' failure, parsed
                             from its message (local time), with a 30-minute default.
#>

$script:AgentLoginPatterns = @(
    'Failed to authenticate', 'OAuth session expired', 'OAuth token has expired',
    'Invalid API key', 'Not logged in', 'Please run /login', 'authentication_error',
    'Unauthorized: 401', '401 Unauthorized', 'token_expired', 'refresh_token_reused'
)
$script:AgentLimitPatterns = @(
    'usage limit reached', "hit your usage limit", 'hit your session limit', 'hit your limit',
    'session limit', 'weekly limit', 'rate_limit_error', 'rate limit exceeded', 'usage_limit_reached',
    'Credit balance is too low', 'insufficient_quota', 'quota exceeded', 'exceeded your current quota',
    '429 Too Many Requests', 'overloaded_error'
)

function Get-AgentFailureKind {
    param(
        [AllowEmptyString()][string]$Output = '',
        [int]$ExitCode = 0
    )
    $text = if ($null -eq $Output) { '' } else { $Output }
    foreach ($p in $script:AgentLoginPatterns) { if ($text -match [regex]::Escape($p)) { return 'login' } }
    foreach ($p in $script:AgentLimitPatterns) { if ($text -match [regex]::Escape($p)) { return 'limit' } }
    if ($ExitCode -ne 0) { return 'crash' }
    return ''
}

function Get-AgentFailureReason {
    param(
        [AllowEmptyString()][string]$Output = '',
        [int]$ExitCode = 0
    )
    $text = if ($null -eq $Output) { '' } else { $Output }
    foreach ($p in $script:AgentLoginPatterns) {
        if ($text -match [regex]::Escape($p)) { return "agent login failed ('$p') - log the agent in again (claude: /login; codex: codex login) and restart the loop" }
    }
    foreach ($p in $script:AgentLimitPatterns) {
        if ($text -match [regex]::Escape($p)) { return "agent hit a usage or rate limit ('$p')" }
    }
    if ($ExitCode -ne 0) { return "agent exited with code $ExitCode - see the iteration log" }
    return ''
}

# Last N non-empty lines: limit and login messages are printed at the end, so checking
# only the tail avoids matching words inside a long, productive transcript.
function Get-OutputTail {
    param([AllowEmptyString()][string]$Output = '', [int]$Lines = 15)
    if (-not $Output) { return '' }
    $all = @($Output -split "`r?`n" | Where-Object { $_.Trim() })
    if ($all.Count -le $Lines) { return ($all -join "`n") }
    return ($all[($all.Count - $Lines)..($all.Count - 1)] -join "`n")
}

function Get-NextClockTime {
    param([datetime]$Now, [int]$Hour, [int]$Minute)
    $t = $Now.Date.AddHours($Hour).AddMinutes($Minute)
    if ($t -le $Now) { $t = $t.AddDays(1) }
    return $t
}

function Get-AgentRetryAt {
    param(
        [AllowEmptyString()][string]$Output = '',
        [datetime]$Now = (Get-Date),
        [int]$DefaultMinutes = 30,
        [int]$MarginMinutes = 2
    )
    $text = if ($null -eq $Output) { '' } else { $Output }
    $margin = [timespan]::FromMinutes($MarginMinutes)

    # "try again in 2 hours 15 minutes", "try again in 3 days 4 hours", "in 45 min"
    $m = [regex]::Match($text, '(?i)(?:try again|retry|resets?)\s+in\s+((?:\d+\s*(?:days?|d|hours?|hrs?|h|minutes?|mins?|m|seconds?|secs?|s)\b[\s,and]*)+)')
    if ($m.Success) {
        $span = [timespan]::Zero
        foreach ($part in [regex]::Matches($m.Groups[1].Value, '(?i)(\d+)\s*(days?|d|hours?|hrs?|h|minutes?|mins?|m|seconds?|secs?|s)\b')) {
            $n = [int]$part.Groups[1].Value
            switch -Regex ($part.Groups[2].Value.ToLower()) {
                '^d' { $span += [timespan]::FromDays($n) }
                '^h' { $span += [timespan]::FromHours($n) }
                '^m' { $span += [timespan]::FromMinutes($n) }
                '^s' { $span += [timespan]::FromSeconds($n) }
            }
        }
        if ($span -gt [timespan]::Zero) { return $Now + $span + $margin }
    }

    # "resets 12:40am", "resets at 3pm", "try again at 3:05 PM", "resets 15:30"
    $m = [regex]::Match($text, '(?i)(?:resets?|try again|available again)(?:\s+at)?\s+(\d{1,2})(?::(\d{2}))?\s*([ap]\.?m\.?)?')
    if ($m.Success -and ($m.Groups[2].Success -or $m.Groups[3].Success)) {
        $h = [int]$m.Groups[1].Value
        $min = if ($m.Groups[2].Success) { [int]$m.Groups[2].Value } else { 0 }
        if ($m.Groups[3].Success) {
            $pm = $m.Groups[3].Value.ToLower().StartsWith('p')
            if ($h -eq 12) { $h = 0 }
            if ($pm) { $h += 12 }
        }
        if ($h -le 23 -and $min -le 59) { return (Get-NextClockTime -Now $Now -Hour $h -Minute $min) + $margin }
    }

    return $Now.AddMinutes($DefaultMinutes)
}
