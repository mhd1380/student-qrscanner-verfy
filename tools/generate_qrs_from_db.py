import os
import sqlite3
from pathlib import Path
import qrcode  # pip install qrcode[pil]

DB_PATH = Path(r"E:\Project\qr-id\data\app.db")
OUT_DIR = Path(r"E:\Project\qr-id\qrs")

OUT_DIR.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(str(DB_PATH))
cur = con.cursor()

cur.execute("SELECT student_number FROM students")
rows = cur.fetchall()

count = 0
for (student_number,) in rows:
    student_number = (student_number or "").strip()
    if not student_number:
        continue

    img = qrcode.make(student_number)   # QR محتوا = شماره دانشجویی [web:84][web:87]
    img.save(OUT_DIR / f"{student_number}.png")
    count += 1

con.close()
print("Generated:", count, "QRs in", OUT_DIR)
