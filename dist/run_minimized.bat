@echo off
start /min "" "%~dp0qr-student-verify.exe"
timeout /t 2 >nul
start "" "http://127.0.0.1:8000/scanner"
start "" "http://127.0.0.1:8000/admin/dashboard"