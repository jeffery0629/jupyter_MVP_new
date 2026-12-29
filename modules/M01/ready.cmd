@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
if defined CLASSROOM_HEADLESS set "MOVIELAB_HEADLESS=1"
pushd "%~dp0..\.." || exit /b 1
if not exist "ready.cmd" (
    echo 請回到課程根目錄，確認有 ready.cmd。
    popd
    if not defined MOVIELAB_HEADLESS pause >nul
    exit /b 1
)
call ready.cmd %*
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
