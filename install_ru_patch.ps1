$ErrorActionPreference = 'Stop'
$data = Join-Path $env:APPDATA 'Amorous2\game\Amorous2_Win64_v1.1.1\Amorous2_Data'
$patch = Join-Path $PSScriptRoot 'manual-preview'
$files = Get-ChildItem $patch -File | Select-Object -ExpandProperty Name
if (-not (Test-Path $data)) { throw "Папка игры не найдена: $data" }
foreach ($name in $files) {
    if (-not (Test-Path (Join-Path $patch $name))) { throw "Файл патча отсутствует: $name" }
}
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backup = Join-Path (Split-Path $data) "_Amorous2-RU-backup-$stamp"
New-Item -ItemType Directory -Path $backup | Out-Null
foreach ($name in $files) {
    Copy-Item (Join-Path $data $name) (Join-Path $backup $name)
    Copy-Item (Join-Path $patch $name) (Join-Path $data $name) -Force
}
Write-Host "Russian patch installed. Backup: $backup"
