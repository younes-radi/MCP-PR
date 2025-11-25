# Start All Servers - PR Agent Workflow Server
# This script starts the webhook server and Cloudflare tunnel in separate windows

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "PR Agent Workflow Server - Starting Services" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Get the script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Change to script directory
Set-Location $scriptDir

# Check if webhook server script exists
if (-not (Test-Path "src\webhook_server.py")) {
    Write-Host "ERROR: webhook_server.py not found in src/" -ForegroundColor Red
    exit 1
}

# Check if cloudflared is installed
try {
    $cloudflaredVersion = cloudflared --version 2>&1
    Write-Host "✓ cloudflared is installed" -ForegroundColor Green
} catch {
    Write-Host "WARNING: cloudflared not found. Install with:" -ForegroundColor Yellow
    Write-Host "  winget install --id Cloudflare.cloudflared" -ForegroundColor Yellow
    Write-Host ""
    $response = Read-Host "Continue without cloudflared? (y/N)"
    if ($response -ne 'y' -and $response -ne 'Y') {
        exit 1
    }
}

Write-Host ""
Write-Host "Starting servers in new windows..." -ForegroundColor Yellow
Write-Host ""

# Start webhook server in new window
Write-Host "1. Starting Webhook Server..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$scriptDir'; Write-Host '=== Webhook Server ===' -ForegroundColor Green; python src\webhook_server.py"
)

# Wait for webhook server to start
Write-Host "   Waiting for webhook server to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 3

# Test if webhook server is running
try {
    $health = Invoke-WebRequest -Uri "http://localhost:8080/health" -TimeoutSec 2 -ErrorAction Stop
    Write-Host "   ✓ Webhook server is healthy" -ForegroundColor Green
} catch {
    Write-Host "   ⚠ Could not verify webhook server health" -ForegroundColor Yellow
}

# Start Cloudflare tunnel in new window
if ($cloudflaredVersion) {
    Write-Host ""
    Write-Host "2. Starting Cloudflare Tunnel..." -ForegroundColor Cyan
    Start-Process powershell -ArgumentList @(
        "-NoExit",
        "-Command",
        "Write-Host '=== Cloudflare Tunnel ===' -ForegroundColor Green; Write-Host 'Copy the tunnel URL and use it for GitHub webhook configuration' -ForegroundColor Yellow; Write-Host ''; cloudflared tunnel --url http://localhost:8080"
    )
    
    Write-Host "   ✓ Tunnel starting in new window" -ForegroundColor Green
    Write-Host "   📋 Check the tunnel window for your public URL" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "Services Started Successfully!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Copy the tunnel URL from the Cloudflare Tunnel window" -ForegroundColor White
Write-Host "  2. Configure GitHub webhook at: https://github.com/your-repo/settings/hooks" -ForegroundColor White
Write-Host "  3. Use this URL: https://your-tunnel-url.trycloudflare.com/webhook/github" -ForegroundColor White
Write-Host "  4. Set the webhook secret from your .env file" -ForegroundColor White
Write-Host "  5. Select events: Workflow runs, Workflow jobs, Check runs" -ForegroundColor White
Write-Host ""
Write-Host "Useful Commands:" -ForegroundColor Yellow
Write-Host "  • Test webhook server: Invoke-WebRequest http://localhost:8080/health" -ForegroundColor White
Write-Host "  • View events: Invoke-WebRequest http://localhost:8080/events" -ForegroundColor White
Write-Host "  • Test with MCP: mcp dev server.py" -ForegroundColor White
Write-Host ""
Write-Host "Documentation:" -ForegroundColor Yellow
Write-Host "  • Setup Guide: docs\SETUP.md" -ForegroundColor White
Write-Host "  • Testing: docs\TESTING_WEBHOOK.md" -ForegroundColor White
Write-Host "  • API Reference: docs\API.md" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
