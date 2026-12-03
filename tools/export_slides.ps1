param([string]$Pptx, [string]$OutDir)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$pptxPath = Join-Path $root $Pptx
$outPath = Join-Path $root $OutDir
New-Item -ItemType Directory -Force -Path $outPath | Out-Null
$app = New-Object -ComObject PowerPoint.Application
try {
    $pres = $app.Presentations.Open($pptxPath, $true, $false, $false)
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $file = Join-Path $outPath ("slide-{0:d2}.png" -f $i)
        $pres.Slides.Item($i).Export($file, "PNG", 1600, 900)
    }
    $pres.Close()
}
finally { $app.Quit() }
Write-Output "EXPORTED $((Get-ChildItem $outPath -Filter *.png).Count) slides"
