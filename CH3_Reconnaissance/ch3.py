############# 5. web-technology-fingerprinting-with-wappalyzer.py
# import warnings
# warnings.filterwarnings("ignore", category=UserWarning)

# from Wappalyzer import Wappalyzer, WebPage

# url = 'https://www.google.com'
# webpage = WebPage.new_from_url(url)

# wappalyzer = Wappalyzer.latest()
# technologies = wappalyzer.analyze(webpage)

# for technology in technologies:
#     print(f'Technology: {technology}')

import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
from Wappalyzer import Wappalyzer, WebPage

# 분석할 사이트 목록
urls = [
    "https://www.w3schools.com",
    "https://www.python.org",
    "https://www.naver.com",
    "https://www.github.com",
    "https://www.wikipedia.org",
]

wappalyzer = Wappalyzer.latest()  # DB는 한 번만 로드

def analyze_site(url):
    try:
        webpage = WebPage.new_from_url(url, timeout=15)
        techs = wappalyzer.analyze(webpage)
        return url, sorted(techs), None
    except Exception as e:
        return url, [], str(e)

results = []
with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(analyze_site, u) for u in urls]
    for f in as_completed(futures):
        url, techs, error = f.result()
        results.append({
            "url": url,
            "technologies": ", ".join(techs),
            "count": len(techs),
            "error": error,
        })
        print(f"[완료] {url} -> {len(techs)}개 감지" if not error else f"[실패] {url}: {error}")

df = pd.DataFrame(results)
print(df)

############# 4. security-headers-check.py
# import requests

# def check_security_headers(url):
#     # 1. URL에 http:// 또는 https://가 없으면 자동으로 https:// 추가
#     if not url.startswith(('http://', 'https://')):
#         url = 'https://' + url

#     # 봇 차단 방지를 위한 User-Agent 설정
#     headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

#     try:
#         response = requests.get(url, headers=headers, timeout=10)
#     except requests.exceptions.RequestException as e:
#         print(f"\n[오류] 사이트에 접속할 수 없습니다: {e}")
#         return

#     # 서버 응답 헤더의 키값을 모두 소문자로 변환하여 대소문자 차이로 인한 오탐 방지
#     res_headers = {k.lower(): v for k, v in response.headers.items()}

#     # 2. 보안 헤더별 중요도(배점, 총 100점) 및 누락 시 위험도 정의
#     security_policies = {
#         'content-security-policy': {
#             'name': 'Content-Security-Policy (CSP)',
#             'weight': 30,
#             'risk': 'XSS(크로스 사이트 스크립팅) 및 악성 스크립트 삽입 공격에 무방비로 노출될 수 있습니다.'
#         },
#         'strict-transport-security': {
#             'name': 'Strict-Transport-Security (HSTS)',
#             'weight': 25,
#             'risk': '암호화되지 않은 HTTP 통신으로 다운그레이드되어 중간자 공격(MITM) 및 패킷 스니핑 위험이 있습니다.'
#         },
#         'x-frame-options': {
#             'name': 'X-Frame-Options',
#             'weight': 20,
#             'risk': '외부 악성 사이트가 iframe으로 페이지를 삽입해 사용자 클릭을 유도하는 클릭재킹(Clickjacking) 위험이 있습니다.'
#         },
#         'x-content-type-options': {
#             'name': 'X-Content-Type-Options',
#             'weight': 15,
#             'risk': '브라우저가 파일 형식을 임의로 추측(MIME 스니핑)하여 위장된 악성 스크립트를 실행할 위험이 있습니다.'
#         },
#         'referrer-policy': {
#             'name': 'Referrer-Policy',
#             'weight': 10,
#             'risk': '타 사이트로 이동 시 현재 페이지의 URL 경로 및 민감한 파라미터 정보가 외부로 유출될 수 있습니다.'
#         }
#     }

#     total_score = 0
#     found_count = 0
#     missing_list = []

#     print(f"\n{'='*65}")
#     print(f"🔍 보안 헤더 점검 결과: {response.url}")
#     print(f"{'='*65}")

#     # 3. 헤더 존재 여부 점검 및 점수 합산
#     for key, info in security_policies.items():
#         if key in res_headers:
#             total_score += info['weight']
#             found_count += 1
#             # 값이 너무 길 경우 가독성을 위해 60자까지만 출력
#             val = res_headers[key]
#             display_val = val if len(val) <= 60 else val[:57] + "..."
#             print(f"✅ [적용됨] {info['name']} (+{info['weight']}점)")
#             print(f"   └─ 설정값: {display_val}")
#         else:
#             print(f"❌ [누락됨] {info['name']} (0/{info['weight']}점)")
#             missing_list.append(info)

#     # 4. 총점 기준 보안 등급(A~F) 산출
#     if total_score >= 90:
#         grade = 'A (매우 우수)'
#     elif total_score >= 70:
#         grade = 'B (양호)'
#     elif total_score >= 50:
#         grade = 'C (보통)'
#     elif total_score >= 30:
#         grade = 'D (미흡)'
#     else:
#         grade = 'F (위험)'

#     print(f"\n{'-'*65}")
#     print(f"📊 종합 평가: {found_count}/{len(security_policies)}개 적용 | 총점: {total_score}점 / 100점 | 보안 등급: [{grade}]")
#     print(f"{'-'*65}")

#     # 5. 누락된 헤더별 보안 위험 요약 출력
#     if missing_list:
#         print("\n⚠️ [누락된 보안 헤더 및 잠재적 위험 요약]")
#         for item in missing_list:
#             print(f" • {item['name']}: {item['risk']}")
#     else:
#         print("\n🎉 모든 핵심 보안 헤더가 완벽하게 적용되어 있습니다!")

# if __name__ == "__main__":
#     website_url = input("점검할 웹사이트 URL을 입력하세요 (예: naver.com): ").strip()
#     check_security_headers(website_url)


# '''
# 특정 웹사이트의 HTTP 응답 헤더(Response Headers)를 분석하여, 필수 웹 보안 설정(보안 헤더)이 제대로 적용되어 있는지 점검하는 기초 보안 진단 스크립트
# '''

# import requests

# def check_security_headers(url):
#     response = requests.get(url)
#     headers = response.headers
#     security_headers = {
#     'Content-Security-Policy': 'Content Security Policy (CSP) header is missing!',
#     'Strict-Transport-Security': 'Strict Transport Security (HSTS) header is missing!',
#     'X-Content-Type-Options': 'X-Content-Type-Options header is missing!',
#     'X-Frame-Options': 'X-Frame-Options header is missing!',
#     'Referrer-Policy': 'Referrer Policy header is missing!'
#     }
#     for header, message in security_headers.items():
#         if header not in headers:
#             print(message)
#         else:
#             print(f'{header}: {headers[header]}')

# # Example usage
# if __name__ == "__main__":
#     website_url = input("Enter the URL to check security headers: ")
#     check_security_headers(website_url)

########## 3. http-headers-analysis.py 
# import requests
# url = 'https://example.com'
# response = requests.get(url)
# headers = response.headers
# # Extract and analyze headers
# server = headers.get('Server')
# print(f'Server: {server}')
# print(f'Headers: {headers}')
# print(f'Content-Type: {headers.get("Content-Type")}')

########## 2. JS-analysis.py

# import re
# import requests
# url = 'https://example.com'
# response = requests.get(url)
# javascript_code = response.text
# # Search for specific JavaScript libraries/frameworks
# libraries = re.findall(r'someLibraryName',
# javascript_code)
# if libraries:
#     print('SomeLibraryName is used.')
    
###########################

# import re
# import requests

# # 1. 실제 라이브러리를 쓰는 웹사이트 주소로 변경 (예: 네이버, 다음 등)
# url = 'https://www.jquery.com' 

# headers = {'User-Agent': 'Mozilla/5.0'}
# response = requests.get(url, headers=headers)

# ############# simple example: Check for specific JavaScript library usage #############
# some_code = response.text
# # Search for specific JavaScript libraries/frameworks
# libraries = re.findall(r'react|vue|angular|jquery|swiper', some_code, re.IGNORECASE)
# print(f"Found libraries: {libraries}\n")
# if libraries:
#     print('SomeLibraryName is used.')
# else:
#     print('SomeLibraryName is not used.\n\n')
    
# ############## 실제 라이브러리를 쓰는 웹사이트 주소로 변경 (예: 네이버, 다음 등)############
# html_code = response.text

# # 2. 찾을 라이브러리 목록
# targets = ['jquery', 'react', 'swiper']

# # 리스트에서 라이브러리 이름을 하나씩 꺼내서 검사
# for lib in targets:
#     # finditer 결과를 리스트로 변환하면 개수와 위치를 한 번에 얻을 수 있음
#     matches = list(re.finditer(lib, html_code, re.IGNORECASE))
    
#     if matches:
#         print(f"'{lib}' 라이브러리가 사용되고 있습니다. (발견 횟수: {len(matches)}회)")
#         for match in matches:
#             print(f"  - 발견 위치: {match.start()} ~ {match.end()}")
#     else:
#         print(f"'{lib}' 라이브러리를 찾지 못했습니다.")

# ########## 1. HTML-analysis.py
# from bs4 import BeautifulSoup
# import requests
# url = 'https://example.com'
# response = requests.get(url)
# soup = BeautifulSoup(response.content, 'html.parser')

# # Extract script tags to find JavaScript libraries
# script_tags = soup.find_all('script')
# print("JavaScript Libraries:")
# print("---------------------")
# for script in script_tags:
#     print(script.get('src'))

# # Extract CSS links to find CSS frameworks
# css_links = soup.find_all('link', {'rel': 'stylesheet'})
# print("\nCSS Frameworks:")
# print("---------------------")
# for link in css_links:
#     print(link.get('href'))