<#
  Codex lead mode for the workbench loop (Work 307).
  Protected: the loop stops if this file changes.

  When Claude is out of quota, the runner gives the iteration to Codex. Codex cannot
  write .git inside its sandbox, so it asks the runner to commit by writing
    auto-loop-workbench/.loop/codex-commit/files.txt   (one repository-relative path per line)
    auto-loop-workbench/.loop/codex-commit/message.txt (the full commit message)
  The runner checks the request with Test-CodexCommitRequest and the commit-message lint,
  runs verify.ps1 -RegressionOnly, stages exactly those files and commits.
#>

function Get-CodexLeadAddendum {
    param([string]$Rel = 'auto-loop-workbench', [string]$Feedback = '')
    $text = @"

---
## Codex lead mode (runner note, Work 307)

You are Codex, running this iteration as the lead agent because Claude is out of
quota. Follow the procedure above with these differences:

- You do the whole work item yourself: plan, code, tests, work logs, progress.
- You cannot run git add or git commit (.git is read-only in your sandbox) and you
  must not try. When the work item is complete and its focused tests pass, request
  the commit by writing two files:
  - $Rel/.loop/codex-commit/files.txt: every file of this work item, one
    repository-relative path per line (forward slashes), nothing else.
  - $Rel/.loop/codex-commit/message.txt: the full commit message following
    "Commit messages" above (subject ending in "(Work NNN)", body with Summary:,
    Changes:, Validation:, and "Done by: Codex (lead mode; Claude out of quota)").
  The runner checks the list (only changed, not ignored, not protected files) and
  the message, runs verify.ps1 -RegressionOnly, and commits only if all pass.
- Run the focused tests yourself with python, node or npm. Do not run the full
  verify.ps1 (the runner does that).
- No network: never install packages. If the next plan item needs a new package,
  record the exact package and version in progress.md under "Needs a human
  decision" and take the next item that does not need it.
- Do not edit protected files (the loop's own files, existing tests, AGENTS*.md,
  .github/, auto-loop/), physics or simulation models, or private/.
- If a human decision is needed, write $Rel/BLOCKED with the question.
"@
    if ($Feedback) { $text += "`n- Runner feedback from the previous Codex lead iteration: $Feedback`n" }
    return $text
}

# Returns a list of problems with a commit request (empty = acceptable).
#   Files     paths requested by Codex
#   Changed   paths that git reports as modified, added or untracked
#   Protected paths the agent must never change
#   Ignored   requested paths that git check-ignore reports as ignored
function Test-CodexCommitRequest {
    param(
        [string[]]$Files = @(),
        [string[]]$Changed = @(),
        [string[]]$Protected = @(),
        [string[]]$Ignored = @()
    )
    $problems = @()
    $list = @($Files | ForEach-Object { ($_ -replace '\\', '/').Trim() } | Where-Object { $_ })
    if ($list.Count -eq 0) { return @('files.txt lists no files') }
    $changedSet = @($Changed | ForEach-Object { ($_ -replace '\\', '/').Trim() })
    $protectedSet = @($Protected | ForEach-Object { ($_ -replace '\\', '/').Trim() })
    $ignoredSet = @($Ignored | ForEach-Object { ($_ -replace '\\', '/').Trim() })
    foreach ($f in $list) {
        if ($f -match '(^|/)\.\.(/|$)' -or $f -match '^[A-Za-z]:' -or $f.StartsWith('/')) { $problems += "path is not repository-relative: $f"; continue }
        if ($f -match '^\.git(/|$)') { $problems += "path is inside .git: $f"; continue }
        if ($f -in $protectedSet) { $problems += "protected file: $f" }
        if ($f -in $ignoredSet) { $problems += "ignored file: $f" }
        if ($f -notin $changedSet) { $problems += "file has no change to commit: $f" }
    }
    return $problems
}
