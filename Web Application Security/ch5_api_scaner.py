import asyncio
import json
import urllib.error
import urllib.request
from typing import Dict, List, Optional

HTTP_VERBS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
DEFAULT_URL = "http://127.0.0.1:8080/api/v1/config"


def make_http_request(
    url: str,
    verb: str,
    headers: Optional[Dict[str, str]] = None,
    data: Optional[dict] = None,
) -> dict:
    """단일 HTTP 요청을 수행하고 상태 코드와 응답 메시지를 반환합니다."""
    body = None
    if data is not None:  # 빈 dict({})도 JSON 본문으로 전송되도록 None 비교 사용
        body = json.dumps(data).encode("utf-8")

    req = urllib.request.Request(url, data=body, method=verb)
    req.add_header("User-Agent", "ReconScanner/1.0")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)

    try:
        with urllib.request.urlopen(req, timeout=2) as response:
            return {
                "verb": verb,
                "status": response.status,
                "allow_header": response.headers.get("Allow", "N/A"),
                "body": response.read().decode("utf-8", errors="replace"),
            }
    except urllib.error.HTTPError as e:
        return {
            "verb": verb,
            "status": e.code,
            "allow_header": e.headers.get("Allow", "N/A"),
            "body": e.read().decode("utf-8", errors="replace"),
        }
    except Exception as e:
        return {"verb": verb, "status": -1, "allow_header": "N/A", "error": str(e)}


async def scan_api_verbs(url: str) -> List[dict]:
    """5장 79p: 비동기로 모든 HTTP 메서드를 전송하여 허용 메서드를 스캔합니다."""
    print(f"[*] '{url}' 대상 HTTP 메서드(Verbs) 스캔 중...\n")
    loop = asyncio.get_running_loop()
    tasks = [
        loop.run_in_executor(None, make_http_request, url, verb)
        for verb in HTTP_VERBS
    ]
    return await asyncio.gather(*tasks)


def main():
    target_url = input(
        f"스캔할 API 엔드포인트 URL을 입력하세요 (기본: {DEFAULT_URL}): "
    ).strip() or DEFAULT_URL

    results = asyncio.run(scan_api_verbs(target_url))

    print("=========================================================")
    print(f"{'HTTP Verb':<10} | {'Status Code':<12} | {'Allow Header'}")
    print("=========================================================")
    for res in results:
        print(f"{res['verb']:<10} | {str(res['status']):<12} | {res['allow_header']}")

    # Shape 추론 테스트 예시 (입력한 엔드포인트 기준)
    print("\n---------------------------------------------------------")
    print("[*] Shape 추론 테스트 (POST 에러 힌트 수집)")
    res1 = make_http_request(target_url, "POST", data={})
    print(f"    - 빈 데이터 전송 시 응답: {res1.get('body', res1.get('error'))}")

    res2 = make_http_request(target_url, "POST", data={"auth_token": "test_token"})
    print(f"    - auth_token만 전송 시 응답: {res2.get('body', res2.get('error'))}")


if __name__ == "__main__":
    main()