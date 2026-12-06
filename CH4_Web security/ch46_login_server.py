from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI()

# 1. 로그인 페이지 (input[name="username"], input[name="password"], button[type="submit"] 포함)
@app.get("/login", response_class=HTMLResponse)
def login_page():
    return """
    <html>
        <body>
            <h2>학생 포털 로그인</h2>
            <form action="/dashboard" method="post">
                <input type="text" name="username" placeholder="아이디" /><br>
                <input type="password" name="password" placeholder="비밀번호" /><br>
                <button type="submit">로그인</button>
            </form>
        </body>
    </html>
    """

# 2. 로그인 후 이동하는 대시보드 페이지 (.data-element-selector 클래스 포함)
@app.post("/dashboard", response_class=HTMLResponse)
def dashboard(username: str = Form(...), password: str = Form(...)):
    if username == "student01" and password == "pass1234":
        return f"""
        <html>
            <body>
                <h2>{username}님의 대시보드</h2>
                <p class="data-element-selector">보안 등급: 우수</p>
                <p class="data-element-selector">수강 과목: 웹 애플리케이션 보안 (ch47_scrape-with-PlayWright.py)</p>
            </body>
        </html>
        """
    return "<h3>로그인 실패: 아이디 또는 비밀번호가 틀렸습니다.</h3>"

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)