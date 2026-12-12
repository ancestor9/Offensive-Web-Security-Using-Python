"""5장 실습용 로컬 API 서버 (스캐너 테스트 대상).

실행: python ch5_server.py   (pip install fastapi uvicorn)
"""
import json

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

VALID_TOKEN = "test_token"
CONFIG = {"theme": "dark"}


@app.get("/api/v1/config")
async def get_config():
    return CONFIG

@app.post("/api/v1/config")
async def update_config(request: Request):
    # 본문이 비어 있거나 JSON이 아니면 빈 dict로 취급
    try:
        payload = json.loads((await request.body()) or b"{}")
    except json.JSONDecodeError:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    if not isinstance(payload, dict):
        return JSONResponse({"error": "JSON object expected"}, status_code=400)

    # 단계별 에러 힌트 -> 스캐너의 Shape 추론 테스트 대상
    if "auth_token" not in payload:
        return JSONResponse(
            {"error": "Missing required field: auth_token"}, status_code=400
        )
    if payload["auth_token"] != VALID_TOKEN:
        return JSONResponse({"error": "Invalid auth_token"}, status_code=401)
    if "settings" not in payload:
        return JSONResponse(
            {"error": "Missing required field: settings"}, status_code=400
        )

    CONFIG.update(payload["settings"])
    return {"status": "updated", "config": CONFIG}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8080)