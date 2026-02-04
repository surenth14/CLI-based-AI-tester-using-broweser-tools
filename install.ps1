# Install Python dependencies
Write-Host "Installing Python dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
Write-Host "Installing Playwright browsers..."
playwright install

# Create necessary directories
Write-Host "Creating necessary directories..."
New-Item -ItemType Directory -Force -Path "test_results" | Out-Null
New-Item -ItemType Directory -Force -Path "static" | Out-Null

Write-Host ""
Write-Host "✅ Setup completed successfully!"
