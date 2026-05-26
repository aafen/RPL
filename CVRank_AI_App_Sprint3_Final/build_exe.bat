@echo off
echo ==========================================
echo Build CVRank AI Sprint 3 Final to EXE
echo ==========================================
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --name CVRankAI_Final app.py
echo.
echo Build selesai. File EXE ada di folder dist\CVRankAI_Final.exe
pause
