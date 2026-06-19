# app/main.py
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sqlalchemy.orm import Session

# مسیرهای ثابت
from .resources import STATIC_DIR, TEMPLATES_DIR, QRS_DIR
from .db import Base, engine, get_db
from . import models
from .security import verify_token
from .qr import issue_qr

# ------------------------------------------------------------------
# 1️⃣ دیتابیس (اگر هنوز ساخته نشده)
# ------------------------------------------------------------------
Base.metadata.create_all(bind=engine)

app = FastAPI(title="QR Student Verify")

# ------------------------------------------------------------------
# 2️⃣ استاتیک‌فایل‌ها
# ------------------------------------------------------------------
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# ------------------------------------------------------------------
# 3️⃣ قالب‌ها
# ------------------------------------------------------------------
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# ------------------------------------------------------------------
# 4️⃣ مسیر اسکن
# ------------------------------------------------------------------
class VerifyIn(BaseModel):
    qr: str


@app.post("/scan/verify")
def scan_verify(body: VerifyIn, db: Session = Depends(get_db)):
    raw_qr = (body.qr or "").strip()
    student_id = None
    result = "invalid"

    try:
        payload = verify_token(raw_qr)
        student_id = int(payload["student_id"])
        student = db.query(models.Student).filter(models.Student.id == student_id).first()
        if not student:
            result = "not_found"
            return {"ok": False, "reason": result}
        card = (
            db.query(models.Card)
            .filter(models.Card.student_id == student_id)
            .order_by(models.Card.id.desc())
            .first()
        )
        if not card:
            result = "no_card"
            return {"ok": False, "reason": result}
        if card.status == "revoked":
            result = "revoked"
            return {"ok": False, "reason": result}
        if card.status != "active":
            result = "inactive"
            return {"ok": False, "reason": result}
        photo_url = None
        if getattr(student, "photo_path", None):
            photo_url = f"/static/{student.photo_path}"
        result = "ok"
        return {
            "ok": True,
            "student": {
                "id": student.id,
                "student_number": student.student_number,
                "full_name": student.full_name,
                "photo_url": photo_url,
            },
        }
    except ValueError as e:
        result = str(e)
        return {"ok": False, "reason": result}
    finally:
        db.add(models.ScanLog(student_id=student_id, result=result, raw_qr=raw_qr))
        db.commit()


@app.get("/scanner", response_class=HTMLResponse)
def scanner_page(request: Request):
    return templates.TemplateResponse("scanner.html", {"request": request})


# ------------------------------------------------------------------
# 5️⃣ اضافه کردن router ادمین
# ------------------------------------------------------------------
from .admin import router as admin_router

app.include_router(admin_router)