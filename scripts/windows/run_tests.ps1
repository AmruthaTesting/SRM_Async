param(
    [string]$Marker = "smoke",
    [string]$Browser = "chrome",
    [switch]$Headless,
    [switch]$CollectOnly
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$venvPython = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    throw "Virtual environment not found at '$venvPython'. Create it first with: python -m venv .venv"
}

$args = @(
    "-m", "pytest",
    "tests/",
    "-m", $Marker,
    "--brows", $Browser
)

if ($Headless) {
    $args += "--headless"
}

if ($CollectOnly) {
    $args += "--collect-only"
    $args += "-q"
}

Write-Host "=============================================="
Write-Host " SRM Async Playwright Test Runner (Windows)"
Write-Host " Marker     : $Marker"
Write-Host " Browser    : $Browser"
Write-Host " Headless   : $($Headless.IsPresent)"
Write-Host " CollectOnly: $($CollectOnly.IsPresent)"
Write-Host " Python     : $venvPython"
Write-Host "=============================================="

& $venvPython @args
