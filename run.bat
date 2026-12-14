@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
color 0A
title Git Auto Toolkit by AI
:START
cls
echo ====================================================
echo             TOOL QUẢN LÝ GIT TỰ ĐỘNG
echo ====================================================
echo.
set /p target_dir=">> Nhập đường dẫn thư mục làm việc (VD: D:\MyProject): "
if not exist "!target_dir!" (
    echo [LỖI] Thư mục không tồn tại! Vui lòng nhập lại.
    pause
    goto START
)
:MENU
cls
echo ====================================================
echo ĐƯỜNG DẪN HIỆN TẠI: !target_dir!
echo ====================================================
echo CHỌN HÀNH ĐỘNG GIT BẠN MUỐN THỰC HIỆN:
echo [1] Clone (Tải project mới từ Github về thư mục này)
echo [2] Pull  (Cập nhật code mới nhất từ Github về máy)
echo [3] Push  (Lưu thay đổi và Đẩy code lên Github)
echo [4] Chọn lại thư mục khác
echo [5] Thoát chương trình
echo ====================================================
set /p action=">> Nhập số (1/2/3/4/5): "
if "!action!"=="1" goto DO_CLONE
if "!action!"=="2" goto DO_PULL
if "!action!"=="3" goto DO_PUSH
if "!action!"=="4" goto START
if "!action!"=="5" exit /b 0
echo [LỖI] Lựa chọn không hợp lệ!
pause
goto MENU
:DO_CLONE
echo.
set /p repo_url=">> Nhập URL của Repository (VD: https://github.com/.../repo.git): "
call :check_url repo_url
if errorlevel 1 (
    echo [LỖI] URL không hợp lệ. Chỉ chấp nhận https/http/git/ssh hoặc git@host:path.
    pause
    goto MENU
)
call clone.bat "!target_dir!" "!repo_url!"
goto DONE
:DO_PULL
echo.
set /p branch=">> Nhập tên nhánh muốn Pull (VD: main, master): "
if "!branch!"=="" set "branch=main"
call :check_branch branch
if errorlevel 1 (
    echo [LỖI] Tên nhánh không hợp lệ.
    pause
    goto MENU
)
call pull.bat "!target_dir!" "!branch!"
goto DONE
:DO_PUSH
echo.
set /p commit_msg=">> Nhập lời nhắn (Commit Message): "
if "!commit_msg!"=="" set "commit_msg=Auto commit"
call :check_forbidden commit_msg
if errorlevel 1 (
    echo [LỖI] Commit message chứa ký tự không được phép trong .bat.
    pause
    goto MENU
)
set /p branch=">> Nhập tên nhánh muốn Push (VD: main, master): "
if "!branch!"=="" set "branch=main"
call :check_branch branch
if errorlevel 1 (
    echo [LỖI] Tên nhánh không hợp lệ.
    pause
    goto MENU
)
call push.bat "!target_dir!" "!commit_msg!" "!branch!"
goto DONE
:DONE
echo.
echo ====================================================
echo XONG! NHIỆM VỤ ĐÃ HOÀN TẤT.
echo ====================================================
pause
goto MENU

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
