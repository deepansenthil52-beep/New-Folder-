@echo off
echo [1/4] Cleaning up Git tracking (removing venv and large files)...
:: Remove everything from index but keep files on disk
git rm -r --cached . >nul 2>&1

echo [2/4] Re-adding files (respecting .gitignore)...
git add .
git commit -m "Clean project upload - REPORTS-CC" 2>nul

echo [3/4] Verifying remote...
git remote add origin https://github.com/aut622422CS13/REPORTS-CC.git 2>nul
git remote set-url origin https://github.com/aut622422CS13/REPORTS-CC.git

echo [4/4] Pushing to GitHub...
git push -u origin main --force

echo.
echo Done! Please refresh your GitHub page: https://github.com/aut622422CS13/REPORTS-CC
pause
