@echo off
rem Double-click to install ERA Mini Lite into one project (Windows, cmd.exe).
rem It asks for the project folder, runs "install.cmd --dry-run" to show what would be
rem written, asks, and only on Y runs "install.cmd". It writes nothing by itself:
rem install.cmd does the work, and its exit code is kept.
rem   Cai_ERA_Mini_Lite.cmd                          ask for the project folder
rem   Cai_ERA_Mini_Lite.cmd "D:\your-project"        that folder
rem   Cai_ERA_Mini_Lite.cmd --yes "D:\your-project"  no question and no wait (for scripted checks)
rem To remove Lite from a project: Go_ERA_Mini_Lite.cmd.
setlocal EnableExtensions DisableDelayedExpansion
set "YES=0"
set "TARGET="
set "RC=0"
if /i "%~1"=="--yes" (set "YES=1" & shift /1)
if not "%~1"=="" set "TARGET=%~1"
echo ERA Mini Lite - install into a project (Cai ERA Mini Lite vao du an)
if not exist "%~dp0install.cmd" (echo install.cmd is not next to this file. Unpack the whole zip first. / Hay giai nen ca goi truoc.& set "RC=2"& goto keep)
if defined TARGET goto have_target
if "%YES%"=="1" (echo --yes needs the project folder after it.& set "RC=2"& goto keep)
echo Type or paste the project folder, then press Enter. An empty line stops.
set /p "TARGET=Thu muc du an / Project folder: "
if not defined TARGET goto keep
set "TARGET=%TARGET:"=%"
if not defined TARGET goto keep
:have_target
if "%TARGET:~0,1%"=="-" (echo That is an option, not a project folder.& set "RC=2"& goto keep)
echo.
call "%~dp0install.cmd" --dry-run "%TARGET%"
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" goto keep
echo.
if "%YES%"=="1" goto apply
set "ANS="
echo Type Y and press Enter to install what is listed above; anything else writes nothing.
set /p "ANS=Go Y roi Enter de cai, phim khac de giu nguyen: "
if not defined ANS goto keep
set "ANS=%ANS:"=%"
if /i "%ANS%"=="Y" goto apply
:keep
echo Nothing was installed. / Chua cai gi.
goto done
:apply
call "%~dp0install.cmd" "%TARGET%"
set "RC=%ERRORLEVEL%"
:done
echo.
if "%YES%"=="0" pause
endlocal & exit /b %RC%
