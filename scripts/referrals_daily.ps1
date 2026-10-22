# Runs /referrals headless for rows the scanner added since the last run (Referral status empty).
# Needs: this PC on and logged in, Chrome open with the Claude in Chrome extension connected,
# and LinkedIn signed in. Scheduled by Windows Task Scheduler (task "Applier referrals").
# Output goes to me/referrals/runs/ (git-ignored).
$ErrorActionPreference = 'Continue'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
$claude = (Get-Command claude -ErrorAction SilentlyContinue).Source
if (-not $claude) {
  $claude = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Anthropic.ClaudeCode*\claude.exe" -ErrorAction SilentlyContinue |
    Select-Object -First 1 -ExpandProperty FullName
}
$runs = Join-Path $repo 'me\referrals\runs'
New-Item -ItemType Directory -Force $runs | Out-Null
$log = Join-Path $runs ((Get-Date -Format 'yyyy-MM-dd_HHmm') + '.log')

git pull --rebase -q *>> $log

$prompt = @'
/referrals
Unattended daily run. Queue = only rows whose "Referral status: Abhinav" cell is empty (new jobs).
Do not ask questions: if LinkedIn shows a warning, CAPTCHA or sign-in screen, or Chrome is not
connected, stop and write that in the final report. Never send any message or email.
'@

& $claude -p $prompt `
  --permission-mode acceptEdits `
  --allowedTools "mcp__claude-in-chrome" "mcp__claude_ai_Google_Sheets" "Read" "Write" "Edit" "Glob" "Grep" "ToolSearch" "Skill" "Bash(git *)" `
  *>> $log
