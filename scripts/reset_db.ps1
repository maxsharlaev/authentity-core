# Script to reset database, run migrations and seed data (Windows PowerShell)

$ErrorActionPreference = "Stop"

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir

# Check if virtual environment exists
$VenvPath = Join-Path $ProjectRoot ".venv"
if (Test-Path $VenvPath) {
    Write-Host "Activating virtual environment..."
    & "$VenvPath\Scripts\Activate.ps1"
} else {
    $VenvPath = Join-Path $ProjectRoot "venv"
    if (Test-Path $VenvPath) {
        Write-Host "Activating virtual environment..."
        & "$VenvPath\Scripts\Activate.ps1"
    } else {
        Write-Host "Warning: Virtual environment not found. Using system Python."
    }
}

# Change to project root
Set-Location $ProjectRoot

# Run Python script with all arguments
Write-Host "Running database reset script..."
python scripts/reset_db.py $args

