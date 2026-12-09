'''
원본 서버는 경로 구분자(;)를 무시하고, 가상의 캐시 서버는 확장자(.js, .css 등)만 보고 무조건 캐싱하는 상황을 구현했습니다.
앞단에 따로 띄워야 하는 Proxy 캐시 서버의 역할(요청 가로채기 → 캐시 확인 → 응답 저장 및 반환)을, 별도의 서버 프로그램 대신 FastAPI 내부의 미들웨어(cache_middleware) 코드로 구현하여 대체

미들웨어(Middleware)는 클라이언트의 요청(Request)이 실제 API 함수에 도착하기 전과, 처리된 응답(Response)이 클라이언트에게 돌아가기 직전에 
중간에서 가로채어 공통 작업을 수행하는 소프트웨어 계층입니다.
- 공항의 보안 검색대나 건물의 안내 데스크를 떠올리면 이해하기 쉽습니다. 모든 방문객(요청)이 목적지(API 엔드포인트)로 가기 전에 반드시 거쳐야 하는 관문입니다.

- Proxy 서버, 로드 밸런서, 인증/권한 부여, 로깅, 캐싱 등 다양한 용도로 활용됩니다.
- FastAPI에서는 @app.middleware("http") 데코레이터를 사용하여 미들웨어를 정의할 수 있습니다. 
- 캐시 서버는 요청된 리소스를 임시로 저장하여, 동일한 요청이 들어왔을 때 원본 서버에 다시 요청하지 않고 빠르게 응답할 수 있도록 도와주는 역할을 합니다.
- 캐시 서버는 일반적으로 정적 리소스(이미지, CSS, JS 파일 등)에 대해 캐싱을 수행하며, 요청된 리소스가 캐시에 존재하면 원본 서버에 요청하지 않고 캐시된 데이터를 반환합니다.
- 캐시 서버는 요청된 리소스가 캐시에 존재하지 않으면 원본 서버에 요청을 전달하고, 원본 서버의 응답을 캐시에 저장한 후 클라이언트에게 반환합니다.
'''

import uvicorn
from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import PlainTextResponse

app = FastAPI()

# 가상의 캐시 저장소
CACHE_STORE: dict[str, str] = {}

# 가상의 사용자 데이터베이스
USERS = {
    "victim_token": {"username": "alice", "secret_api_key": "SECRET-1234-ABCD"},
    "attacker_token": {"username": "eve", "secret_api_key": "EVE-9999-XXXX"},
}

# 1. 캐시 서버 역할 (FastAPI 미들웨어로 시뮬레이션)
@app.middleware("http")
async def cache_middleware(request: Request, call_next):
    path = request.url.path
    is_static_ext = path.endswith((".js", ".css", ".png"))

    # [Cache HIT] 정적 확장자로 끝나고 캐시에 존재하면 인증 없이 즉시 반환
    if is_static_ext and path in CACHE_STORE:
        print(f"[Cache HIT] 캐시에서 민감한 데이터 반환: {path}")
        return PlainTextResponse(content=CACHE_STORE[path], status_code=200)

    # 원본 서버로 요청 전달
    response = await call_next(request)

    # [Cache STORE] 정적 확장자이고 응답이 200 OK이면 응답 본문을 캐시에 저장
    if is_static_ext and response.status_code == 200:
        response_body = b""
        async for chunk in response.body_iterator:
            response_body += chunk
        
        body_text = response_body.decode("utf-8")
        print(f"[Cache STORE] 캐시에 민감한 데이터 저장됨: {path}")
        CACHE_STORE[path] = body_text

        return Response(
            content=response_body,
            status_code=response.status_code,
            headers=dict(response.headers),
            media_type=response.media_type,
        )

    return response


# 2. 원본(Origin) 서버 역할
@app.get("/profile")
@app.get("/profile;{extra:path}")
async def get_profile(extra: str = "", authorization: str | None = Header(default=None)):
    user = USERS.get(authorization)
    
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")

    return PlainTextResponse(
        content=f"User: {user['username']}, Secret Key: {user['secret_api_key']}"
    )

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)