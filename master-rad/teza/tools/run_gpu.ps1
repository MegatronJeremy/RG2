# The whole GPU run for the thesis (RX 9070 XT, Windows), stopping at the first failed step:
#
#   powershell -ExecutionPolicy Bypass -File master-rad/teza/tools/run_gpu.ps1
#
# Updates the clone, builds the engine, measures, and only when every step passed commits the results to
# the branch thesis-gpu-run in both repositories (engine: quality baselines; this one: tool results and
# figures) and pushes it. Safe to start again: it measures from the pinned engine commit each time and adds
# to an earlier thesis-gpu-run on origin without rewriting it.
# ASCII only: Windows PowerShell 5.1 reads a file without a BOM as ANSI.

$ErrorActionPreference = 'Stop'
$Branch = 'thesis-gpu-run'

$Tools = $PSScriptRoot
$Teza = (Resolve-Path (Join-Path $Tools '..')).Path
$Root = (Resolve-Path (Join-Path $Tools '../../..')).Path
$Engine = Join-Path $Root 'master-rad/Snowstorm-Engine'

$script:Current = 'start'
$script:Pushed = @()
$Skipped = @()

# PowerShell carries on after a native command fails, so every one of them goes through here.
function Step([string]$Name, [scriptblock]$Command) {
    $script:Current = $Name
    Write-Host "`n=== $Name ==="
    # git reports progress on stderr, which 'Stop' turns into an error when the output is redirected.
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = $null
    & $Command
    # Still null: the program never started (not installed, not on PATH).
    if ($null -eq $global:LASTEXITCODE) { throw 'the command did not run' }
    if ($global:LASTEXITCODE -ne 0) { throw "exit code $global:LASTEXITCODE" }
}

# For git commands that answer yes (0) or no (1).
function Test-Git([string[]]$GitArgs) {
    $script:Current = "git $GitArgs"
    $global:LASTEXITCODE = $null
    & git @GitArgs | Out-Null
    if ($global:LASTEXITCODE -ne 0 -and $global:LASTEXITCODE -ne 1) { throw "exit code $global:LASTEXITCODE" }
    return $global:LASTEXITCODE -eq 0
}

# Commits $Paths of the repository in the current folder on $Branch.
function Save-Results([string]$Repo, [string[]]$Paths, [string]$Message) {
    Step "${Repo}: fetch" { git fetch --prune origin }
    # Unstages only (file contents stay), so that nothing but $Paths goes into the commit.
    Step "${Repo}: unstage" { git reset -q }
    Step "${Repo}: create branch $Branch" { git switch -C $Branch }
    $remote = "refs/remotes/origin/$Branch"
    # An earlier run already pushed: commit on top of it, so that the push needs no force.
    if ((Test-Git 'rev-parse', '--verify', '--quiet', $remote) -and
        -not (Test-Git 'merge-base', '--is-ancestor', $remote, 'HEAD')) {
        Step "${Repo}: continue the earlier $Branch" { git reset -q --soft $remote }
    }
    Step "${Repo}: stage results" { git add -- $Paths }
    if (Test-Git 'diff', '--cached', '--quiet') {
        Write-Host "${Repo}: results are identical to what is already committed."
    } else {
        Step "${Repo}: commit" { git commit -q -m $Message }
    }
}

try {
    Set-Location $Root
    $script:Current = 'check the current branch'
    $on = "$(git rev-parse --abbrev-ref HEAD)"
    if ($on -eq $Branch) {
        Step 'return to main' { git switch main }
    } elseif ($on -ne 'main') {
        throw "this clone is on '$on'; switch to main and start again"
    }
    Step 'update this repository' { git pull --ff-only }
    Step 'check out the pinned engine' { git submodule update --init --recursive }

    # Fails in seconds where thesis_shots.py would fail after the long measurements.
    $script:Current = 'check the figure crops'
    Set-Location $Tools
    if (-not (Test-Path 'check_shot_crops.py')) {
        throw 'check_shot_crops.py is missing: RG2 PR #37 is not on main yet, and thesis_shots.py needs it'
    }
    Step 'check the figure crops (no GPU)' { py check_shot_crops.py }

    Set-Location $Engine
    if (-not (Test-Path 'build/Snowstorm.sln')) {
        Step 'configure the engine (first time: slow)' { py Scripts/Generate-Solution.py }
    }
    Step 'build the engine' { cmake --build build --config Debug }
    # Fills the cold shader cache: at the pinned engine a capture does not wait for shader compiles, so the
    # first one can miss the pass under test (engine #542). Not a Step: its result and exit code are ignored.
    Write-Host "`n=== warm-up (result ignored) ==="
    & { $ErrorActionPreference = 'Continue'; py Scripts/quality-bench.py --fresh-ref }
    Step 'quality-bench' { py Scripts/quality-bench.py --update-baseline --fresh-ref }
    Step 'quality-motion' { py Scripts/quality-motion.py --update-baseline --fresh-ref }

    Set-Location $Tools
    foreach ($tool in 'raycount_denoise_sweep.py', 'halfres_sweep.py', 'exposure_check.py', 'thesis_shots.py') {
        Step $tool { py $tool }
    }
    # Print and comparison figures derived from the new captures. In this order: gen_en_print_figures.py
    # copies what the two Serbian generators write.
    foreach ($tool in 'sr_print_figures.py', 'gen_sr_print_figures.py', 'gen_en_print_figures.py',
            'gen_flip_compare.py') {
        Step $tool { py $tool }
    }
    # reflection_denoise_ab.py reuses quality-motion's path-traced references, so it stays after it.
    foreach ($tool in 'repeatability_floors.py', 'reflection_denoise_ab.py') {
        if (Test-Path $tool) {
            Step $tool { py $tool }
        } else {
            Write-Host "`nSKIPPED: $tool is not on main yet (RG2 PR #41)."
            $Skipped += $tool
        }
    }

    # Everything passed. Commit both repositories before pushing either.
    Set-Location $Engine
    Save-Results 'engine' @('Scripts/quality-baseline', 'Scripts/quality-motion-baseline') 'Quality baselines, 9070 XT'
    Set-Location $Teza
    Save-Results 'thesis' @('tools/*.json', 'latex/figures', 'latex-sr/figures', 'latex-sr/data') 'Thesis GPU results, 9070 XT'

    Set-Location $Engine
    Step 'push the engine branch' { git push -u origin $Branch }
    $script:Pushed += 'engine'
    Set-Location $Teza
    Step 'push the thesis branch' { git push -u origin $Branch }
} catch {
    Write-Host "`nFAILED at step: $script:Current"
    Write-Host "$_"
    if ($script:Current -like 'push*') {
        Write-Host "The results are committed. Pushed so far: $(if ($script:Pushed) { $script:Pushed } else { 'nothing' })."
        Write-Host "Retry without measuring again: run 'git push -u origin $Branch' in"
        if (-not $script:Pushed) { Write-Host "  $Engine" }
        Write-Host "  $Root"
    } else {
        Write-Host 'Nothing was pushed. Fix the cause and start the script again.'
    }
    exit 1
}

Write-Host "`nDONE: pushed branch $Branch in the engine and in the thesis repository."
if ($Skipped) { Write-Host "Not run, not on main yet: $($Skipped -join ', ')" }
exit 0
