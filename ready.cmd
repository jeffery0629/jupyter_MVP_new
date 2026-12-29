@echo off
setlocal
call "%~dp0classroom.cmd" ready
set "rc=%errorlevel%"
if not defined CLASSROOM_HEADLESS if not defined MOVIELAB_HEADLESS pause
exit /b %rc%
