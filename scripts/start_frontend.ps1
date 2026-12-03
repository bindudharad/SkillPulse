# Start SkillPulse React Vite Frontend on http://127.0.0.1:5173
Set-Location "C:\Projects\SkillPulse\frontend"
if (-not (Test-Path "node_modules")) {
    Write-Host "node_modules not found. Run 'npm install' inside C:\Projects\SkillPulse\frontend first." -ForegroundColor Yellow
    exit 1
}
npm run dev
