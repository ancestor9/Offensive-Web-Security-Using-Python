'''
Same-Origin Policy(SOP, 동일 출처 정책)
- 한 출처(Origin)에서 로드된 문서나 스크립트가 다른 출처의 리소스와 상호작용하는 것을 제한하는 웹 브라우저의 핵심 보안 메커니즘
  
_정의: 웹 리소스가 어디서 왔는지 식별하는 브라우저의 보안 기준 주소입니다.
_구성 요소: URL의 앞부분인 프로토콜(https://) + 호스트(domain.com) + 포트(:8080) 세 가지의 조합으로 이루어집니다.
_제외 요소: 뒤따르는 경로(/path), 쿼리(?a=1), 해시(#top) 등은 Origin 판별에 영향을 주지 않습니다.
_동일 Origin 조건: 위 3가지 요소가 모두 일치해야 같은 출처로 인정받으며, 하나라도 다르면 다른 출처(Cross-Origin)로 취급됩니다.
_역할: 브라우저가 쿠키, 로컬 스토리지, 데이터 접근 권한 등을 안전하게 격리하는 신뢰 경계로 작동합니다.
'''

from html import escape
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

PAGE = """
<html><head><title>{title} 검색</title></head>
<body>
  <h2>검색 결과 ({title} 페이지)</h2>
  <p>검색어: <b>{q}</b></p><hr>
  <form method="get"><input name="q" placeholder="검색어를 입력하세요"><button>검색</button></form>
</body></html>
"""

@app.get("/search/vulnerable", response_class=HTMLResponse)
async def vulnerable(q: str = ""):
    return PAGE.format(title="취약", q=q)          # ❌ 이스케이프 없음 → Reflected XSS

@app.get("/search/safe", response_class=HTMLResponse)
async def safe(q: str = ""):
    return PAGE.format(title="안전", q=escape(q))  # ✅ <, >, &, ", ' 를 HTML 엔티티로 변환


'''
✅ http://127.0.0.1:8000/search/vulnerable?q=<script>alert('XSS 공격 성공!')</script>
✅ http://127.0.0.1:8000/search/safe?q=<script>alert('XSS 공격 성공!')</script>


curl "http://127.0.0.1:8000/search/safe?q=%3Cscript%3Ealert(1)%3C/script%3E"
curl "http://127.0.0.1:8000/search/vulnerable?q=%3Cscript%3Ealert(1)%3C/script%3E"
'''
