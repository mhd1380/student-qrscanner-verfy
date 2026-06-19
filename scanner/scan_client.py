@app.post("/scan/verify")
def scan_verify(body: VerifyIn, db: Session = Depends(get_db)):
    raw_qr = (body.qr or "").strip()
    student_id = None
    result = "invalid"

    def bad(reason: str, message: str):
        return {"ok": False, "reason": reason, "message": message}

    try:
        if not raw_qr:
            result = "invalid"
            return bad("invalid", "کد QR خالی است")

        # 1) اعتبارسنجی/استخراج payload از QR (ممکن است base64/امضا/exp خطا بدهد)
        try:
            payload = verify_token(raw_qr)  # از security.py
        except ValueError as e:
            # خطاهای قابل انتظارِ خود verify_token
            err = str(e)
            if err == "bad_sig":
                result = "bad_sig"
                return bad("bad_sig", "کد QR معتبر نیست")
            if err == "expired":
                result = "expired"
                return bad("expired", "کد QR منقضی شده است")

            result = "invalid"
            return bad("invalid", "کد QR معتبر نیست")
        except Exception:
            # خطاهای decode مثل Incorrect padding و...
            result = "invalid"
            return bad("invalid", "کد QR معتبر نیست")

        # 2) student_id
        try:
            student_id = int(payload.get("student_id"))
        except Exception:
            result = "invalid"
            return bad("invalid", "کد QR معتبر نیست")

        # 3) پیدا کردن دانشجو
        student = db.query(models.Student).filter(models.Student.id == student_id).first()
        if not student:
            result = "not_found"
            return bad("not_found", "دانشجو در سیستم پیدا نشد")

        # 4) بررسی کارت
        card = (
            db.query(models.Card)
            .filter(models.Card.student_id == student_id)
            .order_by(models.Card.id.desc())
            .first()
        )
        if not card:
            result = "no_card"
            return bad("no_card", "برای این دانشجو کارتی ثبت نشده است")

        if card.status == "revoked":
            result = "revoked"
            return bad("revoked", "کارت ابطال شده است")

        if card.status != "active":
            result = "inactive"
            return bad("inactive", "کارت غیرفعال است")

        # 5) OK + عکس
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

    finally:
        # لاگ همیشه ثبت شود (حتی در حالت خطا)
        try:
            db.add(models.ScanLog(student_id=student_id, result=result, raw_qr=raw_qr))
            db.commit()
        except Exception:
            # اگر DB هم مشکل داشت، کاری نکنیم که API کرش کند
            pass
