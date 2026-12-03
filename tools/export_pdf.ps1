# Export PPTX to PDF with local PowerPoint (format 32 = PDF).
# Fallback when PowerPoint is absent: python tools/render_pdf_fallback.py
param(
    [string]$Pptx = "deck\clawhunt-3136-activity-ops-training.pptx",
    [string]$Pdf = "deck\clawhunt-3136-activity-ops-training.pdf"
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$pptxPath = Join-Path $root $Pptx
$pdfPath = Join-Path $root $Pdf
if (-not (Test-Path $pptxPath)) { throw "PPTX not found: $pptxPath" }
$app = New-Object -ComObject PowerPoint.Application
try {
    $pres = $app.Presentations.Open($pptxPath, $true, $false, $false)
    if (Test-Path $pdfPath) { Remove-Item $pdfPath -Force }
    $pres.SaveAs($pdfPath, 32)
    $pres.Close()
}
finally {
    $app.Quit()
}
if (-not (Test-Path $pdfPath)) { throw "PDF not produced" }
$len = (Get-Item $pdfPath).Length
Write-Output ("PDF_OK {0} bytes" -f $len)
