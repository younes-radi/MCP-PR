# VS Code Terminal-Friendly Server Starter
# Run this in VS Code's integrated terminal to see all output

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "PR Agent Workflow Server - VS Code Terminal Mode" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Get the script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

Write-Host "This script will guide you to start servers in separate VS Code terminals." -ForegroundColor Yellow
Write-Host ""

# Instructions
Write-Host "Follow these steps:" -ForegroundColor Green
Write-Host ""
Write-Host "STEP 1: Start Webhook Server" -ForegroundColor Cyan
Write-Host "   In VS Code, open a NEW terminal (Terminal -> New Terminal)" -ForegroundColor White
Write-Host "   Run this command:" -ForegroundColor White
Write-Host "   > python src\webhook_server.py" -ForegroundColor Yellow
Write-Host ""

Write-Host "STEP 2: Start Cloudflare Tunnel (optional for GitHub webhooks)" -ForegroundColor Cyan
Write-Host "   Open ANOTHER new terminal" -ForegroundColor White
Write-Host "   Run this command:" -ForegroundColor White
Write-Host "   > cloudflared tunnel --url http://localhost:8080" -ForegroundColor Yellow
Write-Host "   Copy the tunnel URL that appears" -ForegroundColor White
Write-Host ""

Write-Host "STEP 3: Test MCP Server (optional)" -ForegroundColor Cyan
Write-Host "   Open ANOTHER new terminal" -ForegroundColor White
Write-Host "   Run this command:" -ForegroundColor White
Write-Host "   > mcp dev server.py" -ForegroundColor Yellow
Write-Host ""

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "Quick Start Commands (copy these):" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""
Write-Host "# Terminal 1 - Webhook Server" -ForegroundColor Cyan
Write-Host "python src\webhook_server.py" -ForegroundColor Yellow
Write-Host ""
Write-Host "# Terminal 2 - Cloudflare Tunnel" -ForegroundColor Cyan
Write-Host "cloudflared tunnel --url http://localhost:8080" -ForegroundColor Yellow
Write-Host ""
Write-Host "# Terminal 3 - MCP Dev (for testing)" -ForegroundColor Cyan
Write-Host "mcp dev server.py" -ForegroundColor Yellow
Write-Host ""

# Offer to start first server here
Write-Host "=" * 70 -ForegroundColor Cyan
$response = Read-Host "Would you like to start the webhook server in THIS terminal? (y/N)"

if ($response -eq 'y' -or $response -eq 'Y') {
    Write-Host ""
    Write-Host "Starting webhook server..." -ForegroundColor Green
    Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host ""
    python src\webhook_server.py
} else {
    Write-Host ""
    Write-Host "Copy the commands above to start servers manually" -ForegroundColor Green
}
