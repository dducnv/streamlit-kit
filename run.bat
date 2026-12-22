@echo off
setlocal EnableExtensions
rem Cach chinh: uv tu tai dung ban Python (.python-version) va thu vien da khoa (uv.lock) - khong can cai Python truoc.
rem Du phong (khong tai duoc uv, hoac TOOL_NO_UV=1): dung Python co san + pip voi requirements.txt.
rem pushd (khong dung cd /d) de chay duoc ca khi thu muc nam tren o mang \\server\...
pushd "%~dp0"
if not exist "app.py" goto :not_extracted
if not exist "pyproject.toml" goto :not_extracted
title Streamlit Tool
echo ==========================================================
echo   KHOI DONG TOOL STREAMLIT (Windows)
echo   Lan dau chay se mat vai phut de cai dat. Cac lan sau rat nhanh.
echo ==========================================================

echo "%CD%" | find /i "OneDrive" >nul
if not errorlevel 1 echo [CANH BAO] Thu muc dang nam trong OneDrive - de chay on dinh nen chuyen ra C:\Projects\

set "VENV_PY=.venv\Scripts\python.exe"
set "PY312=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
set "STAMP=.venv\requirements.installed"
set "UV_EXE="

rem ---- 0. .venv cu bi hong (vd: da go Python cu) thi tao lai ----
if not exist "%VENV_PY%" goto :uv_step
"%VENV_PY%" -c "import sys" >nul 2>nul
if not errorlevel 1 goto :uv_step
echo [INFO] Moi truong .venv bi hong, dang tao lai...
rmdir /s /q .venv

:uv_step
rem ---- 1-2. Cach chinh: uv ----
if defined TOOL_NO_UV goto :fallback
call :find_uv
if not defined UV_EXE call :install_uv
if not defined UV_EXE echo [CANH BAO] Khong tai duoc uv - co the do mang / proxy cong ty. Dung cach cai du phong bang pip.
if not defined UV_EXE goto :fallback
echo [2/3] Chuan bi Python va thu vien (lan dau mat vai phut) ...
"%UV_EXE%" sync
if errorlevel 1 goto :fail_pip
goto :bootstrap

:fallback
rem ---- Du phong: Python co san + pip ----
if not exist "%VENV_PY%" goto :find_python
rem .venv do uv tao khong co pip -> tao lai
"%VENV_PY%" -m pip --version >nul 2>nul
if not errorlevel 1 goto :install
rmdir /s /q .venv

:find_python
set "PY_CMD="
call :try_python "py -3"
if not defined PY_CMD call :try_python "python"
if not defined PY_CMD if exist "%PY312%" set PY_CMD="%PY312%"
if defined PY_CMD goto :make_venv

echo.
echo [!] Khong tai duoc uv va khong tim thay Python 3.11 tro len tren may.
where winget >nul 2>nul
if errorlevel 1 goto :python_manual
choice /C YN /M "Tu dong cai Python 3.12 bang winget? (Y = co, N = khong)"
if errorlevel 2 goto :python_manual
winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
if exist "%PY312%" set PY_CMD="%PY312%"
if defined PY_CMD goto :make_venv

:python_manual
echo.
echo Vui long tu cai Python tai: https://www.python.org/downloads/
echo Khi cai NHO tich chon "Add python.exe to PATH", sau do chay lai run.bat
pause
exit /b 1

:make_venv
echo [1/3] Tao moi truong ao .venv ...
%PY_CMD% -m venv .venv
if errorlevel 1 goto :fail_venv
rem .venv moi -> bo dau "da cai thu vien" cu (neu co) de cai lai day du
if exist "%STAMP%" del "%STAMP%"

:install
rem Chi cai lai thu vien khi requirements.txt thay doi
if exist "%STAMP%" fc /b requirements.txt "%STAMP%" >nul 2>nul && goto :bootstrap
echo [2/3] Cai dat thu vien ...
"%VENV_PY%" -m pip install --upgrade pip --disable-pip-version-check -q
"%VENV_PY%" -m pip install -r requirements.txt --disable-pip-version-check
if errorlevel 1 goto :fail_pip
copy /y requirements.txt "%STAMP%" >nul

:bootstrap
"%VENV_PY%" scripts\bootstrap.py

rem ---- 3. Chay app (TOOL_CHECK_ONLY=1: chi kiem tra, dung cho GitHub Actions) ----
if defined TOOL_CHECK_ONLY goto :check_only
echo [3/3] Dang mo ung dung tren trinh duyet. Dong cua so nay de tat app.
"%VENV_PY%" -m streamlit run app.py
if errorlevel 1 goto :fail_run
exit /b 0

:check_only
"%VENV_PY%" scripts\check.py
exit /b %errorlevel%

:find_uv
for /f "delims=" %%i in ('where uv 2^>nul') do if not defined UV_EXE set "UV_EXE=%%i"
if not defined UV_EXE if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV_EXE=%USERPROFILE%\.local\bin\uv.exe"
exit /b 0

:install_uv
echo [1/3] Lan dau: tai cong cu cai dat uv (vao %USERPROFILE%\.local\bin, khong can quyen admin, khong sua PATH) ...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$env:UV_NO_MODIFY_PATH='1'; irm https://astral.sh/uv/install.ps1 | iex"
call :find_uv
exit /b 0

:try_python
%~1 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul
if not errorlevel 1 set "PY_CMD=%~1"
exit /b 0

:not_extracted
echo [LOI] Khong thay app.py / pyproject.toml. Neu ban mo tu file ZIP, hay giai nen ra thu muc truoc roi chay lai run.bat
pause
exit /b 1

:fail_venv
echo [LOI] Khong tao duoc .venv. Hay nho AI: "doc contexts/rules/environment_setup.md va sua loi run.bat"
pause
exit /b 1

:fail_pip
echo [LOI] Cai thu vien that bai (thuong do mang / proxy cong ty / antivirus).
echo Hay copy thong bao loi phia tren gui cho AI kem cau: "doc contexts/rules/environment_setup.md va sua loi"
pause
exit /b 1

:fail_run
echo [INFO] Ung dung da dung. Neu co thong bao loi phia tren, copy gui cho AI de sua.
pause
exit /b 1
