# Check if .env file exists
if (-not (Test-Path -Path ".env")) {
    Write-Host "⚠️  .env file not found. Creating a default one..."
    Copy-Item ".env.example" -Destination ".env" -ErrorAction SilentlyContinue
    Write-Host "Please update the .env file with your configuration and run this script again."
    exit 1
}

# Load environment variables
$env:PYTHONUNBUFFERED = "1"

# Start the FastAPI server with auto-reload
Write-Host "🚀 Starting AI Web Testing Tool..."
uvicorn main:app --reload --host 0.0.0.0 --port 8000
