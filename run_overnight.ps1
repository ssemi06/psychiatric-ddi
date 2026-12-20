# run_overnight.ps1 - unattended run4/run5/run6, stops at the first pass.
#
#   .\run_overnight.ps1
#
# Never touches run1/run2/run3 (the passing drafts). Never ships anything:
# a gate pass is not a correctness proof, so the decision waits for review.

$ErrorActionPreference = 'Continue'
$root = $PSScriptRoot
Set-Location $root

$stamp   = Get-Date -Format 'yyyyMMdd_HHmmss'
$logDir  = Join-Path $root 'report\overnight'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log     = Join-Path $logDir "overnight_$stamp.log"
$summary = Join-Path $logDir "overnight_$stamp.summary.txt"

function Write-Log($msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $msg
    Write-Host $line
    Add-Content -Path $log -Value $line -Encoding utf8
}

if (-not $env:UPSTAGE_API_KEY) {
    Write-Log 'ABORT: UPSTAGE_API_KEY is not set in this shell.'
    Write-Log 'Set it, then re-run:  $env:UPSTAGE_API_KEY = "<key>"'
    exit 2
}

# Guard: the passing drafts must survive whatever happens tonight.
$backup = Join-Path $root 'report\runs_passing_backup'
if (-not (Test-Path (Join-Path $backup 'run2.md'))) {
    Write-Log 'ABORT: report/runs_passing_backup/run2.md missing - refusing to start.'
    exit 2
}

Write-Log "log      -> $log"
Write-Log "backup   -> $backup (run2/run3 preserved)"
Write-Log 'plan     -> run4, run5, run6 sequentially; stop at the first pass.'

$results = @()
$winner  = $null

foreach ($id in 4, 5, 6) {
    Write-Log "=== run$id starting (--until-pass, max 5 attempts) ==="
    $t0 = Get-Date

    & python -u skill/run_solar_report.py --run-id $id --until-pass 2>&1 |
        Tee-Object -FilePath $log -Append

    $code = $LASTEXITCODE
    $mins = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)

    # Exit code is the primary signal; re-run the gate as an independent check.
    & .venv\Scripts\python.exe skill/validate_and_build.py `
        --input "report/runs/run$id.md" `
        --facts experiment/verified_facts.json `
        --output "report/runs/run$id.pdf" `
        --docx "report/runs/run$id.docx" `
        > (Join-Path $logDir "run$id.gate.txt") 2>&1
    $gate = $LASTEXITCODE

    $passed = ($code -eq 0) -and ($gate -eq 0)
    $results += [pscustomobject]@{ Run = "run$id"; Minutes = $mins; ExitCode = $code; Gate = $gate; Passed = $passed }
    Write-Log "=== run$id done in $mins min - exit=$code gate=$gate passed=$passed ==="

    if ($passed) {
        $winner = "run$id"
        Write-Log "run$id PASSED - stopping here, remaining runs skipped."
        break
    }
}

$lines = @()
$lines += "overnight batch $stamp"
$lines += ''
$lines += ($results | Format-Table -AutoSize | Out-String)
if ($winner) {
    $lines += "RESULT: $winner passed every gate."
    $lines += ''
    $lines += 'NOT shipped on purpose. A gate pass is not a correctness proof -'
    $lines += 'the earlier audit found a critical logic inversion in a draft that'
    $lines += 'passed every gate. Review the prose before --ship.'
} else {
    $lines += 'RESULT: no run passed. run2/run3 remain intact in report/runs_passing_backup/.'
}
$lines += ''
$lines += "full log: $log"

$lines | Set-Content -Path $summary -Encoding utf8
$lines | ForEach-Object { Write-Host $_ }
Write-Log "summary -> $summary"
