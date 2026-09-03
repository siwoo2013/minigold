@echo off
chcp 65001 >nul
if not exist .venv (
  py -m venv .venv
)
call .venv\Scripts\activate
python -m pip install -r requirements.txt
set ADMIN_ID=admin
set ADMIN_PASSWORD=admin1234
python app.py
pause
