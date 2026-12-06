############# 로컬 FastAPI 서버(127.0.0.1:8000)에서 사용자 입력이 HTML로 그대로 반환될 때와 이스케이프 처리될 때의 차이를 비교합니다.
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import html
import uvicorn

app = FastAPI()

# 1. 취약한 엔드포인트: 사용자 입력을 HTML에 그대로 삽입 (반사형 XSS 발생)
@app.get("/vulnerable/greet", response_class=HTMLResponse)
def vulnerable_greet(name: str = "학생"):
    return f"""
    <html>
        <body>
            <h2>안녕하세요, {name}님!</h2>
        </body>
    </html>
    """

# 2. 안전한 엔드포인트: html.escape()로 특수문자를 안전한 HTML 엔티티로 변환
@app.get("/secure/greet", response_class=HTMLResponse)
def secure_greet(name: str = "학생"):
    safe_name = html.escape(name)
    return f"""
    <html>
        <body>
            <h2>안녕하세요, {safe_name}님!</h2>
        </body>
    </html>
    """

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
    
'''
주소창에 아래 주소를 복사해 접속합니다.
http://127.0.0.1:8000/vulnerable/greet?name=<script>alert('XSS')</script>
http://127.0.0.1:8000/secure/greet?name=<script>alert('XSS')</script>

'''