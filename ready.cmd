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
echo 找不到完整課程。請對下載的 ZIP 按右鍵，選「全部解壓縮」到新的空資料夾。& echo 打開解壓後的 aisaclass，確認 ready.cmd、setup.cmd、classroom.cmd 與 tools 在同一層，再按兩下 ready.cmd。
if not defined CLASSROOM_HEADLESS if not defined MOVIELAB_HEADLESS pause
exit /b 2
