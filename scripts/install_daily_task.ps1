param(
    [string]$TaskName = "SidetectorDailyRun",
    [string]$Time = "08:00",
    [switch]$IncludeReviewFirst,
    [switch]$DryRun,
    [string]$Root,
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$defaultRepoRoot = Split-Path -Parent $scriptDir
$repoRoot = if ($Root) { (Resolve-Path $Root).Path } else { $defaultRepoRoot }
$runScript = Join-Path $scriptDir "run_monitor.ps1"

$argParts = @(
    "-NoProfile",
    "-ExecutionPolicy", "Bypass",
    "-File", ('"' + $runScript + '"'),
    "-PythonExe", ('"' + $PythonExe + '"'),
    "-Root", ('"' + $repoRoot + '"'),
    "-Json"
)

if ($IncludeReviewFirst) { $argParts += "-IncludeReviewFirst" }
if ($DryRun) { $argParts += "-DryRun" }

$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument ($argParts -join ' ')
$trigger = New-ScheduledTaskTrigger -Daily -At $Time
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Description "Run the Sidetector educational journal monitor daily" -Force | Out-Null

Write-Host "[sidetector] Scheduled task registered"
Write-Host "[sidetector] Task name: $TaskName"
Write-Host "[sidetector] Time: $Time"
Write-Host "[sidetector] Repo root: $repoRoot"
