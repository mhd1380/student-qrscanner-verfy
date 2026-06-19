# app/resources.py
import os, sys
from pathlib import Path

def get_resource_path(relative: str) -> Path:
    """
    مسیر صحیح را بر‌گرداند؛
    در حالت exe (PyInstaller) از sys._MEIPASS استفاده می‌کند،
    در حالت عادی مسیر نسبی به ریشه پروژه است.
    """
    base = Path(sys._MEIPASS) if hasattr(sys, "_MEIPASS") else Path(__file__).parent.parent
    return base / relative

STATIC_DIR    = get_resource_path("static")
TEMPLATES_DIR = get_resource_path("templates")

# مسیر دیتابیس (در کنار exe، قابل نوشتن)
DB_DIR   = Path(sys.argv[0]).parent
DATA_DIR = DB_DIR / "data"
DB_PATH  = DATA_DIR / "app.db"

# مسیر خروجی QRها
QRS_DIR = DATA_DIR / "qrs"