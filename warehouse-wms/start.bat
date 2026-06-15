@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting Warehouse WMS...
python main.py
pause
