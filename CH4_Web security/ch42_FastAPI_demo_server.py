from fastapi import FastAPI, HTTPException
import sqlite3
import uvicorn

app = FastAPI()

# 메모리 내 임시 DB 생성
conn = sqlite3.connect(":memory:", check_same_thread=False)
conn.execute("CREATE TABLE users (id INTEGER, username TEXT, role TEXT)")
conn.execute("INSERT INTO users VALUES (1, 'admin', 'Administrator'), (2, 'student1', 'User')")
conn.commit()

# 1. 취약한 엔드포인트 (스캐너 실행 시 500 에러 반환)
@app.get("/vulnerable/search")
def vulnerable_search(q: str):
    try:
        query = f"SELECT username, role FROM users WHERE username = '{q}'"
        result = conn.execute(query).fetchall()
        return {"data": result}
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=str(e))

# 2. 안전한 엔드포인트 (파라미터 바인딩 적용 - 스캐너 실행 시 안전 판정)
@app.get("/secure/search")
def secure_search(q: str):
    query = "SELECT username, role FROM users WHERE username = ?"
    result = conn.execute(query, (q,)).fetchall()
    return {"data": result}

if __name__ == "__main__":
    # 127.0.0.1:8000 포트로 서버 실행
    uvicorn.run(app, host="127.0.0.1", port=8000)