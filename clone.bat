@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
echo.
echo [TIẾN TRÌNH] Đang thực hiện Git Clone...
set "TARGET_DIR=%~1"
set "REPO_URL=%~2"
call :check_url REPO_URL
if errorlevel 1 (
    echo [LỖI] URL không hợp lệ. Chỉ chấp nhận https/http/git/ssh hoặc git@host:path, không chứa ký tự " ^& ^| ^^ %% ^< ^>.
    exit /b 1
)
cd /d "!TARGET_DIR!" || exit /b 1
git clone -- "!REPO_URL!" .
if errorlevel 1 exit /b 1
echo [THÀNH CÔNG] Đã tải source code về máy!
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
