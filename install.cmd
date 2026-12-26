@echo off
rem Install ERA Mini Lite into a project folder (Windows, plain cmd.exe, no PowerShell).
rem PowerShell's execution policy does not apply to .cmd files, so this runs on a default
rem Windows without unblocking or switching off any protection.
rem   install.cmd "D:\your-project"              install
rem   install.cmd --dry-run "D:\your-project"    only print what would happen
rem   double-click install.cmd                   asks for the project folder
rem It copies the package files into the project without overwriting anything (an existing
rem file is reported as "skipped"), puts LICENSE and NOTICE.md in docs\era-mini-lite\, then
rem links .claude\skills\<skill> and .agents\skills\<skill> to the one real copy in
rem skills\<skill> with directory junctions (no admin rights needed). It never deletes
rem anything, needs no network and changes no machine-wide settings. Running it again is safe.
rem Paths may contain spaces and non-English letters; % ^ ! [ ] in paths are not supported.
setlocal EnableExtensions DisableDelayedExpansion
for %%I in ("%~dp0.") do set "SOURCE=%%~fI"
set "OLDCP="
for /f "tokens=2 delims=:." %%C in ('chcp') do for %%D in (%%C) do set "OLDCP=%%D"
chcp 65001 >nul 2>&1
set "DRY=0"
set "TARGET="
set "ASKED=0"
set "WARNINGS=0"
set "FAILED=0"
set "RC=0"

:args
if "%~1"=="" goto args_done
if /i "%~1"=="--dry-run" (set "DRY=1" & shift & goto args)
if /i "%~1"=="-h" goto usage
if /i "%~1"=="--help" goto usage
set "ARG=%~1"
if "%ARG:~0,1%"=="-" (call :say error "unknown option: %~1" & set "RC=2" & goto finish)
set "TARGET=%~1"
shift
goto args
:args_done

if defined TARGET goto have_target
set "ASKED=1"
echo ERA Mini Lite installer
echo Type or paste the project folder to install into, then press Enter.
echo An empty line stops without installing.
set /p "TARGET=Project folder: "
if not defined TARGET goto usage
set "TARGET=%TARGET:"=%"
if not defined TARGET goto usage

:have_target
for %%I in ("%TARGET%\.") do set "TARGET=%%~fI"
if not exist "%TARGET%\" (call :say error "target folder not found: %TARGET%" & set "RC=1" & goto finish)
rem Both folders are compared by their real paths: junctions and symlinks in them are followed.
set "IN=%SOURCE%"
call :realpath
set "BASE=%REAL%"
set "IN=%TARGET%"
call :realpath
set "IN=%REAL%"
call :under
rem The package folder itself is refused here. install.ps1 and install.sh only make links there
rem (a developer case); a cmd user who double-clicks almost always meant a project folder.
if "%HIT%"=="same" (call :say error "the target is the package folder itself; give your project folder instead" & set "RC=1" & goto finish)
rem A folder inside the package would get package files copied into the package.
if "%HIT%"=="inside" (call :say error "the target is inside the package folder; give your project folder instead" & set "RC=1" & goto finish)

rem SLEN = length of "<package folder>\", to turn full paths into package paths
rem (at a drive root such as D:\ the folder already ends with "\").
set "S=%SOURCE%\"
if "%SOURCE:~-1%"=="\" set "S=%SOURCE%"
call :length S
set "SLEN=%LEN%"

if "%DRY%"=="1" echo Dry run: nothing will be written.
set "MSG=ERA Mini Lite -> %TARGET%"
call :show

for %%R in (AGENTS.md CLAUDE.md TASKS.md IDEA_INBOX.md .claude\agents\reviewer.md docs\CODEX_REVIEW.md docs\vi\AGENTS.vi.md _playground\.gitkeep _scratch\.gitkeep) do call :copy "%%R" "%%R"
for %%T in ("%SOURCE%\templates\*.md") do call :copy "templates\%%~nxT" "templates\%%~nxT"
for /f "delims=" %%F in ('dir /s /b /a-d /on "%S%skills"') do call :skillfile "%%F"
call :copy LICENSE docs\era-mini-lite\LICENSE
call :copy NOTICE.md docs\era-mini-lite\NOTICE.md
call :merge .gitignore
call :merge .gitattributes
for /d %%D in ("%SOURCE%\skills\*") do (
  call :link .claude "%%~nxD"
  call :link .agents "%%~nxD"
)

echo.
if "%DRY%"=="1" echo Dry run finished: nothing was written.
if not "%WARNINGS%"=="0" echo %WARNINGS% warning(s) above: those paths were left untouched.
if not "%FAILED%"=="0" (echo %FAILED% item^(s^) failed, see the errors above.& set "RC=1" & goto finish)
echo Done. Restart your AI tool so it sees the skills, then ask it:
echo   "Where do markdown drafts go in this project?"
echo The answer should be _scratch/ (AGENTS.md section 5, Rule 2).
goto finish

:usage
echo Usage:   install.cmd [--dry-run] "D:\your-project"
echo Run it from the unpacked ERA Mini Lite folder. --dry-run only prints what would happen.
echo It never overwrites or deletes anything, and running it again is safe.

:finish
if "%ASKED%"=="1" pause
if defined OLDCP chcp %OLDCP% >nul 2>&1
endlocal & exit /b %RC%

rem ---- helpers ----------------------------------------------------------------
:length
rem length <variable name>: LEN = length of its value
setlocal EnableDelayedExpansion
set "V=!%~1!"
set "N=0"
for /l %%N in (0,1,1000) do if not "!V:~%%N,1!"=="" set /a "N=%%N+1"
for %%L in (!N!) do endlocal & set "LEN=%%L"
goto :eof

:under
rem under: HIT=same when the full path IN is BASE, HIT=inside when IN is below BASE
set "HIT="
if /i "%IN%"=="%BASE%" (set "HIT=same" & goto :eof)
set "B=%BASE%\"
if "%BASE:~-1%"=="\" set "B=%BASE%"
call :length B
setlocal EnableDelayedExpansion
if /i "!IN:~0,%LEN%!"=="!B!" (endlocal & set "HIT=inside") else endlocal
goto :eof

:realpath
rem realpath: REAL = the full path IN with every junction or symlink in it followed (32 at most)
set "REAL=%IN%"
set "HOPS=0"
:real_again
set "P=%REAL%"
set "REST="
:real_up
set "ATTR="
for %%A in ("%P%") do set "ATTR=%%~aA"
if defined ATTR if not "%ATTR:l=%"=="%ATTR%" goto real_link
for %%I in ("%P%\..") do set "UP=%%~fI"
if /i "%UP%"=="%P%" goto :eof
for %%I in ("%P%") do set "REST=\%%~nxI%REST%"
set "P=%UP%"
goto real_up
:real_link
for %%I in ("%P%") do (set "NAME=%%~nxI" & set "PARENT=%%~dpI")
set "NOW="
rem A link line of dir is "<date> <time> <JUNCTION> name [target]" (findstr would miss non-English names).
for /f "tokens=1* delims=>" %%A in ('dir /a:l "%PARENT%" 2^>nul') do for /f "tokens=1,2 delims=[]" %%C in ("%%B") do for /f "tokens=*" %%E in ("%%C") do if /i "%%E"=="%NAME% " set "NOW=%%D"
if not defined NOW goto :eof
if "%NOW:~0,4%"=="\??\" set "NOW=%NOW:~4%"
if not "%NOW:~1,1%"==":" if not "%NOW:~0,2%"=="\\" set "NOW=%PARENT%%NOW%"
for %%I in ("%NOW%%REST%") do set "REAL=%%~fI"
set /a HOPS+=1
if %HOPS% lss 32 goto real_again
goto :eof

:skillfile
rem skillfile <full path of a file under skills\>
set "FULL=%~1"
setlocal EnableDelayedExpansion
set "REL=!FULL:~%SLEN%!"
for /f "delims=" %%R in ("!REL!") do endlocal & set "REL=%%R"
if not "%REL:__pycache__=%"=="%REL%" goto :eof
if not "%REL:.pytest_cache=%"=="%REL%" goto :eof
call :copy "%REL%" "%REL%"
goto :eof

:copy
rem copy <package path> <project path>: never overwrites
set "SHOW=%~2"
set "SHOW=%SHOW:\=/%"
if exist "%TARGET%\%~2" (call :say skipped "%SHOW% (already exists)" & goto :eof)
if "%DRY%"=="1" (call :say would "copy %SHOW%" & goto :eof)
for %%P in ("%TARGET%\%~2") do if not exist "%%~dpP" mkdir "%%~dpP" 2>nul
copy /b "%SOURCE%\%~1" "%TARGET%\%~2" >nul 2>&1
if errorlevel 1 (call :say error "%SHOW% could not be copied" & set /a FAILED+=1 & goto :eof)
call :say copied "%SHOW%"
goto :eof

:merge
rem merge <file>: keep the project's own file, print the lines it lacks
if not exist "%TARGET%\%~1" (call :copy "%~1" "%~1" & goto :eof)
set "MISSING=0"
for /f "usebackq delims=" %%L in ("%SOURCE%\%~1") do (
  set "HIT="
  for /f "usebackq delims=" %%M in ("%TARGET%\%~1") do if "%%M"=="%%L" set "HIT=1"
  if not defined HIT set /a MISSING+=1
)
if "%MISSING%"=="0" (call :say ok "%~1 (has every line it needs)" & goto :eof)
call :say check "%~1 already exists and was not changed; add these lines yourself:"
for /f "usebackq delims=" %%L in ("%SOURCE%\%~1") do (
  set "HIT="
  for /f "usebackq delims=" %%M in ("%TARGET%\%~1") do if "%%M"=="%%L" set "HIT=1"
  if not defined HIT (set "MSG=           %%L" & call :show)
)
goto :eof

:link
rem link <.claude or .agents> <skill>: junction <tool>\skills\<skill> -> skills\<skill>
set "SHOW=%~1/skills/%~2"
set "LINK=%TARGET%\%~1\skills\%~2"
set "REAL=%TARGET%\skills\%~2"
set "ATTR="
for %%A in ("%LINK%") do set "ATTR=%%~aA"
if not defined ATTR goto link_make
if "%ATTR:l=%"=="%ATTR%" (call :say warning "%SHOW% is a real folder or file; left as it is (delete it yourself, then run again, to use one copy)" & set /a WARNINGS+=1 & goto :eof)
set "NOW=(unknown)"
for /f "tokens=2 delims=[]" %%T in ('dir /a:l "%TARGET%\%~1\skills" 2^>nul ^| findstr /l /c:" %~2 ["') do set "NOW=%%T"
if "%NOW:~0,4%"=="\??\" set "NOW=%NOW:~4%"
if /i "%NOW%"=="%REAL%" (call :say ok "%SHOW% (already linked)" & goto :eof)
call :say warning "%SHOW% is a link to %NOW%; left as it is"
set /a WARNINGS+=1
goto :eof
:link_make
if "%DRY%"=="1" (call :say would "link %SHOW% -> skills/%~2" & goto :eof)
if not exist "%TARGET%\%~1\skills\" mkdir "%TARGET%\%~1\skills" 2>nul
mklink /J "%LINK%" "%REAL%" >nul 2>&1
if errorlevel 1 (call :say error "%SHOW% could not be linked" & set /a FAILED+=1 & goto :eof)
call :say linked "%SHOW% -> skills/%~2"
goto :eof

:say
rem say <tag> <text>: one aligned output line
set "TAG=%~1        "
set "MSG=%TAG:~0,8% %~2"
:show
rem show: print MSG as it is (no special characters are run)
setlocal EnableDelayedExpansion
echo(!MSG!
endlocal
goto :eof
