param(
    [switch]$IncludeReviewFirst,
    [switch]$DryRun,
    [switch]$Json,
    [string]$Journal,
    [string]$FixtureDir,
    [string]$Root,
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$defaultRepoRoot = Split-Path -Parent $scriptDir
$dataRoot = if ($Root) { (Resolve-Path $Root).Path } else { $defaultRepoRoot }
Set-Location $defaultRepoRoot

$env:PYTHONPATH = (Join-Path $defaultRepoRoot "src")

$argsList = @("-m", "sidetector.cli", "--root", $dataRoot)
if ($IncludeReviewFirst) { $argsList += "--include-review-first" }
if ($DryRun) { $argsList += "--dry-run" }
if ($Json) { $argsList += "--json" }
if ($Journal) { $argsList += @("--journal", $Journal) }
if ($FixtureDir) { $argsList += @("--fixture-dir", $FixtureDir) }

Write-Host "[sidetector] code root: $defaultRepoRoot"
Write-Host "[sidetector] data root: $dataRoot"
Write-Host "[sidetector] command: $PythonExe $($argsList -join ' ')"

& $PythonExe @argsList
$exitCode = $LASTEXITCODE

if ($exitCode -ne 0) {
    throw "sidetector run failed with exit code $exitCode"
}
