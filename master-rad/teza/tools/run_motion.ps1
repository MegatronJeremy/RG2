# The motion re-measure (motion_run.py) on the Windows GPU machine:
#
#   git pull; powershell -ExecutionPolicy Bypass -File master-rad/teza/tools/run_motion.ps1 -EngineRef <branch>
#
# Builds the engine at <branch> of its repository, runs the alignment gate and two measurement runs, and
# commits the new folder under teza/gpu-runs/ (only that) to a new branch thesis-motion-run-<time>. A failed gate
# is pushed too, so that its numbers can be read. Ends on main with the pinned engine, unless the clone was not
# on main: then it is left as it was.
# ASCII only: Windows PowerShell 5.1 reads a file without a BOM as ANSI.
param([Parameter(Mandatory = $true)][string]$EngineRef)

$ErrorActionPreference = 'Stop'
$Branch = 'thesis-motion-run'

$Tools = $PSScriptRoot
$Teza = (Resolve-Path (Join-Path $Tools '..')).Path
$Root = (Resolve-Path (Join-Path $Tools '../../..')).Path
$Engine = Join-Path $Root 'master-rad/Snowstorm-Engine'
$script:Current = 'start'

# PowerShell carries on after a native command fails, so every one of them goes through here.
function Step([string]$Name, [scriptblock]$Command) {
    $script:Current = $Name
    Write-Host "`n=== $Name ==="
    # git reports progress on stderr, which 'Stop' turns into an error when the output is redirected.
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = $null
    & $Command
    if ($null -eq $global:LASTEXITCODE) { throw 'the command did not run' }
    if ($global:LASTEXITCODE -ne 0) { throw "exit code $global:LASTEXITCODE" }
}

$exit = 1
$cleanup = $false
try {
    Set-Location $Root
    $script:Current = 'check the current branch'
    if ("$(git rev-parse --abbrev-ref HEAD)" -ne 'main') { throw 'switch this clone to main and start again' }
    $cleanup = $true
    Step 'update this repository' { git pull --ff-only }
    Step 'check out the pinned engine' { git submodule update --init --recursive }
    Set-Location $Engine
    Step 'fetch the engine branch' { git fetch origin $EngineRef }
    Step 'check out the engine branch' { git checkout --detach FETCH_HEAD }
    if (-not (Test-Path 'build/Snowstorm.sln')) {
        Step 'configure the engine (first time: slow)' { py Scripts/Generate-Solution.py }
    } else {
        Step 'configure the engine' { cmake -S . -B build }
    }
    Step 'build the engine' { cmake --build build --config Debug }
    # Fills the cold shader cache (engine #542), as in run_gpu.ps1. Result and exit code are ignored.
    Write-Host "`n=== warm-up (result ignored) ==="
    & { $ErrorActionPreference = 'Continue'; py Scripts/quality-bench.py --fresh-ref }

    # An earlier failed run may have left an untracked folder: only this run's files are committed.
    Set-Location $Teza
    $before = @(git ls-files --others --exclude-standard -- gpu-runs)

    Set-Location $Tools
    $script:Current = 'measure'
    & { $ErrorActionPreference = 'Continue'; py motion_run.py }
    $exit = $LASTEXITCODE
    if ($exit -ne 0 -and $exit -ne 3) { throw "exit code $exit" }

    Set-Location $Teza
    $new = @(git ls-files --others --exclude-standard -- gpu-runs | Where-Object { $before -notcontains $_ })
    if (-not $new) { throw 'no result files' }
    Step 'fetch' { git fetch --prune origin }
    Step 'create the result branch' { git switch -c "$Branch-$(Get-Date -Format yyyyMMdd-HHmm)" }
    Step 'stage results' { git add -- $new }
    Step 'commit' { git commit -q -m 'Motion re-measure results' }
    Step 'push' { git push -u origin HEAD }
} catch {
    Write-Host "`nFAILED at step: $script:Current"
    Write-Host "$_"
    $exit = 1
} finally {
    if ($cleanup) {
        $ErrorActionPreference = 'Continue'
        Set-Location $Root
        git switch main
        git submodule update --init --recursive
    }
}
if ($exit -eq 3) { Write-Host "`nThe alignment gate FAILED; its report was pushed." }
exit $exit
