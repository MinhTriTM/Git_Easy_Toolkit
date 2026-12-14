@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
echo.
echo [TIẾN TRÌNH] Đang thực hiện chuỗi lệnh Push...
set "TARGET_DIR=%~1"
set "COMMIT_MSG=%~2"
set "BRANCH=%~3"
if "!COMMIT_MSG!"=="" set "COMMIT_MSG=Auto commit"
if "!BRANCH!"=="" set "BRANCH=main"
call :check_forbidden COMMIT_MSG
if errorlevel 1 (
    echo [LỖI] Commit message chứa ký tự không được phép trong .bat: " ^& ^| ^^ %% ^< ^>
    exit /b 1
)
call :check_branch BRANCH
if errorlevel 1 (
    echo [LỖI] Tên nhánh không hợp lệ.
    exit /b 1
)
cd /d "!TARGET_DIR!" || exit /b 1
echo Các bước thực hiện:
echo - git add .
git add .
echo - git commit -m "!COMMIT_MSG!"
git commit -m "!COMMIT_MSG!"
echo - git push origin "!BRANCH!"
git push origin "!BRANCH!"
if errorlevel 1 exit /b 1
echo [THÀNH CÔNG] Đã đẩy code lên Github an toàn!
exit /b 0

:check_forbidden
set "VAL=!%~1!"
if "!VAL!"=="" exit /b 1
echo(!VAL!| findstr /R /C:"[\"&|^%%<>]" >nul && exit /b 1
exit /b 0

:check_branch
call :check_forbidden %~1
if errorlevel 1 exit /b 1
set "VAL=!%~1!"
echo(!VAL!| findstr /R "^[A-Za-z0-9][A-Za-z0-9._/-]*$" >nul || exit /b 1
echo(!VAL!| findstr /C:".." >nul && exit /b 1
exit /b 0

:check_url
call :check_forbidden %~1
if errorlevel 1 exit /b 1
set "VAL=!%~1!"
echo(!VAL!| findstr /R "^https://" >nul && exit /b 0
echo(!VAL!| findstr /R "^http://" >nul && exit /b 0
echo(!VAL!| findstr /R "^git://" >nul && exit /b 0
echo(!VAL!| findstr /R "^ssh://" >nul && exit /b 0
echo(!VAL!| findstr /R "^[A-Za-z0-9._-]*@[A-Za-z0-9.-]*:" >nul && exit /b 0
exit /b 1
