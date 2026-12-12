import secrets
from fastapi import FastAPI, Form, Cookie, HTTPException, Response
from fastapi.responses import HTMLResponse

app = FastAPI()
USERS = {"alice": {"email": "alice@example.com"}}
SESSIONS = {}  # {session_id: {"user": ..., "csrf": ...}}

def get_session(sid):
    if sid not in SESSIONS:
        raise HTTPException(401, "로그인이 필요합니다.")
    return SESSIONS[sid]

@app.get("/login")
def login(response: Response, mode: str = "vulnerable"):
    sid, csrf = secrets.token_hex(16), secrets.token_hex(16)
    SESSIONS[sid] = {"user": "alice", "csrf": csrf}
    response.set_cookie("session_id", sid, httponly=True,
                        samesite="strict" if mode == "safe" else "lax")
    return {"mode": mode, "email": USERS["alice"]["email"], "csrf_token": csrf}

# ❌ 취약: 쿠키만 확인, CSRF 토큰 검증 없음
@app.post("/profile/email/vulnerable", response_class=HTMLResponse)
def change_vulnerable(new_email: str = Form(...), session_id: str | None = Cookie(None)):
    USERS[get_session(session_id)["user"]]["email"] = new_email
    return f"[취약] 이메일 변경: {new_email}"

# ✅ 안전한 폼: 서버가 발급한 CSRF 토큰을 hidden 필드에 삽입
@app.get("/profile/safe-form", response_class=HTMLResponse)
def safe_form(session_id: str | None = Cookie(None)):
    csrf = get_session(session_id)["csrf"]
    return f"""<form action="/profile/email/safe" method="post">
      <input type="hidden" name="csrf_token" value="{csrf}">
      <input type="email" name="new_email" required>
      <button>이메일 변경</button></form>"""

# ✅ 안전: 세션의 토큰과 폼 토큰 일치 여부 검증
@app.post("/profile/email/safe", response_class=HTMLResponse)
def change_safe(new_email: str = Form(...), csrf_token: str = Form(...),
                session_id: str | None = Cookie(None)):
    s = get_session(session_id)
    if not secrets.compare_digest(csrf_token, s["csrf"]):
        raise HTTPException(403, "CSRF 토큰이 유효하지 않습니다!")
    USERS[s["user"]]["email"] = new_email
    return f"[안전] 이메일 변경: {new_email}"