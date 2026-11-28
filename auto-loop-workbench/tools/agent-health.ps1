<#
  Agent health check for the workbench loop (Work 301).
  Bug report: docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md
  Protected: the loop stops if this file changes.

  Get-AgentFailureReason returns a short reason when the output and exit code of
  `claude -p` show that the agent could not work (login, usage limit, crash), and
  an empty string when the agent looks healthy.
#>
function Get-AgentFailureReason {
    param(
        [AllowEmptyString()][string]$Output = '',
        [int]$ExitCode = 0
    )
    $text = if ($null -eq $Output) { '' } else { $Output }
    $login = @(
        'Failed to authenticate', 'OAuth session expired', 'OAuth token has expired',
        'Invalid API key', 'Not logged in', 'Please run /login', 'authentication_error'
    )
    foreach ($p in $login) {
        if ($text -match [regex]::Escape($p)) { return "agent login failed ('$p') - run claude, then /login, and restart the loop" }
    }
    $limit = @('usage limit reached', 'rate_limit_error', 'Credit balance is too low')
    foreach ($p in $limit) {
        if ($text -match [regex]::Escape($p)) { return "agent hit a usage or rate limit ('$p') - restart the loop after the limit resets" }
    }
    if ($ExitCode -ne 0) { return "agent exited with code $ExitCode - see the iteration log" }
    return ''
}
