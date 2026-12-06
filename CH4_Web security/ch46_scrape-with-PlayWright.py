
################### ch47_login_server.py 와 연동 #####################
'''
로그인 없이 바로 접속할 수 있는 공개 페이지를 단순 조회하는 기본 템플릿이었다면, 이번 코드는 '로그인(인증) 후 페이지 이동을 기다렸다가 
내부 데이터를 수집'하는 인증 세션 기반 자동화 및 수집 코드
'''
from playwright.sync_api import sync_playwright

def scrape_data():
    with sync_playwright() as p:
        # headless=False로 설정하면 브라우저 창이 열려 자동 입력되는 과정이 보입니다.
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context()
        page = context.new_page()

        # 1. 로컬 로그인 페이지로 이동
        page.goto('http://127.0.0.1:8000/login')

        # 2. 아이디/비밀번호 입력 및 로그인 버튼 클릭
        page.fill('input[name="username"]', 'student01')
        page.fill('input[name="password"]', 'pass1234')
        page.click('button[type="submit"]')

        # 3. 대시보드 페이지 로딩 대기
        page.wait_for_load_state('load')

        # 4. 내부 데이터 추출
        data_elements = page.query_selector_all('.data-element-selector')
        scraped_data = [element.text_content() for element in data_elements]

        for data in scraped_data:
            print(data)

        context.close()

if __name__ == "__main__":
    scrape_data()

###################################################
'''
간이 XSS 탐지기의 한계를 극복하기 위한 다음 단계 도구가 바로 이 Playwright 기반 웹 스크래퍼입니다.
Playwright는 브라우저를 자동화하여 웹 페이지를 탐색하고, 동적 콘텐츠를 로드하며, JavaScript가 실행된 후의 최종 HTML을 가져올 수 있습니다.
이 스크래퍼는 단순히 HTTP 요청을 보내고 응답을 확인하는 것 이상의 기능을 제공하여, JavaScript에 의해 동적으로 생성되는 콘텐츠를 포함한 웹 페이지를 효과적으로 스크래핑할 수 있습니다.
사용자는 이 스크래퍼를 통해 웹 페이지의 특정 요소를 선택하고, 해당 요소의 텍스트나 속성을 추출할 수 있으며, 이를 통해 XSS 취약점이 존재하는지 여부를 보다 정확하게 판단할 수 있습니다.
이 스크래퍼는 Playwright의 동기 API를 사용하여 브라우저를 제어하며, 사용자가 지정한 CSS 선택자를 기반으로 원하는 데이터를 추출합니다.
사용자는 'your_selector' 부분을 실제로 스크래핑하고자 하는 HTML 요소의 CSS 선택자로 바꾸어야 합니다. 또한, 스크래핑한 데이터를 콘솔에 출력하거나 파일로 저장하는 등의 후속 처리를 추가할 수 있습니다.   
'''


# from playwright.sync_api import sync_playwright

# def scrape_website(url):
#     with sync_playwright() as p:
#         browser = p.chromium.launch()
#         context = browser.new_context()
#         page = context.new_page()

#         page.goto(url)
#         # Replace 'your_selector' with the actual CSS selector for the element you want to scrape
#         elements = page.query_selector_all('p')  # Example: Scraping all <h1> elements

#         # Extracting information from the elements
#         for element in elements:
#             text = element.text_content()
#             print(text) # Change this to process or save the scraped data

#         browser.close()

# if __name__ == "__main__":
#     # Replace 'https://example.com' with the URL you want to scrape
#     scrape_website('https://example.com')