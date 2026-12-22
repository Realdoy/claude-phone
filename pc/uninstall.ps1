# Stops the PC program and removes it from the login. Claude can then no longer do anything on this PC by phone.
$helper = Join-Path $PSScriptRoot 'helper.py'
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object { $_.CommandLine -and $_.CommandLine.Contains($helper) } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
$link = Join-Path ([Environment]::GetFolderPath('Startup')) 'Claude Phone.lnk'
if (Test-Path $link) { Remove-Item $link }
foreach ($f in 'server.txt', '.api-token') { $p = Join-Path $PSScriptRoot $f; if (Test-Path $p) { Remove-Item $p } }
'Claude Phone is off on this PC.'
