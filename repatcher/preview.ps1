# Run with Windows PowerShell 5.1 (.NET Framework), not pwsh.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()
[System.Windows.Forms.Application]::SetCompatibleTextRenderingDefault($false)
$exe=Join-Path $PSScriptRoot 'dist/ChronicleRepatcher.exe'
$assembly=[Reflection.Assembly]::LoadFrom($exe)
$type=$assembly.GetType('ChronicleRepatcher.MainForm',$true)
$flags=[Reflection.BindingFlags]'Instance,NonPublic'
$ctor=$type.GetConstructor($flags,$null,[Type[]]@([string]),$null)
$game=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$form=$ctor.Invoke([object[]]@([string]$game))
$form.StartPosition='Manual'
$form.Location=New-Object Drawing.Point -32000,-32000
$form.ShowInTaskbar=$false
$form.Show()
[System.Windows.Forms.Application]::DoEvents()
$form.PerformLayout()
$bitmap=New-Object Drawing.Bitmap $form.Width,$form.Height
$form.DrawToBitmap($bitmap,(New-Object Drawing.Rectangle 0,0,$form.Width,$form.Height))
$bitmap.Save((Join-Path $PSScriptRoot 'preview.png'),[Drawing.Imaging.ImageFormat]::Png)
$bitmap.Dispose()
$form.Close()
$form.Dispose()
'PASS: WinForms constructed and rendered'
