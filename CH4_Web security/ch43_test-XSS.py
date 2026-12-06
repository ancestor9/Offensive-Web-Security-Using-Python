
import requests
from urllib.parse import quote

# Target URL to test for XSS vulnerability
target_url = "https://example.com/page?id="

# Payloads for testing, modify as needed
xss_payloads = [ "<script>alert('XSS')</script>", "<img src='x' onerror='alert(\"XSS\")'>", "<svg/onload=alert('XSS')>" ]

def test_xss_vulnerability(url, payload):
    # Encode the payload for URL inclusion
    encoded_payload = quote(payload)

    # Craft the complete URL with the encoded payload
    test_url = f"{url}{encoded_payload}"
    print(f"Testing URL: {test_url}")

    try:
        # Send a GET request to the target URL with the payload
        response = requests.get(test_url)

        # Check the response for indications of successful exploitation
        if payload in response.text:
            print(f"XSS vulnerability found! Payload: {payload}\n")
        else:
            print(f"No XSS vulnerability with payload: {payload}\n")

    except requests.RequestException as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    # Test each payload against the target URL for XSS vulnerability
    for payload in xss_payloads:
        test_xss_vulnerability(target_url, payload)

# ############# ch45_FastAPI_xss_demo.py 와 연동 #####################
# import requests
# from urllib.parse import quote

# # 로컬 실습 서버의 취약 엔드포인트를 대상으로 지정
# target_url = "http://127.0.0.1:8000/vulnerable/greet?name="

# xss_payloads = [
#     "<script>alert('XSS')</script>",
#     "<img src='x' onerror='alert(\"XSS\")'>",
#     "<svg/onload=alert('XSS')>"
# ]

# ''''''
# # quote(payload) : 문자열 안의 특수문자와 공백을 URL에서 안전하게 전송할 수 있는 형태(% 인코딩, Percent-encoding)로 변환
# Ch.42 (requests.get(url, params={...})): requests 라이브러리의 params 옵션을 사용하면 내부적으로 이 URL 인코딩을 자동으로 처리해 줍니다.   
# Ch.45 (f"{url}{quote(payload)}"): params를 쓰지 않고 f-string으로 직접 URL 문자열을 이어 붙였기 때문에, 
# 개발자가 명시적으로 quote() 함수를 호출해 인코딩해 준 것입니다. 
# (실무에서는 params={"name": payload} 방식을 쓰는 것이 훨씬 깔끔하고 실수를 줄일 수 있습니다.)
# ''''''
# def test_xss_vulnerability(url, payload):
#     encoded_payload = quote(payload)
#     test_url = f"{url}{encoded_payload}"
#     print(f"Testing URL: {test_url}")

#     try:
#         response = requests.get(test_url)
#         # 응답 본문에 특수문자가 변환되지 않고 원본 페이로드가 그대로 존재하면 취약 의심
#         if payload in response.text:
#             print(f"[!] XSS 취약점 의심! Payload: {payload}")
#         else:
#             print(f"[-] 탐지되지 않음: {payload}")
#     except requests.RequestException as e:
#         print(f"요청 실패: {e}")

# if __name__ == "__main__":
#     for payload in xss_payloads:
#         test_xss_vulnerability(target_url, payload)
        
# '''
# # 응답 본문에 특수문자가 변환되지 않고 원본 페이로드가 그대로 존재하면 취약 의심
# 같은 특수문자가 날것 그대로 HTML 응답에 섞여 들어가는 순간, 데이터(텍스트)가 명령어(코드)로 변질되기 때문입니다. 
# (Ch.41의 SQL Injection에서 따옴표 ' 하나가 SQL 구조를 깨뜨려 데이터를 명령어로 바꾼 것과 완전히 같은 원리입니다.)
# '''
        
##################################################
# import requests
# from bs4 import BeautifulSoup

# # Send a GET request to the website
# url = 'https://example.com'
# response = requests.get(url)

# # Parse HTML content using Beautiful Soup
# soup = BeautifulSoup(response.text, 'html.parser')

# # Extract specific data
# title = soup.find('title').text
# print(f"Website title: {title}")

# # Find all links on the page
# links = soup.find_all('a')
# for link in links:
#     print(link.get('href'))