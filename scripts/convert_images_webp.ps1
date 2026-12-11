param(
  [string]$ImageDirectory = (Join-Path $PSScriptRoot '..\img'),
  [int]$Quality = 82
)

$ErrorActionPreference = 'Stop'
$encoder = Get-Command cwebp -ErrorAction SilentlyContinue
if (-not $encoder) {
  throw 'Install Google cwebp and add cwebp.exe to PATH, then run this script again. PNG originals are left untouched.'
}
$root = (Resolve-Path -LiteralPath $ImageDirectory).Path
$files = Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object { $_.Extension -match '^\.(png|jpe?g)$' }
foreach ($file in $files) {
  $destination = [IO.Path]::ChangeExtension($file.FullName, '.webp')
  if (Test-Path -LiteralPath $destination) { continue }
  & $encoder.Source -quiet -q $Quality $file.FullName -o $destination
  if ($LASTEXITCODE -ne 0) { throw "WebP conversion failed for $($file.FullName)" }
}
Write-Host "Converted $($files.Count) image(s) to WebP (existing WebP files skipped; source images kept)."
