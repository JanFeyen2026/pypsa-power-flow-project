
# Git Initial Commit Script
# Run this from inside the project folder.

Write-Host "Cleaning Python cache files..." -ForegroundColor Cyan

Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
Get-ChildItem -Recurse -File -Filter "*.pyc" | Remove-Item -Force

Write-Host "Initializing Git..." -ForegroundColor Cyan

if (-not (Test-Path ".git")) {
    git init
} else {
    Write-Host "Git repo already exists. Skipping git init." -ForegroundColor Yellow
}

Write-Host "Checking status..." -ForegroundColor Cyan
git status

Write-Host "Adding files..." -ForegroundColor Cyan
git add .

Write-Host "Committing files..." -ForegroundColor Cyan
git commit -m "Initial commit"

Write-Host "Done. Now create the GitHub repo, then add remote and push." -ForegroundColor Green