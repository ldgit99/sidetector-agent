param(
    [string]$TaskName = "SidetectorDailyRun"
)

$ErrorActionPreference = "Stop"

Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction Stop
Write-Host "[sidetector] Scheduled task removed: $TaskName"
