"""POST /api/v1/config 의 검증 단계를 1~5단계 순서대로 확인하는 테스트.

ch5_api_scaner.py 와 같은 폴더에 두고, 서버를 켠 뒤 실행하세요.
"""
from ch5_api_scaner import make_http_request

URL = "http://127.0.0.1:8080/api/v1/config"

STAGES = [
    ("1단계: JSON 객체가 아닌 본문 (리스트 전송)", [1, 2, 3]),
    ("2단계: auth_token 없음", {}),
    ("3단계: auth_token 값이 틀림", {"auth_token": "wrong"}),
    ("4단계: settings 없음", {"auth_token": "test_token"}),
    (
        "5단계: 모든 검증 통과",
        {"auth_token": "test_token", "settings": {"theme": "light"}},
    ),
]


def main():
    for title, payload in STAGES:
        res = make_http_request(URL, "POST", data=payload)
        print(f"[{title}]")
        print(f"    보낸 데이터 : {payload}")
        print(f"    상태 코드   : {res['status']}")
        print(f"    응답        : {res.get('body', res.get('error'))}\n")

    # 5단계 성공 후 GET으로 설정이 실제로 바뀌었는지 확인
    res = make_http_request(URL, "GET")
    print(f"[확인] GET 응답: {res.get('body', res.get('error'))}")


if __name__ == "__main__":
    main()