@echo off
chcp 65001 >nul
title PerdeAI - Akilli Sinema ve Tiyatro Rezervasyon Sistemi
cd /d "%~dp0"

echo ========================================================================
echo   PerdeAI - Akilli Sinema ve Tiyatro Rezervasyon Sistemi (Baslatici)
echo ========================================================================
echo.

if not exist "backend" (
    echo [HATA] "backend" klasoru bulunamadi!
    echo Lutfen Stage 1 ^(backend^) ve Stage 2 ^(frontend^) ZIP dosyalarini bu klasore cikarin.
    pause
    exit /b 1
)

if not exist "frontend" (
    echo [HATA] "frontend" klasoru bulunamadi!
    echo Lutfen Stage 2 ^(frontend^) ZIP dosyasini bu klasore cikarin.
    pause
    exit /b 1
)

where python >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python 3.11+ bulunamadi! Lutfen Python'un yuklu ve PATH'e ekli oldugundan emin olun.
    pause
    exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
    echo [HATA] Node.js / npm bulunamadi! Lutfen https://nodejs.org adresinden Node.js LTS kurun.
    pause
    exit /b 1
)

echo [1/4] Backend sanal ortami kontrol ediliyor...
set "VENV_DIR=backend\.venv"
if exist "backend\venv\Scripts\python.exe" (
    if not exist "backend\.venv\Scripts\python.exe" (
        set "VENV_DIR=backend\venv"
    )
)

if not exist "%VENV_DIR%\Scripts\python.exe" (
    echo       Sanal ortam ^(%VENV_DIR%^) olusturuluyor...
    python -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo [HATA] Sanal ortam olusturulamadi!
        pause
        exit /b 1
    )
)

echo [2/4] Backend Python kutuphaneleri yukleniyor...
"%VENV_DIR%\Scripts\python.exe" -m pip install --upgrade pip >nul 2>&1
"%VENV_DIR%\Scripts\python.exe" -m pip install -r backend\requirements.txt
if errorlevel 1 (
    echo [HATA] Backend kutuphaneleri yuklenirken hata olustu!
    pause
    exit /b 1
)

echo.
echo [3/4] Frontend Node.js paketleri kontrol ediliyor...
if not exist "frontend\node_modules" (
    echo       npm install calistiriliyor ^(ilk seferde 1-2 dakika surebilir^)...
    pushd frontend
    call npm install
    if errorlevel 1 (
        popd
        echo [HATA] Frontend paketleri yuklenemedi!
        pause
        exit /b 1
    )
    popd
) else (
    echo       node_modules zaten mevcut.
)

echo.
echo [4/4] Sunucular baslatiliyor...

if exist "backend\run.py" (
    start "PerdeAI Backend (FastAPI - 8000)" cmd /k "cd /d "%~dp0backend" && "%~dp0%VENV_DIR%\Scripts\python.exe" run.py"
) else (
    start "PerdeAI Backend (FastAPI - 8000)" cmd /k "cd /d "%~dp0backend" && "%~dp0%VENV_DIR%\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload"
)

timeout /t 3 /nobreak >nul

start "PerdeAI Frontend (React + Vite - 5173)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

timeout /t 3 /nobreak >nul

echo.
echo ========================================================================
echo   SISTEM HAZIR!
echo   Arayuz Adresi   : http://localhost:5173
echo   API Dokumani    : http://127.0.0.1:8000/docs
echo   Yonetici Girisi : admin / a12345
echo   Demo Musteri    : demo / 123456
echo   Test Karti ^(OK^): 4242 4242 4242 4242  ^(Red: 4000 0000 0000 0002^)
echo ========================================================================
echo.

start "" http://localhost:5173
pause
