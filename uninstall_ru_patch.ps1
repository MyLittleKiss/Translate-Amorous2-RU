$ErrorActionPreference = 'Stop'
$data = Join-Path $env:APPDATA 'Amorous2\game\Amorous2_Win64_v1.1.1\Amorous2_Data'
$backup = Get-ChildItem (Split-Path $data) -Directory -Filter '_Amorous2-RU-backup-*' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $backup) { throw 'Резервная копия русификатора не найдена.' }
foreach ($name in (Get-ChildItem $backup.FullName -File | Select-Object -ExpandProperty Name)) {
    Copy-Item (Join-Path $backup.FullName $name) (Join-Path $data $name) -Force
}
Write-Host "Original files restored from $($backup.FullName)"
