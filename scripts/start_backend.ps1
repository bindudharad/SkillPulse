# Start SkillPulse Flask Backend on http://127.0.0.1:5000
Set-Location "C:\Projects\SkillPulse"
$env:FLASK_DEBUG = "false"
$env:LOKY_MAX_CPU_COUNT = "4"
$venvPy = "C:\Projects\SkillPulse\.venv\Scripts\python.exe"
if (Test-Path $venvPy) {
    & $venvPy -m backend.app
} else {
    python -m backend.app
}
