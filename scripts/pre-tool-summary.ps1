# Print a short summary before key tool calls

param(
    [string]$TaskPlanFile = "task_plan.md",
    [string]$PreferenceFile = "developer_preferences.md"
)

if (Test-Path $TaskPlanFile) {
    Get-Content $TaskPlanFile -TotalCount 30
}

Write-Host ""

if (Test-Path $PreferenceFile) {
    Write-Host "--- developer_preferences.md ---"
    Get-Content $PreferenceFile -TotalCount 30
}
