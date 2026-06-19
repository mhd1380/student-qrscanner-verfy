# app/qr.py
import time
from pathlib import Path
import qrcode
from .security import sign_payload

def issue_qr(student_id: int, out_dir: str, days_valid=365):
    exp = int(time.time()) + days_valid * 24 * 3600
    token = sign_payload({"student_id": student_id, "exp": exp})

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    img_path = out / f"student_{student_id}.png"
    qrcode.make(token).save(img_path)

    return str(img_path), token