# 同步 findings.md 中的“开发者信号”到 developer_preferences.md
# 用法：.\sync-preferences.ps1 [project-path]

param(
    [string]$ProjectPath = (Get-Location).Path
)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$scriptPath = Join-Path $scriptDir "sync-preferences.py"

if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3 $scriptPath $ProjectPath
    exit $LASTEXITCODE
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    python $scriptPath $ProjectPath
    exit $LASTEXITCODE
}

Write-Error "未找到可用的 Python 运行环境（py 或 python）。"
exit 1
