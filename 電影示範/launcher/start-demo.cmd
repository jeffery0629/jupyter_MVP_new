@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "MOVIEAPP_MODE=demo"
set "TMDB_READ_ACCESS_TOKEN="
set "GEMINI_API_KEY="
set "RUNTIME="
call :check "..\.venv\Scripts\python.exe"
if not defined RUNTIME (
  echo 找不到共用的課程環境。請先完整解壓縮整份 ZIP。
  echo 回上一層 aisaclass，按兩下 ready.cmd 檢查，再按兩下 setup.cmd 安裝。
  echo 安裝完成後，回到「電影示範」資料夾雙擊 01 或 02。不要移動示範資料夾。
  exit /b 2
)
"%RUNTIME%" -I -B -X utf8 "launcher\demo.py" %1
exit /b %errorlevel%

:check
if not exist "%~1" exit /b 1
"%~1" -I -B -X utf8 -c "import sys, importlib.util as u; assert sys.version_info[:2]==(3,12) and sys.maxsize>2**32 and sys.prefix!=sys.base_prefix and all(u.find_spec(s) for s in ('django','requests','psutil'))" >nul 2>&1
if errorlevel 1 exit /b 1
set "RUNTIME=%~f1"
exit /b 0
