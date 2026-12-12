from typing import Any

from fastapi import FastAPI, HTTPException
from mongita import MongitaClientDisk
from pydantic import BaseModel, Field, StrictStr

app = FastAPI()
client = MongitaClientDisk() # 로컬 디스크(./mongita_data 폴더)에 데이터를 저장하는 내장형 MongoDB 클라이언트 생성
users_collection = client.test_db.users # test_db를 생성하고 collection(테이블) 생성

# 현재 생성된 모든 컬렉션(테이블) 이름 출력
db = client.test_db
print(f"test_db의 컬렉션 이름: {db.list_collection_names()}")  # 출력: ['users']

if not users_collection.find_one({"username": "admin"}):
    users_collection.insert_one(
        {"username": "admin", "password": "super_secret_password"}
    )


# ❌ 취약한 모델: 필드 구조는 갖추었으나 타입을 Any(아무 타입이나 허용)로 설정
class VulnerableLoginRequest(BaseModel):
    username: Any = Field(..., example="admin")
    password: Any = Field(..., example="super_secret_password")


# ✅ 안전한 모델: 필드 구조는 동일하지만 타입을 StrictStr(순수 문자열만 허용)로 제한
class SafeLoginRequest(BaseModel):
    username: StrictStr = Field(..., example="admin")
    password: StrictStr = Field(..., example="super_secret_password")


@app.post("/login/vulnerable")
async def vulnerable_login(credentials: VulnerableLoginRequest):
    # credentials.password에 문자열 대신 {"$ne": "wrong-password"} 딕셔너리가 들어와도 통과됨
    user = users_collection.find_one(
        {"username": credentials.username, "password": credentials.password}
    )
    if user:
        return {"message": f"{credentials.username} 로그인 성공 (NoSQL 인젝션 성공)"}
    raise HTTPException(status_code=401, detail="로그인 실패")


@app.post("/login/safe")
async def safe_login(credentials: SafeLoginRequest):
    # credentials.password가 순수 문자열이 아니면 Pydantic 검증 단계에서 422 에러로 차단됨
    user = users_collection.find_one(
        {"username": credentials.username, "password": credentials.password}
    )
    if user:
        return {"message": f"{credentials.username} 안전하게 로그인 성공"}
    raise HTTPException(status_code=401, detail="로그인 실패")

############################################################3
# from fastapi import Body, FastAPI, HTTPException
# from mongita import MongitaClientDisk
# from pydantic import BaseModel, StrictStr

# app = FastAPI()

# # 로컬 디스크(./mongita_data 폴더)에 데이터를 저장하는 내장형 MongoDB 클라이언트 생성
# # 인메모리만 원할 경우 MongitaClientMemory() 사용 가능
# client = MongitaClientDisk()
# db = client.test_db
# users_collection = db.users

# # 테스트용 초기 관리자 계정 생성 (중복 방지)
# if not users_collection.find_one({"username": "admin"}):
#     users_collection.insert_one(
#         {"username": "admin", 
#          "password": "super_secret_password"}
#     )


# # ❌ 1. 취약한 로그인 엔드포인트 (pymongo와 동일한 문법)
# @app.post("/login/vulnerable")
# async def vulnerable_login(payload: dict = Body(...)):
#     username = payload.get("username")
#     password = payload.get("password")

#     # 위험: 입력값을 그대로 딕셔너리 쿼리에 바인딩
#     # 공격자가 password에 {"$ne": "wrong-password"}를 넣으면 Mongita가 이를 쿼리 연산자로 해석함
#     user = users_collection.find_one({"username": username, "password": password})

#     if user:
#         return {"message": f"{username} 로그인 성공 (NoSQL 인젝션 성공)"}
#     raise HTTPException(status_code=401, detail="로그인 실패")


# # ✅ 2. 안전한 로그인 엔드포인트
# class LoginRequest(BaseModel):
#     username: StrictStr
#     password: StrictStr


# @app.post("/login/safe")
# async def safe_login(credentials: LoginRequest):
#     # 안전: Pydantic의 StrictStr이 순수 문자열 외의 딕셔너리/연산자 주입을 원천 차단
#     user = users_collection.find_one(
#         {"username": credentials.username, "password": credentials.password}
#     )

#     if user:
#         return {"message": f"{credentials.username} 안전하게 로그인 성공"}
#     raise HTTPException(status_code=401, detail="로그인 실패")

# uvicorn 07_Nosql_Injection:app --reload
'''

"$ne"는 MongoDB 및 Mongita에서 사용하는 비교 쿼리 연산자로, 
"Not Equal (같지 않음)"의 약자입니다. SQL의 != 또는 <> 연산자와 동일한 기능을 수행합니다.

동작 원리 : 문법: { 필드명: { "$ne": 비교할_값 } }
의미: 지정한 필드의 값이 비교할_값과 일치하지 않는 모든 문서를 찾습니다. (해당 필드가 아예 없는 문서도 포함됩니다.)
admin 계정의 실제 비밀번호(super_secret_password)는 당연히 "wrong-password"와 다르므로 조건이 무조건 참(True)이 되어 인증을 우회하게 됩니다.

swagger에서 테스트 시, 취약한 엔드포인트에 아래와 같이 입력하면 NoSQL 인젝션이 발생함
{
  "username": "admin",
  "password": {"$ne": "wrong-password"}
}
'''
