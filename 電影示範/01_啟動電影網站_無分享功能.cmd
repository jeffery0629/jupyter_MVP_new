@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
title MovieLab - Before - 8008
pushd "%~dp0" || exit /b 2
call "launcher\start-demo.cmd" 1
set "rc=%errorlevel%"
popd
if not "%rc%"=="0" if not "%MOVIELAB_HEADLESS%"=="1" if not "%CLASSROOM_HEADLESS%"=="1" pause
exit /b %rc%
