import requests

def check_sql_injection(base_url, param_name):
    payloads = ["'", '"', "';--", "')", "' OR 1=1--", "' OR '1'='1", "'='", "1'1"]
    
    # DB 에러 시 서버 응답에 자주 등장하는 대표 키워드 목록
    error_keywords = [
        "error", "exception", "sqlite", "syntax", 
        "sql", "warning", "unrecognized token", "sequelize"
    ]

    for payload in payloads:
        # 문자열 단순 결합 대신 params를 사용하면 특수문자/공백이 안전하게 URL 인코딩됨
        response = requests.get(base_url, params={param_name: payload})
        response_text = response.text.lower()

        # 조건 1: 서버 내부 오류(500 Internal Server Error) 발생 여부 확인
        # 조건 2: 응답 본문에 DB 에러 관련 키워드 포함 여부 확인
        if response.status_code == 500 or any(kw in response_text for kw in error_keywords):
            print(f"\n\n[!] SQL Injection 취약점 탐지 성공!")
            print(f"    - 공격 URL: {response.url}")
            print(f"    - 상태 코드: {response.status_code}")
            print(f"    - 서버 에러 원문: {response.text[:500]}")
            return

    print("[-] SQL Injection 취약점이 탐지되지 않았습니다.")

if __name__ == '__main__':
    # example.com 대신 실제 취약점이 있는 OWASP Juice Shop 검색 API 지정
    target_url = "http://localhost:3000/#/"
    check_sql_injection(target_url, "q")
    
    # 메인 페이지("/")가 아니라 실제 DB 쿼리가 실행되는 백엔드 API 주소를 입력
    target_url = "http://localhost:3000/rest/products/search"
    check_sql_injection(target_url, "q")
    
    # FastAPI Demo Server의 취약한 엔드포인트 테스트
    target_url = "http://localhost:8000/vulnerable/search"
    check_sql_injection(target_url, "q")
    
    # FastAPI Demo Server의 취약한 엔드포인트 테스트
    target_url = "http://localhost:8000/secure/search"
    check_sql_injection(target_url, "q")
    
'''
출력된 단 두 줄의 결과(상태 코드: 500과 unrecognized token: "'''") 안에는 공격자에게 백엔드 내부 구조를 그대로 알려주는 3가지 결정적인 힌트(단서)가 들어 있습니다.

1. 백엔드 DBMS 종류 힌트 (unrecognized token)
단서: unrecognized token이라는 에러 문구 자체입니다.

의미: MySQL은 You have an error in your SQL syntax, PostgreSQL은 syntax error at or near라고 출력하는 반면, unrecognized token은 SQLite 데이터베이스가 내뱉는 고유한 문법 오류 메시지입니다.

공격자의 활용: 공격자는 sqlite라는 단어가 직접 적혀 있지 않아도 백엔드 DB가 SQLite임을 즉시 눈치채고, 테이블 목록이 들어있는 sqlite_master를 조회해야겠다는 전략을 세웁니다.

2. SQL 쿼리의 따옴표 구조 힌트 ("'''")
단서: 에러 메시지 끝에 찍힌 따옴표 3개 ''' 입니다.

의미: 공격자가 보낸 입력값은 작은따옴표 1개(')뿐이었는데, 에러 메시지에는 3개(''')가 짝이 맞지 않는 토큰으로 잡혔습니다. 이는 백엔드 서버 코드가 사용자 입력값의 앞뒤를 작은따옴표로 감싸고 있다는 결정적 증거입니다.

원래 서버 쿼리 틀: WHERE username = '[입력값]'

공격자 입력(') 대입 후: WHERE username = ''' (앞의 두 개 ''는 빈 문자열로 닫히고, 마지막 세 번째 '가 혼자 남아 문법 오류 발생)

공격자의 활용: 공격자는 *"아, 내 입력값 앞뒤에 작은따옴표(')만 닫아주면 되고, 괄호())나 큰따옴표(")는 없구나!"*라고 백엔드 쿼리 문법을 100% 역추적합니다.

3. 웹 프레임워크 종류 힌트 ({"detail": ...})
단서: JSON 응답 키 이름이 "detail"인 형태입니다.

의미: 파이썬의 FastAPI 프레임워크가 HTTPException을 발생시킬 때 사용하는 기본 응답 포맷이 정확히 {"detail": "..."}입니다.

공격자의 활용: 서버가 Python + FastAPI + SQLite 조합으로 동작하고 있다는 전체 기술 스택(Tech Stack)을 한눈에 파악하게 됩니다
'''


#################################################################
# '''
# 스크립트의 "OK"는 "1차적인 초보 수준의 에러 노출 방어는 되어 있다" 정도로만 해석해야 하며, 
# 실제 서비스 배포 전 검증을 위해서는 앞서 다루신 SQLMap을 사용하거나 
# 백엔드 코드에서 파라미터 바인딩(Prepared Statement / ORM)이 적용되었는지 직접 확인해야 확실합니다.
# '''


# import requests
# def check_sql_injection(url):
#     payloads = ["'", '"', "';--", "')", "'OR 1=1--", "'OR '1'='1", "'='", "1'1"]
#     for payload in payloads:
#         test_url = f"{url}{payload}"
#         response = requests.get(test_url)
#         # Check for potential signs of SQL injection in the response
#         if "error" in response.text.lower() or "exception" in response.text.lower():
#             print(f"Potential SQL Injection Vulnerability found at: {test_url}")
#             return

#     print("No SQL Injection Vulnerabilities detected.")

# # Example usage:
# if __name__ == '__main__':
#     target_url = "http://example.com/login?id="
#     check_sql_injection(target_url)
    
# '''
# +----------------+-------------------------------------------------------+-------------------------------------------------------+
# | 구분           | 현재 코드 (requests 기반)                             | 이전 코드 (mitmproxy + SQLMap)                        |
# +----------------+-------------------------------------------------------+-------------------------------------------------------+
# | 탐지 기법      | 에러 기반(Error-based)만 가능                         | 블라인드(참/거짓, 시간 지연), 유니온, 에러 등         |
# |                | (에러 메시지를 숨기면 탐지 불가)                      | 모든 기법 지원                                        |
# +----------------+-------------------------------------------------------+-------------------------------------------------------+
# | 전송 방식      | GET 방식 URL 파라미터만 테스트 가능                   | GET, POST, JSON, 쿠키, HTTP 헤더까지 모두 테스트 가능 |
# +----------------+-------------------------------------------------------+-------------------------------------------------------+
# | 정확도(오탐)   | 웹페이지 본문에 원래 "error"라는 글자가 있으면        | 응답 길이, 상태 코드, 통계적 차이를 분석해 정밀 판별  |
# |                | 오탐 발생                                             |                                                       |
# +----------------+-------------------------------------------------------+-------------------------------------------------------+
# | URL 인코딩     | 'OR 1=1-- 같은 공백·특수문자가 인코딩 없이 붙어       | 브라우저와 동일한 규격으로 자동 인코딩하여 우회 전송  |
# |                | 일부 서버에서 차단됨                                  |                                                       |
# +----------------+-------------------------------------------------------+-------------------------------------------------------+
# '''

