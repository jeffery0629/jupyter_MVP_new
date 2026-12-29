@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
if defined CLASSROOM_HEADLESS set "MOVIELAB_HEADLESS=1"
title MovieLab - Check
pushd "%~dp0" || exit /b 1
set "RESULT=1"
if not exist "movie\server\manage.py" (
    echo 請回課程根目錄執行 classroom.cmd 1，再開啟 workspace\MovieLab。
    goto :end
)
set "PY312=..\..\.venv\Scripts\python.exe"
if not exist "%PY312%" goto :missing
"%PY312%" -I -B -c "import sys;sys.exit(sys.version_info[:2] != (3,12) or sys.prefix==sys.base_prefix)" >nul 2>&1
if errorlevel 1 goto :missing
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "MOVIEAPP_MODE=demo"
set "TMDB_READ_ACCESS_TOKEN="
set "GEMINI_API_KEY="
"%PY312%" -I -B -X utf8 lab\intact.py || goto :failed
"%PY312%" -I -B -X utf8 movie\build_modules.py --check || goto :failed
"%PY312%" -I -B -X utf8 lab\verify.py || goto :failed
set "RESULT=%ERRORLEVEL%"
goto :end

:missing
type lab\text\start.txt
goto :end

:failed
type lab\text\check-failed.txt

:end
popd
if not defined MOVIELAB_HEADLESS (
    echo.
    echo 按任意鍵關閉這個視窗。
    pause >nul
)
exit /b %RESULT%
