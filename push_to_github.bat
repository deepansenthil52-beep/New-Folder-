@echo off
echo [1/4] Cleaning up Git tracking...
git rm -r --cached . > git_error_log.txt 2>&1

echo [2/4] Re-adding project files...
git add . >> git_error_log.txt 2>&1
git commit -m "Full clean upload" >> git_error_log.txt 2>&1

echo [3/4] Checking remote...
git remote set-url origin https://github.com/aut622422CS13/REPORTS-CC.git >> git_error_log.txt 2>&1

echo [4/4] Pushing to GitHub (this might ask for login in a popup)...
git push -u origin main --force >> git_error_log.txt 2>&1

echo.
echo If it failed, please check the 'git_error_log.txt' file that was just created.
pause
