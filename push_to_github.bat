@echo off
echo [1/4] Forcing file refresh...
git init
git add --all
git commit -m "Full Project Upload - REPORTS-CC" 2>nul

echo [2/4] Verifying remote...
git remote add origin https://github.com/aut622422CS13/REPORTS-CC.git 2>nul
git remote set-url origin https://github.com/aut622422CS13/REPORTS-CC.git

echo [3/4] Pushing EVERY file to GitHub...
echo This might take a moment depending on your internet speed.
git push -u origin main --force

echo.
echo [4/4] Done! Refresh your GitHub page: https://github.com/aut622422CS13/REPORTS-CC
pause
