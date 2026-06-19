import sys
import time
import sqlite3
from pathlib import Path

# ریشه پروژه را به مسیر import اضافه کن تا app.* پیدا شود
ROOT = Path(__file__).resolve().parents[1]   # E:\Project\qr-id
sys.path.insert(0, str(ROOT))

import qrcode  # pip install qrcode[pil]
from app.security import sign_payload

DB_PATH = ROOT / "data" / "app.db"
OUT_DIR = ROOT / "qrs_signed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(str(DB_PATH))
cur = con.cursor()

cur.execute("SELECT id, student_number FROM students")
rows = cur.fetchall()

exp = int(time.time()) + 365 * 24 * 60 * 60  # یک سال اعتبار

count = 0
for student_id, student_number in rows:
    token = sign_payload({"student_id": int(student_id), "exp": exp})
    img = qrcode.make(token)
    img.save(OUT_DIR / f"{student_number}.png")
    count += 1

con.close()
print("Generated:", count, "QRs in", OUT_DIR)
