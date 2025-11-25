# Download a portable cloudflared binary and optionally run a quick tunnel
# Usage: Open a non-elevated PowerShell in the project root and run:
#   .\scripts\download_and_run_cloudflared.ps1

$cwd = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $cwd

$target = Join-Path $cwd '..\cloudflared.exe' | Resolve-Path -Relative -ErrorAction SilentlyContinue
$target = Join-Path $cwd '..\cloudflared.exe'

if (Test-Path $target) {
    Write-Host "cloudflared already exists at: $target" -ForegroundColor Green
} else {
    Write-Host "Downloading cloudflared portable binary..." -ForegroundColor Cyan
    $url = 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe'
    try {
        Invoke-WebRequest -Uri $url -OutFile $target -UseBasicParsing -ErrorAction Stop
        Write-Host "Downloaded to: $target" -ForegroundColor Green
    } catch {
        Write-Host "Download failed: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "If this fails, try the manual download: https://github.com/cloudflare/cloudflared/releases" -ForegroundColor Yellow
        exit 1
    }
}

# Verify binary
try {
    & $target --version
} catch {
    Write-Host "Failed to run cloudflared --version. You can run it directly: .\cloudflared.exe --version" -ForegroundColor Yellow
}

Write-Host "";
$run = Read-Host "Start a quick cloudflared tunnel now to expose http://localhost:8080? (Y/n)"
if ($run -eq '' -or $run -match '^[Yy]') {
    Write-Host "Starting cloudflared quick tunnel..." -ForegroundColor Cyan
    Write-Host "Copy the https URL printed by cloudflared and use: <url>/webhook/github as the GitHub Payload URL" -ForegroundColor Yellow
    Write-Host "Press Ctrl+C to stop the tunnel." -ForegroundColor Yellow
    Start-Process -NoNewWindow -FilePath $target -ArgumentList 'tunnel --url http://localhost:8080' -Wait
} else {
    Write-Host "Skipped starting the tunnel. You can run: .\cloudflared.exe tunnel --url http://localhost:8080" -ForegroundColor Green
}
