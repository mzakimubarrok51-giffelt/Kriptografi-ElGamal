@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv || goto err
call .venv\Scripts\activate.bat
pip install -r requirements.txt || goto err
pyinstaller --noconfirm --clean --onefile --windowed --name ElGamal-Cryptography --icon=assets/icon.ico --add-data "assets;assets" app.py || goto err
start /wait "" dist\ElGamal-Cryptography.exe --selftest
type dist\selftest.log
echo.
echo Selesai: dist\ElGamal-Cryptography.exe
pause
exit /b 0
:err
echo BUILD GAGAL
pause
exit /b 1
