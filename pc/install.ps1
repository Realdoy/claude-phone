# Starts the PC program now and at every login (a shortcut in your Startup folder). Undo with uninstall.ps1.
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$py = Get-Command pythonw -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $py -or -not (& python -c "import sys; print(sys.version_info >= (3, 12))" | Select-String True)) { throw 'Python 3.12 or newer is missing: https://www.python.org/downloads/' }
$keyFile = Join-Path $here '.api-token'
$serverFile = Join-Path $here 'server.txt'
if (-not (Test-Path $serverFile) -or -not (Test-Path $keyFile)) {
    $server = (Read-Host 'IP address of the server that runs Seek Phone').Trim() -replace '^https?://', '' -replace '[:/].*$', ''
    $url = "http://${server}:8095"
    try { [void](Invoke-RestMethod "$url/healthz" -TimeoutSec 10) } catch { throw "No Seek Phone answers at $url. Is the address right and the phone online?" }
    $s = Read-Host 'API_TOKEN from the .env file on the server (hidden)' -AsSecureString
    $key = [Net.NetworkCredential]::new('', $s).Password.Trim().Trim("'")
    if ($key.Length -lt 20) { throw 'That key is too short.' }
    [IO.File]::WriteAllText($serverFile, $url)
    [IO.File]::WriteAllText($keyFile, $key)
    $key = $null
}
$auto = Join-Path $here 'auto-calls.json'
if (-not (Test-Path $auto)) {
    $a = Read-Host 'Ring you by itself when a Claude chat on this PC is done, failed or waits for you, and nobody is at the PC? [Y/n]'
    $on = $a -notmatch '^\s*n'
    [IO.File]::WriteAllText($auto, $(if ($on) { '{"on": true}' } else { '{"on": false}' }))
}
& python (Join-Path $here 'event.py') install  # so it notices when a chat waits for a permission
if ($LASTEXITCODE) { Write-Warning 'Could not add the hook to your Claude settings (~/.claude/settings.json). Everything else works, but it will not ring for waiting permissions.' }
$helper = Join-Path $here 'helper.py'
$link = Join-Path ([Environment]::GetFolderPath('Startup')) 'Seek Phone.lnk'
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($link)
$s.TargetPath = $py.Source
$s.Arguments = '"' + $helper + '"'
$s.WorkingDirectory = $here
$s.Description = 'Seek Phone: lets Claude do things on this PC when you call'
$s.Save()
function Get-Helper { Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object { $_.CommandLine -and $_.CommandLine.Contains($helper) } }
Get-Helper | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }  # an older one
Invoke-Item $link
Start-Sleep 4
"Starts at login: $(Test-Path $link). Running now: $(@(Get-Helper).Count -gt 0)"
Get-Content (Join-Path $here 'helper.log') -Tail 1 -ErrorAction SilentlyContinue
