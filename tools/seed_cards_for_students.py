import sqlite3
from pathlib import Path

DB_PATH = Path(r"E:\Project\qr-id\data\app.db")

con = sqlite3.connect(str(DB_PATH))
cur = con.cursor()

# اگر جدول cards وجود ندارد، باید با اسکیمای واقعی پروژه‌تان ساخته شده باشد.
# این اسکریپت فرض می‌کند cards حداقل ستون‌های (id, student_id, status) را دارد.

cur.execute("SELECT id FROM students")
student_ids = [r[0] for r in cur.fetchall()]

inserted = 0
for sid in student_ids:
    cur.execute("SELECT 1 FROM cards WHERE student_id = ? LIMIT 1", (sid,))
    has_card = cur.fetchone() is not None
    if not has_card:
        cur.execute(
            "INSERT INTO cards (student_id, status) VALUES (?, ?)",
            (sid, "active")
        )
        inserted += 1

con.commit()
con.close()

print("Inserted cards:", inserted)
