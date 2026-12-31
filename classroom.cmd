@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYLAUNCHER_ALWAYS_INSTALL="
set "ROOT=%~dp0"
set "DRIVER=%ROOT%tools\classroom\course.py"
if not exist "%DRIVER%" (
  echo 課程檔案不完整。請在 ZIP 上按右鍵，選「全部解壓縮」到新的空資料夾。
  echo 打開解壓後的 aisaclass，確認有 tools 資料夾，再按兩下 ready.cmd。
  if not defined CLASSROOM_HEADLESS if "%~1"=="" pause
  exit /b 2
)
set "PY312="
set "TEST=import sys;sys.exit(0 if sys.version_info[:2]==(3,12) and sys.maxsize>2**32 else 1)"
for %%F in ("%ROOT%.venv\Scripts\python.exe" "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" "%ProgramFiles%\Python312\python.exe") do if not defined PY312 if exist "%%~fF" (
  "%%~fF" -I -B -c "%TEST%" >nul 2>&1
  if not errorlevel 1 set "PY312=%%~fF"
)
if defined PY312 goto :run
where.exe py >nul 2>&1
if errorlevel 1 goto :search
py -3.12 -I -B -c "%TEST%" >nul 2>&1
if errorlevel 1 goto :search
py -3.12 -E -s -B -u -X utf8 "%DRIVER%" %*
goto :done
:search
for /f "delims=" %%P in ('where.exe python.exe 2^>nul ^| findstr.exe /v /i /l /c:"\Microsoft\WindowsApps"') do if not defined PY312 (
  "%%P" -I -B -c "%TEST%" >nul 2>&1
  if not errorlevel 1 set "PY312=%%P"
)
if defined PY312 goto :run
echo 找不到 Python 3.12（64 位元）。從 aisaclass 的「第一次使用.html」按第 3 頁圖解安裝 3.12.10，再重開 ready.cmd。
set "RC=2"
goto :return
:run
"%PY312%" -E -s -B -u -X utf8 "%DRIVER%" %*
:done
set "RC=%errorlevel%"
:return
if not defined CLASSROOM_HEADLESS if "%~1"=="" pause
exit /b %RC%
