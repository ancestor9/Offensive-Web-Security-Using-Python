from fastapi.testclient import TestClient
import json
import recon_lab as main

client = TestClient(main.app)
TOKEN = {"X-Dns-Sync-Token": main.SECONDARY_DNS_TOKEN}
print("\n[0] 테스트용 토큰:", TOKEN)

def test_passive_archive():
    r = client.get("/lab/passive-archive")
    print("\n[1] Passive Archive 응답:", json.dumps(r.json(), indent=2, ensure_ascii=False))
    assert r.status_code == 200
    assert r.json()["discovered_subdomains"] == [
        "legacy-cdn.example-corp.local",
        "staging.example-corp.local",
    ]

def test_axfr_blocked_without_token():
    r = client.get("/lab/dns-axfr")
    print("\n[2] AXFR 차단(토큰 없음):", r.status_code, r.json())
    assert r.status_code == 403

def test_axfr_blocked_with_wrong_token():
    r = client.get("/lab/dns-axfr", headers={"X-Dns-Sync-Token": "bad"})
    print("\n[3] AXFR 차단(잘못된 토큰):", r.status_code, r.json())
    assert r.status_code == 403

def test_axfr_allowed_with_token():
    r = client.get("/lab/dns-axfr", headers=TOKEN)
    print("\n[4] AXFR 허용(정상 토큰):", json.dumps(r.json(), indent=2, ensure_ascii=False))
    assert r.status_code == 200
    assert "admin.example-corp.local" in r.json()["zone_records"]

def test_axfr_vulnerable_when_defense_off(monkeypatch):
    monkeypatch.setattr(main, "BLOCK_AXFR", False)
    r = client.get("/lab/dns-axfr")
    print("\n[5] AXFR 취약 상태(방어 해제):", r.status_code, r.json()["status"])
    assert r.status_code == 200

def test_dictionary_lookup_matches():
    r = client.post(
        "/lab/dictionary-lookup",
        json={"base_domain": "example-corp.local", "wordlist": ["www", "api", "foo"]},
    )
    print("\n[6] Dictionary Lookup 결과:", json.dumps(r.json(), indent=2, ensure_ascii=False))
    assert r.json()["matched_records"] == {
        "www.example-corp.local": "10.0.0.10",
        "api.example-corp.local": "10.0.0.20",
    }

def test_dictionary_lookup_rate_limit():
    r = client.post(
        "/lab/dictionary-lookup",
        json={"base_domain": "example-corp.local", "wordlist": ["a"] * 21},
    )
    print("\n[7] Rate Limit 차단:", r.status_code, r.json())
    assert r.status_code == 429

# pytest 없이 'python test_recon_lab.py'로 직접 실행할 경우를 위한 진입점
if __name__ == "__main__":
    import pytest
    pytest.main(["-s", "-v", __file__])
    
# pytest -s test_recon_lab.py 실행