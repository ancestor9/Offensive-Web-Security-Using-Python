import html
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Chapter 7 Secure Architecture Practice Server")

# ---------------------------------------------------------
# 1. 시큐어 아키텍처: 중앙 집중식 데이터 정화(Sanitizer) 모듈
# ---------------------------------------------------------
class DOMSanitizer:
    @staticmethod
    def sanitize_text(data: str, unsafe: bool = False) -> str:
        """
        7장 103p 예제: 기본적으로 HTML 이스케이프를 적용하고,
        unsafe=True 플래그가 명시될 때만 엄격히 제한된 처리 수행
        """
        if not unsafe:
            # 안전한 기본값: HTML 태그를 이스케이프 처리하여 XSS 원천 차단
            return html.escape(data)
        else:
            # 특수 케이스: 최소한의 위험 태그 제거 (실무에서는 DOMPurify 등 활용)
            return data.replace("<script>", "").replace("</script>", "")

# 가상의 가동 중인 DB 테이블 (메모리 구조)
db_messages = []

# ---------------------------------------------------------
# 2. Pydantic을 이용한 1차 입력 계층 검증 (API Layer)
# ---------------------------------------------------------
class MessageCreateRequest(BaseModel):
    sender: str = Field(..., min_length=2, max_length=20)
    content: str = Field(..., min_length=1, max_length=500)

# ---------------------------------------------------------
# 3. 다층 방어(Multi-layer Defense) 엔드포인트 구현
# ---------------------------------------------------------
@app.post("/api/v1/messages", status_code=status.HTTP_201_CREATED)
async def create_message(payload: MessageCreateRequest):
    """
    다층 방어 레이어:
    Layer 1 (API POST): Pydantic 타입/길이 검증
    Layer 2 (Central Sanitizer): 공통 Sanitizer로 데이터 정화
    Layer 3 (DB Write): 정화된 안전한 메시지만 DB에 저장
    """
    # 중앙 정화 모듈을 거쳐 안전한 텍스트로 변환
    safe_content = DOMSanitizer.sanitize_text(payload.content, unsafe=False)
    
    msg_id = len(db_messages) + 1
    record = {
        "id": msg_id,
        "sender": payload.sender,
        "content": safe_content  # 2차 정화 레이어를 거친 데이터 저장
    }
    db_messages.append(record)
    
    return {"status": "success", "data": record}

@app.get("/api/v1/messages")
async def get_messages():
    """
    Layer 4 & 5 (API GET & Client Read):
    클라이언트로 데이터 반환 시 이미 정화된 텍스트가 제공됨
    """
    return {"status": "success", "results": db_messages}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)