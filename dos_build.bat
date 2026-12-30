@echo off
rem Native DOS build script for galident (GALIDENT.DLL)
rem No Python required. Override tool paths via environment variables:
rem   set BC_DIR=C:\BC5
rem   set WG_INC=C:\WGSDEV\INC
rem   set WG_LIB=C:\WGSDEV\LIB
rem   set PHAR_DIR=C:\PHARLAP

if "%BC_DIR%"=="" set BC_DIR=C:\BC5
if "%WG_INC%"=="" set WG_INC=C:\WGSDEV\INC
if "%WG_LIB%"=="" set WG_LIB=C:\WGSDEV\LIB
if "%PHAR_DIR%"=="" set PHAR_DIR=C:\PHARLAP

if not exist obj mkdir obj
if not exist out mkdir out

echo Building DOS target GALIDENT.DLL using %BC_DIR%\BIN\BCC.EXE ...
%BC_DIR%\BIN\BCC.EXE -2 -P-c -d -mh! -h -Tt -DTSC_C -DPHARLAP -K -c -Ob -Oe -Os -k- -Ol -Op -weas -wpin -wamb -wamp -wdef -wnod -w-pro -wstv -wuse -wcln -wsig -wucp -g255 -DPACSOFT -DGCDOS -DGCDOSP -IC:\;I:\;S:\;B:\INCLUDE;P:\INC -ISRC -I%WG_INC% -I%BC_DIR%\INCLUDE -I%PHAR_DIR%\INC -nobj SRC\IDENTD.C
if errorlevel 1 goto fail

%BC_DIR%\BIN\TLINK.EXE /Tw /c /C /m /n obj\IDENTD.obj, out\GALIDENT.DLL, out\GALIDENT.map, %WG_LIB%\wgserver.lib %WG_LIB%\galgsbl.lib %BC_DIR%\LIB\cl.lib
if errorlevel 1 goto fail
echo SUCCESS: Built out\GALIDENT.DLL
goto end

:fail
echo ERROR: DOS build of GALIDENT.DLL failed.
exit /b 1

:end
