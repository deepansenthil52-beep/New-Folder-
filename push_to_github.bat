@echo off
echo [1/4] Checking for Git initialization...
if not exist .git (
    git init
    git branch -M main
)

echo [2/4] Adding files...
git add .
git commit -m "Initial commit - REPORTS-CC Finance Management System"

echo [3/4] Ensuring repository exists on GitHub...
:: Try to create the repo via GitHub CLI (if installed)
gh repo create REPORTS-CC --public --source=. --remote=origin --push 2>nul

:: If gh repo create failed (e.g. repo already exists or gh not installed), try manual remote addition
if %errorlevel% neq 0 (
    echo Repository might already exist or GitHub CLI is not installed.
    echo Attempting to set remote manually...
    git remote add origin https://github.com/aut622422CS13/REPORTS-CC.git 2>nul
    git remote set-url origin https://github.com/aut622422CS13/REPORTS-CC.git
    
    echo [4/4] Pushing to GitHub...
    git push -u origin main
) else (
    echo [4/4] Successfully created and pushed via GitHub CLI!
)

echo.
echo Done! Your code is now live at: https://github.com/aut622422CS13/REPORTS-CC
pause
