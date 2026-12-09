import uvicorn
from fastapi import FastAPI, Header, Request, Response
from fastapi.responses import PlainTextResponse

app = FastAPI()

# 캐시 저장소: { "생성된_캐시_키": "저장된_응답_본문" }
CACHE_STORE: dict[str, str] = {}


def generate_cache_key(request: Request) -> str:
    """
    HTTP 요청에서 캐시 키(Cache Key)를 생성하는 함수
    일반적으로 'URL 경로(Path) + 정렬된 쿼리 파라미터(Query String)'로 구성됨
    """
    path = request.url.path
    # 쿼리 파라미터를 키 이름순으로 정렬하여 일관된 캐시 키 생성 (예: ?b=2&a=1 -> a=1&b=2)
    sorted_query = "&".join(
        f"{k}={v}" for k, v in sorted(request.query_params.items())
    )
    
    if sorted_query:
        return f"{path}?{sorted_query}"
    return path


@app.middleware("http")
async def cache_key_middleware(request: Request, call_next):
    # 1. 요청으로부터 캐시 키 추출 (헤더나 쿠키는 키에 포함되지 않음)
    cache_key = generate_cache_key(request)
    is_static_ext = request.url.path.endswith((".js", ".css", ".png"))

    # 2. 캐시 키 일치 여부 확인 (Cache HIT)
    if is_static_ext and cache_key in CACHE_STORE:
        print(f"[Cache HIT] Key: '{cache_key}'")
        return PlainTextResponse(
            content=CACHE_STORE[cache_key],
            headers={"X-Cache": "HIT", "X-Cache-Key": cache_key}
        )

    # 3. 캐시에 없으면 원본 서버로 전달 (Cache MISS)
    print(f"[Cache MISS] Key: '{cache_key}' -> 원본 서버로 전달")
    response = await call_next(request)

    # 4. 정적 확장자 규칙에 해당하면 생성된 캐시 키로 응답 저장
    if is_static_ext and response.status_code == 200:
        response_body = b""
        async for chunk in response.body_iterator:
            response_body += chunk

        CACHE_STORE[cache_key] = response_body.decode("utf-8")
        print(f"[Cache STORE] Key: '{cache_key}' 저장 완료")

        return Response(
            content=response_body,
            status_code=response.status_code,
            headers={
                **dict(response.headers),
                "X-Cache": "MISS",
                "X-Cache-Key": cache_key
            },
            media_type=response.media_type,
        )

    return response


@app.get("/api/data.js")
async def get_data(
    version: str = "1",
    user_role: str = Header(default="guest") # 캐시 키에 포함되지 않는 헤더(Unkeyed Input)
):
    return PlainTextResponse(
        content=f"Data Version: {version} | Generated for Role: {user_role}"
    )


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)