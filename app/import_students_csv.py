import csv
import sqlite3
from pathlib import Path

DB_PATH  = Path(r"E:\Project\qr-id\data\app.db")
CSV_PATH = Path(r"E:\Project\qr-id\app\students_sample_50.csv")

# اطمینان از وجود پوشه دیتابیس
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(str(DB_PATH))
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS students (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_number TEXT UNIQUE,
  full_name TEXT,
  photo_path TEXT
)
""")

with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    rows = [(r["student_number"], r["full_name"], r.get("photo_path", "")) for r in reader]

cur.executemany(
    "INSERT OR IGNORE INTO students (student_number, full_name, photo_path) VALUES (?, ?, ?)",
    rows
)

con.commit()
con.close()
print("Imported:", len(rows), "to", DB_PATH)
