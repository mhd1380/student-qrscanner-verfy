# app/admin.py
from fastapi import APIRouter, Depends, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
import csv, io

# ماژول‌های داخلی
from .db import get_db
from . import models
from .resources import TEMPLATES_DIR, QRS_DIR
from .qr import issue_qr

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# ------------------------------------------------------------------
# ۱️⃣ ریدایرکت به داشبورد
# ------------------------------------------------------------------
@router.get("", response_class=HTMLResponse)
def admin_home():
    return RedirectResponse(url="/admin/dashboard", status_code=303)

# ------------------------------------------------------------------
# ۲️⃣ داشبورد – نمایش آمار + دکمه‌های افزودن دانشجو / تولید QR
# ------------------------------------------------------------------
@router.get("/dashboard", response_class=HTMLResponse)
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    total_students = db.query(func.count(models.Student.id)).scalar() or 0
    total_cards = db.query(func.count(models.Card.id)).scalar() or 0
    active_cards = (
        db.query(func.count(models.Card.id))
        .filter(models.Card.status == "active")
        .scalar()
        or 0
    )
    inactive_cards = (
        db.query(func.count(models.Card.id))
        .filter(models.Card.status == "inactive")
        .scalar()
        or 0
    )
    revoked_cards = (
        db.query(func.count(models.Card.id))
        .filter(models.Card.status == "revoked")
        .scalar()
        or 0
    )
    total_scans = db.query(func.count(models.ScanLog.id)).scalar() or 0
    ok_scans = (
        db.query(func.count(models.ScanLog.id))
        .filter(models.ScanLog.result == "ok")
        .scalar()
        or 0
    )
    return templates.TemplateResponse(
        "admin_dashboard.html",
        {
            "request": request,
            "stats": dict(
                total_students=total_students,
                total_cards=total_cards,
                active_cards=active_cards,
                inactive_cards=inactive_cards,
                revoked_cards=revoked_cards,
                total_scans=total_scans,
                ok_scans=ok_scans,
            ),
        },
    )

# ------------------------------------------------------------------
# ۳️⃣ فرم افزودن دانشجو
# ------------------------------------------------------------------
@router.get("/add-student", response_class=HTMLResponse)
def add_student_form(request: Request):
    """نمایش صفحهٔ فرم افزودن دانشجو."""
    return templates.TemplateResponse("add_student.html", {"request": request})


@router.post("/add-student")
def add_student(
    request: Request,
    student_number: str = Form(...),
    full_name: str = Form(...),
    photo_path: str = Form(None),
    db: Session = Depends(get_db),
):
    """ذخیرهٔ دانشجو جدید در دیتابیس."""
    new_student = models.Student(
        student_number=student_number.strip(),
        full_name=full_name.strip(),
        photo_path=photo_path.strip() if photo_path else None,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    # بازگشت به داشبورد
    return RedirectResponse(url="/admin/dashboard", status_code=303)


# ------------------------------------------------------------------
# ۴️⃣ توابع پس‌زمینه برای تولید QR
# ------------------------------------------------------------------
def _generate_qr_task(student_id: int):
    """تولید QR برای یک دانشجو – اجرا در BackgroundTask."""
    issue_qr(student_id, out_dir=QRS_DIR)


def _generate_all_qr_task():
    """تولید QR برای تمام دانشجویان – اجرا در BackgroundTask."""
    from .db import SessionLocal

    sess = SessionLocal()
    try:
        ids = [s.id for s in sess.query(models.Student.id).all()]
        for sid in ids:
            try:
                issue_qr(sid, out_dir=QRS_DIR)
            except Exception:
                continue
    finally:
        sess.close()


# ------------------------------------------------------------------
# ۵️⃣ تولید QR برای یک دانشجو (از داشبورد)
# ------------------------------------------------------------------
@router.post("/generate-qr")
def generate_qr_one(
    student_id: int = Form(...),
    background_tasks: BackgroundTasks = None,
):
    background_tasks.add_task(_generate_qr_task, student_id)
    return RedirectResponse(url="/admin/dashboard?qr_one=1", status_code=303)


# ------------------------------------------------------------------
# ۶️⃣ تولید QR برای تمام دانشجویان (از داشبورد)
# ------------------------------------------------------------------
@router.post("/generate-all-qrs")
def generate_qr_all(background_tasks: BackgroundTasks = None):
    background_tasks.add_task(_generate_all_qr_task)
    return RedirectResponse(url="/admin/dashboard?qr_all=1", status_code=303)


# ------------------------------------------------------------------
# ۷️⃣ مسیرهای دیگر (cards, logs …) – بدون تغییر
# ------------------------------------------------------------------
@router.get("/cards", response_class=HTMLResponse)
def admin_cards(
    request: Request,
    status: str | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
):
    query = (
        db.query(models.Card, models.Student)
        .join(models.Student, models.Student.id == models.Card.student_id)
        .order_by(models.Card.id.desc())
    )
    if status:
        query = query.filter(models.Card.status == status)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(
            or_(
                models.Student.student_number.like(like),
                models.Student.full_name.like(like),
                models.Card.id.like(like),
            )
        )
    rows = query.limit(200).all()
    return templates.TemplateResponse(
        "admin_cards.html",
        {"request": request, "rows": rows, "status": status or "", "q": q or ""},
    )


@router.post("/cards/{card_id}/status")
def admin_card_set_status(
    card_id: int,
    status: str = Form(...),
    db: Session = Depends(get_db),
):
    if status not in {"active", "inactive", "revoked"}:
        return RedirectResponse(url="/admin/cards", status_code=303)
    card = db.query(models.Card).filter(models.Card.id == card_id).first()
    if card:
        card.status = status
        db.commit()
    return RedirectResponse(url="/admin/cards", status_code=303)


@router.get("/logs", response_class=HTMLResponse)
def admin_logs(
    request: Request,
    result: str | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
):
    query = (
        db.query(models.ScanLog, models.Student)
        .outerjoin(models.Student, models.Student.id == models.ScanLog.student_id)
        .order_by(models.ScanLog.id.desc())
    )
    if result and result.strip():
        query = query.filter(models.ScanLog.result == result.strip())
    if q and q.strip():
        like = f"%{q.strip()}%"
        query = query.filter(
            or_(
                models.ScanLog.raw_qr.like(like),
                models.Student.student_number.like(like),
                models.Student.full_name.like(like),
            )
        )
    rows = query.limit(500).all()
    return templates.TemplateResponse(
        "admin_logs.html",
        {"request": request, "rows": rows, "result": result or "", "q": q or ""},
    )


@router.get("/logs.csv")
def admin_logs_csv(
    result: str | None = None,
    db: Session = Depends(get_db),
):
    query = (
        db.query(models.ScanLog, models.Student)
        .outerjoin(models.Student, models.Student.id == models.ScanLog.student_id)
        .order_by(models.ScanLog.id.desc())
    )
    if result and result.strip():
        query = query.filter(models.ScanLog.result == result.strip())
    rows = query.limit(5000).all()

    import csv, io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(
        ["log_id", "student_id", "student_number", "full_name", "result", "raw_qr"]
    )
    for log, st in rows:
        w.writerow(
            [
                log.id,
                log.student_id,
                getattr(st, "student_number", ""),
                getattr(st, "full_name", ""),
                log.result,
                (log.raw_qr or "")[:200],
            ]
        )
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=scan_logs.csv"},
    )