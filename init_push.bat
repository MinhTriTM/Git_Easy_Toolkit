@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
echo.
echo --- 1. KHỞI TẠO VÀ PUSH LÊN GITHUB ---
set /p dir_path="Nhập đường dẫn thư mục dự án trên máy (VD: D:\MyProject): "
if not exist "!dir_path!" (
    echo Thư mục không tồn tại! Đang tạo mới...
    mkdir "!dir_path!"
)
cd /d "!dir_path!" || exit /b 1
echo Đang khởi tạo git...
git init
git add .
set /p commit_msg="Nhập nội dung cho commit (VD: Initial commit): "
if "!commit_msg!"=="" set "commit_msg=Initial commit"
call :check_forbidden commit_msg
if errorlevel 1 (
    echo [LỖI] Commit message chứa ký tự không được phép trong .bat: " ^& ^| ^^ %% ^< ^>
    exit /b 1
)
git commit -m "!commit_msg!"
git branch -M main
set /p git_url="Nhập URL repository Github (VD: https://github.com/user/repo.git): "
call :check_url git_url
if errorlevel 1 (
    echo [LỖI] URL không hợp lệ. Chỉ chấp nhận https/http/git/ssh hoặc git@host:path.
    exit /b 1
)
git remote add origin "!git_url!"
echo Đang push code lên Github...
git push -u origin main
echo.
echo HOÀN THÀNH!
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
