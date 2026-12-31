@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
if not exist "%~dp0classroom.cmd" goto :extract
if not exist "%~dp0tools\classroom\course.py" goto :extract
call "%~dp0classroom.cmd" ready
set "rc=%errorlevel%"
if not defined CLASSROOM_HEADLESS if not defined MOVIELAB_HEADLESS pause
exit /b %rc%

:extract
echo 找不到完整課程。請關閉 ZIP 視窗，在下載的 ZIP 上按右鍵，選「全部解壓縮」。
echo 在新的空資料夾打開 aisaclass，確認 ready.cmd、setup.cmd、classroom.cmd 同層，再重開 ready.cmd。
if not defined CLASSROOM_HEADLESS if not defined MOVIELAB_HEADLESS pause
exit /b 2
