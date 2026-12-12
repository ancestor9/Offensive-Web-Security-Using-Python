
# 웹 애플리케이션 보안 학습을 위해 실제 외부 네트워크 공격 없이 
# 로컬 환경에서 '서브도메인 정찰(Reconnaissance) 공격과 방어 원리'를 시뮬레이션하고 검증하는 실습 코드

import re
from typing import List, Optional

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Subdomain Recon & Defense Lab")

# 가상 DNS 레코드 / 레거시 HTML (실제 외부 질의 없음)
MOCK_DNS = {
    "www.example-corp.local": "10.0.0.10",
    "api.example-corp.local": "10.0.0.20",
    "dev.example-corp.local": "10.0.0.30",
    "admin.example-corp.local": "10.0.0.99",
}

LEGACY_HTML = """
<script src="https://legacy-cdn.example-corp.local/app.js"></script>
<a href="http://staging.example-corp.local/login">Old Portal</a>
"""

# 방어 설정 (False로 바꾸면 취약 상태)
BLOCK_AXFR = True
SECONDARY_DNS_TOKEN = "SEC_DNS_SYNC_KEY_2026"
MAX_WORDS = 20


class DictionaryCheckRequest(BaseModel):
    base_domain: str
    wordlist: List[str]


@app.get("/lab/passive-archive")
def passive_archive(domain: str = "example-corp.local"):
    found = set(re.findall(rf"https?://([\w.-]+\.{re.escape(domain)})", LEGACY_HTML))
    return {
        "technique": "Passive Recon (Archive/Source Parsing)",
        "discovered_subdomains": sorted(found),
        "mitigation": "퇴역한 서브도메인의 DNS 레코드(CNAME/A)를 즉시 삭제하여 서브도메인 탈취(Takeover) 예방",
    }


@app.get("/lab/dns-axfr")
def zone_transfer(x_dns_sync_token: Optional[str] = Header(default=None)):
    if BLOCK_AXFR and x_dns_sync_token != SECONDARY_DNS_TOKEN:
        raise HTTPException(403, "AXFR Refused: 인가된 보조 네임서버(Secondary DNS)만 영역 전송이 허용됩니다.")
    return {
        "technique": "DNS Zone Transfer (AXFR)",
        "status": "Exposed (Vulnerable Configuration)",
        "zone_records": MOCK_DNS,
    }


@app.post("/lab/dictionary-lookup")
def dictionary_lookup(payload: DictionaryCheckRequest):
    if len(payload.wordlist) > MAX_WORDS:
        raise HTTPException(429, "Rate Limit Exceeded: 짧은 시간 내 과도한 DNS 질의가 탐지되었습니다.")
    fqdns = (f"{w.strip()}.{payload.base_domain}" for w in payload.wordlist)
    return {
        "technique": "Dictionary-based Subdomain Discovery",
        "matched_records": {f: MOCK_DNS[f] for f in fqdns if f in MOCK_DNS},
        "mitigation": "내부 전용 서브도메인은 Split-Horizon DNS를 적용하여 외부 질의에 응답하지 않도록 격리",
    }
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)