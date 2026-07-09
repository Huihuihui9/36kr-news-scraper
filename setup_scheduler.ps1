<#
.SYNOPSIS
    设置 36氪新闻AI摘要定时任务
.DESCRIPTION
    每天早上 8:00 自动运行 main.py --email
#>

$taskName = "36kr-News-AI-Daily"
$scriptPath = "$PSScriptRoot\run_daily.bat"
$pythonPath = "python"

# 删除旧任务
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

# 创建任务
$action = New-ScheduledTaskAction -Execute $scriptPath -WorkingDirectory $PSScriptRoot
$trigger = New-ScheduledTaskTrigger -Daily -At 08:00AM
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -RunLevel Highest

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Force

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  定时任务创建成功!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host "  任务名: $taskName"
Write-Host "  执行时间: 每天早上 8:00"
Write-Host "  脚本路径: $scriptPath"
Write-Host ""
Write-Host "  验证任务: Get-ScheduledTask -TaskName $taskName"
Write-Host ""

# 测试任务
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName, State, Triggers
