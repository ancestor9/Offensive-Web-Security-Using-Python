########################################## requests 기반 서버 응답 헤더 및 404 핑거프린트 점검 스크립트 ################################
import urllib
import requests

HEADERS = {"User-Agent": "DependencyScanner/1.0"}
RISKY_HEADERS = ["server", "x-powered-by", "x-aspnet-version"]


def inspect_server_headers(target_url: str):
    print(f"[*] '{target_url}' 서버 응답 헤더 및 핑거프린팅 분석 시작...\n")

    try:
        response = requests.get(target_url, headers=HEADERS, timeout=5)
    except requests.RequestException as e:
        print(f"요청 실패: {e}")
        return

    # requests는 404, 500 같은 상태 코드에서도 예외 없이 응답 헤더를 돌려줍니다.
    print(f"HTTP 상태 코드: {response.status_code}")
    print("--- [HTTP Response Headers] ---")
    for key, val in response.headers.items():
        if key.lower() in RISKY_HEADERS:
            print(f"⚠️ [노출 위험 헤더 발견] {key}: {val}")
        else:
            print(f"  {key}: {val}")


def check_404_fingerprint(target_url: str):
    # 의도적으로 존재하지 않는 경로 요청
    test_404_url = f"{target_url.rstrip('/')}/non_existent_page_12345"
    print(f"\n[*] 404 핑거프린트 점검: {test_404_url}")

    try:
        response = requests.get(test_404_url, headers=HEADERS, timeout=5)
    except requests.RequestException as e:
        print(f"요청 실패: {e}")
        return

    body = response.text

    # 6장 93p: 특정 프레임워크 시그니처 대조 예시
    if "The page you were looking for doesn't exist" in body:
        print("🎯 [탐지 성공] Ruby on Rails 기본 404 페이지 시그니처 포착!")
    elif "Express" in body or "Cannot GET" in body:
        print("🎯 [탐지 성공] Node.js / Express 기본 404 시그니처 포착!")
    else:
        print("  - 커스텀 404 페이지이거나 알려지지 않은 식별자입니다.")


if __name__ == "__main__":
    url = input(
        "점검할 웹사이트 URL 입력 (예: http://localhost:8000 또는 https://example.com): "
    ).strip()
    if not url:
        url = "https://example.com"
    inspect_server_headers(url)
    check_404_fingerprint(url)

################################ urlib 기반 서버 응답 헤더 및 404 핑거프린트 점검 스크립트 ################################
# import urllib.request
# import urllib.error

# def inspect_server_headers(target_url: str):
#     print(f"[*] '{target_url}' 서버 응답 헤더 및 핑거프린팅 분석 시작...\n")
    
#     req = urllib.request.Request(target_url, headers={"User-Agent": "DependencyScanner/1.0"})
#     try:
#         with urllib.request.urlopen(req) as response:
#             headers = response.headers
#             print("--- [HTTP Response Headers] ---")
#             for key, val in headers.items():
#                 if key.lower() in ["server", "x-powered-by", "x-aspnet-version"]:
#                     print(f"⚠️ [노출 위험 헤더 발견] {key}: {val}")
#                 else:
#                     print(f"  {key}: {val}")
#     except urllib.error.HTTPError as e:
#         print(f"HTTP 상태 코드: {e.code}")

# def check_404_fingerprint(target_url: str):
#     # 의도적으로 존재하지 않는 경로 요청
#     test_404_url = f"{target_url.rstrip('/')}/non_existent_page_12345"
#     print(f"\n[*] 404 핑거프린트 점검: {test_404_url}")
    
#     req = urllib.request.Request(test_404_url, headers={"User-Agent": "DependencyScanner/1.0"})
#     try:
#         with urllib.request.urlopen(req) as response:
#             body = response.read().decode('utf-8', errors='ignore')
#     except urllib.error.HTTPError as e:
#         body = e.read().decode('utf-8', errors='ignore')
    
#     # 6장 93p: 특정 프레임워크 시그니처 대조 예시
#     if "The page you were looking for doesn't exist" in body:
#         print("🎯 [탐지 성공] Ruby on Rails 기본 404 페이지 시그니처 포착!")
#     elif "Express" in body or "Cannot GET" in body:
#         print("🎯 [탐지 성공] Node.js / Express 기본 404 시그니처 포착!")
#     else:
#         print("  - 커스텀 404 페이지이거나 알려지지 않은 식별자입니다.")

# if __name__ == "__main__":
#     url = input("점검할 웹사이트 URL 입력 (예: http://localhost:8000 또는 https://example.com): ").strip()
#     if not url:
#         url = "https://example.com"
#     inspect_server_headers(url)
#     check_404_fingerprint(url)