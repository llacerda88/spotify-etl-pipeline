<#
run-etl.ps1
Activates the project's venv (in `src\.venv`) and runs the ETL script.
Run this from the project root with: .\run-etl.ps1
#>

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Src = Join-Path $Root 'src'
$Activate = Join-Path $Src '.venv\Scripts\Activate.ps1'

if (Test-Path $Activate) {
    Write-Host "Activating virtual environment..."
    & $Activate
} else {
    Write-Host "WARNING: venv activation script not found at $Activate" -ForegroundColor Yellow
}

Write-Host "Running ETL (src\etl.py)"
python "${Src}\etl.py"
