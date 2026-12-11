param(
  [string]$Source = (Join-Path $PSScriptRoot '..\img\camera_club_avatar_2d.png'),
  [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\icons')
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$sourcePath = [IO.Path]::GetFullPath($Source)
$outputPath = [IO.Path]::GetFullPath($OutputDirectory)
if (-not (Test-Path -LiteralPath $sourcePath)) { throw "Avatar source not found: $sourcePath" }
New-Item -ItemType Directory -Force -Path $outputPath | Out-Null

function New-CameraClubIcon([int]$Size, [string]$FileName, [double]$AvatarScale) {
  $bitmap = New-Object Drawing.Bitmap($Size, $Size, [Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $graphics = [Drawing.Graphics]::FromImage($bitmap)
  $graphics.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::HighQuality
  $graphics.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $graphics.Clear([Drawing.Color]::FromArgb(255, 255, 253, 240))
  $avatar = [Drawing.Image]::FromFile($sourcePath)
  try {
    $box = [int]($Size * $AvatarScale)
    $ratio = [Math]::Min($box / [double]$avatar.Width, $box / [double]$avatar.Height)
    $width = [int]($avatar.Width * $ratio)
    $height = [int]($avatar.Height * $ratio)
    $x = [int](($Size - $width) / 2)
    $y = [int](($Size - $height) / 2)
    $graphics.DrawImage($avatar, $x, $y, $width, $height)
    $bitmap.Save((Join-Path $outputPath $FileName), [Drawing.Imaging.ImageFormat]::Png)
  } finally {
    $avatar.Dispose()
    $graphics.Dispose()
    $bitmap.Dispose()
  }
}

New-CameraClubIcon 192 'icon-192.png' 0.82
New-CameraClubIcon 512 'icon-512.png' 0.82
# Keep the artwork inside the central 80% maskable safe zone.
New-CameraClubIcon 512 'icon-maskable-512.png' 0.68
Write-Host "Created PWA icons in $outputPath"
