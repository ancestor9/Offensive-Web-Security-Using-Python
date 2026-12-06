
'''
IDOR(Insecure Direct Object Reference, 부적절한 직접 객체 참조)는 로그인한 사용자가 URL이나 파라미터의 식별자(id, 파일명, 주문번호 등)만 변경했을 때, 
서버가 "요청한 사람이 이 데이터의 진짜 주인인지" 검증하지 않고 타인의 데이터를 그대로 보여주는 취약점입니다. 
(OWASP Top 10 1위인 Broken Access Control의 가장 대표적인 유형입니다.)
'''
from fastapi import FastAPI, Header, HTTPException
import uvicorn

app = FastAPI()

users = {
    "123": {"username": "alice", "salary": "5,000만원"},
    "124": {"username": "bob", "salary": "7,500만원"},
}

def login(x_user_id: str = Header(None)):
    if x_user_id not in users:
        raise HTTPException(401, "로그인이 필요합니다.")
    return x_user_id

# 취약: 로그인만 확인 → 남의 id도 조회됨 (IDOR)
@app.get("/vulnerable/user")
def vulnerable(id: str, x_user_id: str = Header(None)):
    login(x_user_id)
    return users.get(id) or HTTPException(404)

# 안전: 본인 id만 조회 가능
@app.get("/secure/user")
def secure(id: str, x_user_id: str = Header(None)):
    if login(x_user_id) != id:
        raise HTTPException(403, "본인 정보만 조회할 수 있습니다.")
    return users[id]

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
    
'''
curl "localhost:8000/vulnerable/user?id=124" -H "X-User-Id: 123"  # bob 정보 노출
curl "localhost:8000/secure/user?id=124" -H "X-User-Id: 123"      # 403
'''


#########################################
# from fastapi import FastAPI
# import uvicorn

# app = FastAPI()

# # 메모리 내 임시 사용자 데이터 (DB 역할)
# users = {
#     '123': {'username': 'alice', 'email': 'alice@example.com'},
#     '124': {'username': 'bob', 'email': 'bob@example.com'}
# }

# @app.get("/user")
# def get_user(id: str | None = None):
#     user_data = users.get(id)
#     return user_data

# if __name__ == "__main__":
#     uvicorn.run(app, host="127.0.0.1", port=8000)