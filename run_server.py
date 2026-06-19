# run_server.py
import os, sys, threading, time, webbrowser, uvicorn

# اطمینان از ریشهٔ پروژه در PYTHONPATH (ضروری برای exe)
ROOT = os.path.abspath(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def start_server():
    from app.main import app as fastapi_app
    uvicorn.run(
        fastapi_app,
        host="127.0.0.1",
        port=8000,
        log_level="info",
    )


# سرور در یک Thread جدا اجرا می‌شود
server_thread = threading.Thread(target=start_server, daemon=True)
server_thread.start()

# صبر کوتاه تا سرور آماده شود
time.sleep(2)

# باز کردن دو تب مرورگر
webbrowser.open("http://127.0.0.1:8000/scanner")
webbrowser.open("http://127.0.0.1:8000/admin/dashboard")

# نگهداری کنسول (در حالت console=True)
input("\nPress <Enter> to stop the server…")