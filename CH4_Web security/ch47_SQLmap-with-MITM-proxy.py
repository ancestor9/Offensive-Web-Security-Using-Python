# 비동기 프로그래밍(asyncio), 중간자 프록시(mitmproxy), 자동화 취약점 스캐너(sqlmap) 세 가지 기술이 결합된 실전형 보안 자동화 파이프라인입니다
'''
웹 애플리케이션의 보안 취약점(SQL 인젝션)을 자동으로 찾아내는 '보안 진단 및 테스트 자동화 도구'를 구현한 예제입니다.

두 개의 일꾼(Task)이 동시에 독립적으로 움직이며 captured_request.txt라는 공유 메모장을 통해 협업하는 구조입니다.
일꾼 1 (RequestSaver + mitmproxy): 브라우저와 서버 사이에서 패킷을 감시하다가, 공격할 만한 요청이 보이면 captured_request.txt에 적어둡니다.
일꾼 2 (run_sqlmap_loop): 3초마다 captured_request.txt를 들여다보다가, 새 내용이 적혀 있으면 즉시 sqlmap을 실행해 취약점을 공격합니다.

서버 내부나 운영체제를 감시하는 것이 아니라, '내 PC의 브라우저'와 '타겟 웹 서버' 사이의 통신 길목(네트워크 트래픽)을 감시합니다.
감시 위치: 127.0.0.1:8080 (로컬 프록시 포트)
감시 대상: 브라우저가 서버로 보내는 HTTP 요청 패킷 (특히 데이터가 오가는 /rest/ API 경로, ?가 붙은 검색 파라미터, POST 방식의 로그인·게시글 전송 데이터)
즉, 사용자가 브라우저에서 버튼을 누를 때마다 나가는 요청을 중간에서 가로채서 *"이 데이터 통로가 SQL 인젝션 공격에 뚫리는가?"*를 실시간으로 감시합니다.
'''


# ##################### 1. SQLmap-with-MITM-proxy.py
# '''
# MITM(중간자) 프록시와 SQLMap을 연동한 실시간 웹 취약점 자동 분석 파이프라인이 정상적으로 작동하여, 
# (Docker 환경에서, bkimminich/juice-shop 컨테이너를 띄운 후---> http://localhost:3000/#/)
# 타겟 웹 서버(OWASP Juice Shop)에서 실제 SQL 인젝션(SQL Injection) 취약점을 찾아냈다
# '''

# import asyncio
# import subprocess
# from mitmproxy import options, http
# from mitmproxy.tools.dump import DumpMaster

# # 정적 리소스(이미지, JS, CSS 등) 확장자 목록
# IGNORE_EXTENSIONS = (
#     ".js", ".css", ".png", ".jpg", ".jpeg", ".gif", ".ico", 
#     ".svg", ".woff", ".woff2", ".ttf", ".map", ".webp"
# )

# class RequestSaver:
#     def request(self, flow: http.HTTPFlow):
#         # 1. 프록시 자기 자신(8080)으로 향하는 무한 루프 차단
#         if flow.request.host in ["127.0.0.1", "localhost"] and flow.request.port == 8080:
#             return

#         # 2. 불필요한 정적 파일 요청 무시 (중요 API 요청이 덮어씌워지는 것 방지)
#         path_lower = flow.request.path.split("?")[0].lower()
#         if path_lower.endswith(IGNORE_EXTENSIONS):
#             return

#         # 3. Juice Shop의 핵심 API 요청이나 파라미터가 포함된 요청만 캡처
#         # (예: /rest/user/login, /rest/products/search?q=...)
#         if "/rest/" in flow.request.path or "?" in flow.request.path or flow.request.method == "POST":
#             raw_request = f"{flow.request.method} {flow.request.path} {flow.request.http_version}\n"
#             for k, v in flow.request.headers.items():
#                 raw_request += f"{k}: {v}\n"
#             raw_request += "\n"
#             if flow.request.text:
#                 raw_request += flow.request.text

#             with open("captured_request.txt", "w", encoding="utf-8") as f:
#                 f.write(raw_request)
#             print(f"[+] 테스트 대상 요청 캡처 완료: [{flow.request.method}] {flow.request.pretty_url}")

# async def run_sqlmap_loop():
#     # -r - 대신 파일을 직접 읽고, SQLite 지정 및 실시간 출력으로 변경
#     sqlmap_command = [
#         "sqlmap", "-r", "captured_request.txt",
#         "--batch", "--dbms=SQLite", "--technique=BEU", "--level=3", "--risk=2"
#     ]
#     last_data = ""

#     while True:
#         try:
#             with open("captured_request.txt", "r", encoding="utf-8") as file:
#                 request_data = file.read()

#             if request_data and request_data != last_data:
#                 last_data = request_data
#                 print("\n[*] SQLMap 실시간 취약점 분석 시작...\n" + "="*50)
                
#                 # capture_output=True 제거 (진행 상황이 터미널에 실시간으로 찍힘)
#                 await asyncio.to_thread(
#                     subprocess.run,
#                     sqlmap_command
#                 )
#                 print("="*50 + "\n[*] SQLMap 분석 완료!\n")

#         except FileNotFoundError:
#             pass
#         except Exception as e:
#             print("SQLMap 실행 중 오류:", e)

#         await asyncio.sleep(3)

# async def main():
#     mitmproxy_opts = options.Options(listen_host='127.0.0.1', listen_port=8080)
#     m = DumpMaster(mitmproxy_opts, with_termlog=False, with_dumper=False)
#     m.addons.add(RequestSaver())

#     print("[*] 프록시 서버 시작 (127.0.0.1:8080)...")
#     print("[*] 대상 웹 서버(OWASP Juice Shop: http://localhost:3000)의 트래픽을 대기 중입니다...")
    
#     proxy_task = asyncio.create_task(m.run())
#     sqlmap_task = asyncio.create_task(run_sqlmap_loop())

#     try:
#         await asyncio.gather(proxy_task, sqlmap_task)
#     except asyncio.CancelledError:
#         pass
#     finally:
#         m.shutdown()

# if __name__ == "__main__":
#     try:
#         asyncio.run(main())
#     except KeyboardInterrupt:
#         print("\n[*] 프로그램을 종료합니다.")
        
# '''
# 사용자가 직접 종료할 때까지 계속 켜져 있는 실시간 감시 서버

# 계속 테스트하려면: 터미널을 끄지 않은 상태에서 브라우저로 Juice Shop의 다른 기능(예: 로그인 창, 리뷰 작성, 장바구니 등)을 클릭해 보세요. 
# 새로운 요청이 캡처되면 터미널에서 자동으로 다음 SQLMap 분석이 시작됩니다.
# '''
