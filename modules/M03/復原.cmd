@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
if not exist "py.cmd" (
  echo Please run classroom.cmd 3, then open workspace\ContextLab.
  if not defined CLASSROOM_HEADLESS pause
  exit /b 1
)
call "%~dp0py.cmd" -I restore05.py restore
set "rc=%errorlevel%"
popd
if not defined CLASSROOM_HEADLESS pause
exit /b %rc%
