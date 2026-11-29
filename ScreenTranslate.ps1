$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms,System.Drawing,System.Runtime.WindowsRuntime
[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Globalization.Language,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.SoftwareBitmap,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
} | Select-Object -First 1
function Await-Result($operation, [type]$resultType) {
    $task = $asTask.MakeGenericMethod($resultType).Invoke($null, @($operation))
    $task.GetAwaiter().GetResult()
}
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class ScreenKeys {
    [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int key);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[void][ScreenKeys]::SetProcessDPIAware()
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('en-US'))
if ($null -eq $engine) { throw 'Install English (United States) with Optical character recognition in Windows language settings.' }
function Read-GameScreen {
    $game = Get-Process Amorous2 -ErrorAction SilentlyContinue | Where-Object MainWindowHandle | Select-Object -First 1
    if (!$game) { throw 'Amorous 2 is not running.' }
    $bounds = [Windows.Forms.Screen]::FromHandle($game.MainWindowHandle).Bounds
    $bitmap = [Drawing.Bitmap]::new($bounds.Width, $bounds.Height)
    $stream = [IO.MemoryStream]::new()
    try {
        $graphics = [Drawing.Graphics]::FromImage($bitmap)
        try { $graphics.CopyFromScreen($bounds.Location, [Drawing.Point]::Empty, $bounds.Size) }
        finally { $graphics.Dispose() }
        $limit = [Windows.Media.Ocr.OcrEngine]::MaxImageDimension
        if ([Math]::Max($bitmap.Width,$bitmap.Height) -gt $limit) {
            $ratio = $limit / [Math]::Max($bitmap.Width,$bitmap.Height)
            $scaled = [Drawing.Bitmap]::new($bitmap, [int]($bitmap.Width*$ratio), [int]($bitmap.Height*$ratio))
            $bitmap.Dispose()
            $bitmap = $scaled
        }
        $bitmap.Save($stream,[Drawing.Imaging.ImageFormat]::Png)
        $stream.Position = 0
        $random = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($stream)
        try {
            $decoder = Await-Result ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($random)) ([Windows.Graphics.Imaging.BitmapDecoder])
            $pixels = Await-Result ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
            try {
                $ocr = Await-Result ($engine.RecognizeAsync($pixels)) ([Windows.Media.Ocr.OcrResult])
                ($ocr.Lines | ForEach-Object Text) -join "`n"
            } finally { $pixels.Dispose() }
        } finally { $random.Dispose() }
    } finally { $stream.Dispose(); $bitmap.Dispose() }
}
$form = [Windows.Forms.Form]::new()
$form.Text = 'Amorous 2 - Russian screen translation'
$form.Width = 720
$form.Height = 440
$form.TopMost = $true
$box = [Windows.Forms.TextBox]::new()
$box.Multiline = $true
$box.ReadOnly = $true
$box.Dock = 'Fill'
$box.ScrollBars = 'Vertical'
$box.Font = [Drawing.Font]::new('Segoe UI',12)
$form.Controls.Add($box)

$form.Add_FormClosing({ param($sender,$eventArgs) if ($eventArgs.CloseReason -eq 'UserClosing') { $eventArgs.Cancel = $true; $form.Hide() } })
$timer = [Windows.Forms.Timer]::new()
$timer.Interval = 80
$script:wasDown = $false
$timer.Add_Tick({
    $down = [ScreenKeys]::GetAsyncKeyState(119) -lt 0
    $pressed = $down -and !$script:wasDown
    $script:wasDown = $down
    if (!$pressed) { return }
    $timer.Stop()
    try {
        $form.Hide()
        Start-Sleep -Milliseconds 180
        $original = Read-GameScreen
        if ([string]::IsNullOrWhiteSpace($original)) { throw 'No text found. Try borderless window mode.' }
        $query = [uri]::EscapeDataString($original.Substring(0,[Math]::Min($original.Length,1800)))
        $url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ru&dt=t&q=$query"
        $reply = Invoke-RestMethod -Uri $url -TimeoutSec 12
        $box.Text = (($reply[0] | ForEach-Object { $_[0] }) -join '') -replace "`r?`n","`r`n"
    } catch { $box.Text = $_.Exception.Message }
    $form.Show()
    $timer.Start()
})
Write-Host 'F8: translate. Close the translation window to hide it. Close this console to exit.'
$timer.Start()
$box.Text = "Переводчик готов. Переключись на игру и нажми F8. Закрой это окно, чтобы спрятать его."
$form.Show()
[Windows.Forms.Application]::Run()


