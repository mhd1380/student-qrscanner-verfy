import base64, json, hmac, hashlib, time

SECRET = "Z9fKEac0SYKniYlAMGufjtuXq-RnUmH850XfEcDY90iLWYFSjJ9shCtoiOhpHyZT7DTB682P0IziSZvxEqh8Sg"

def _b64e(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")

def _b64d(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)

def sign_payload(payload: dict) -> str:
    msg = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    sig = hmac.new(SECRET.encode("utf-8"), msg, hashlib.sha256).digest()
    token = {"p": payload, "s": _b64e(sig)}
    return _b64e(json.dumps(token, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))

def verify_token(token_str: str) -> dict:
    raw = _b64d(token_str).decode("utf-8")
    token = json.loads(raw)
    payload = token["p"]
    sig = _b64d(token["s"])
    msg = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    exp_sig = hmac.new(SECRET.encode("utf-8"), msg, hashlib.sha256).digest()
    if not hmac.compare_digest(sig, exp_sig):
        raise ValueError("bad_sig")
    if "exp" in payload and int(payload["exp"]) < int(time.time()):
        raise ValueError("expired")
    return payload
