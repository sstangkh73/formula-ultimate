# The judge of "done" for the workbench goal: exit 0 = goal met, anything else = not yet.
# Protected: the loop stops if this file changes. Set by Work 300.
#
# Gate 1  material publication boundary (repository rule)
# Gate 2  the whole repository unittest suite (nothing may regress)
# Gate 3  HTTP API acceptance (auto-loop-workbench/acceptance)
# Gate 4  UI build and UI unit tests (ui/)
# Gate 5  UI end-to-end acceptance on installed Microsoft Edge (Playwright)
#
# -RegressionOnly runs Gates 1 and 2 only (the commit gate inside an iteration).

param([switch]$RegressionOnly)

$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root
Remove-Item Env:FU_ASSISTANT_PROVIDER -ErrorAction SilentlyContinue

Write-Host '== Gate 1: material publication boundary'
python scripts/validation/check_material_publication_boundary.py
if ($LASTEXITCODE -ne 0) { Write-Host "Gate 1 FAILED (exit $LASTEXITCODE)"; exit 1 }

Write-Host '== Gate 2: repository unittest suite'
python -m unittest discover -s tests
if ($LASTEXITCODE -ne 0) { Write-Host "Gate 2 FAILED (exit $LASTEXITCODE)"; exit 2 }

if ($RegressionOnly) { Write-Host 'REGRESSION GATES PASSED (1-2)'; exit 0 }

Write-Host '== Gate 3: workbench HTTP API acceptance'
python -m unittest discover -s auto-loop-workbench/acceptance -v
if ($LASTEXITCODE -ne 0) { Write-Host "Gate 3 FAILED (exit $LASTEXITCODE)"; exit 3 }

Write-Host '== Gate 4: UI build and unit tests'
if (-not (Test-Path 'ui/package.json')) { Write-Host 'Gate 4 FAILED: ui/package.json missing'; exit 4 }
npm --prefix ui run build
if ($LASTEXITCODE -ne 0) { Write-Host "Gate 4 FAILED: build (exit $LASTEXITCODE)"; exit 4 }
npm --prefix ui run test
if ($LASTEXITCODE -ne 0) { Write-Host "Gate 4 FAILED: unit tests (exit $LASTEXITCODE)"; exit 4 }

Write-Host '== Gate 5: UI end-to-end acceptance'
$e2e = Join-Path $Root 'ui/e2e-acceptance'
if (Test-Path $e2e) { Remove-Item -Recurse -Force $e2e }
Copy-Item -Recurse (Join-Path $PSScriptRoot 'acceptance/e2e') $e2e
$data = Join-Path $Root 'artifacts/workbench-e2e'
if (Test-Path $data) { Remove-Item -Recurse -Force $data }
Push-Location (Join-Path $Root 'ui')
try {
    npx playwright test --config e2e-acceptance/playwright.config.ts
    $code = $LASTEXITCODE
} finally { Pop-Location }
if ($code -ne 0) { Write-Host "Gate 5 FAILED (exit $code)"; exit 5 }

Write-Host 'ALL GATES PASSED'
exit 0
