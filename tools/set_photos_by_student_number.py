import sqlite3
from pathlib import Path

ROOT = Path(r"E:\Project\qr-id")
DB_PATH = ROOT / "data" / "app.db"
STUD_DIR = ROOT / "static" / "students"

DEFAULT_REL = "students/default.jpg"  # داخل static

STUD_DIR.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(str(DB_PATH))
cur = con.cursor()

cur.execute("SELECT id, student_number FROM students")
rows = cur.fetchall()

updated = 0
for sid, sn in rows:
    sn = (sn or "").strip()
    jpg = STUD_DIR / f"{sn}.jpg"
    png = STUD_DIR / f"{sn}.png"

    if jpg.exists():
        rel = f"students/{sn}.jpg"
    elif png.exists():
        rel = f"students/{sn}.png"
    else:
        rel = DEFAULT_REL

    cur.execute("UPDATE students SET photo_path=? WHERE id=?", (rel, sid))
    updated += 1

con.commit()
con.close()
print("Updated:", updated)
