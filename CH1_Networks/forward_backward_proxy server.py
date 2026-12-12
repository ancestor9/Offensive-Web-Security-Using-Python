
# ########################## 정방향 프록시 서버
# '''
# 클라이언트: 프록시(8888)에 "저기([http://example.com](http://example.com)) 좀 대신 다녀와"라고 전체 주소를 보냄.
# 프록시: self.path로 받은 외부 주소에 직접 접속해 데이터를 가져옴.(8888번 포트에서 실행 중인 프록시 서버를 통해서만 접속 가능)
# 응답: 가져온 데이터를 클라이언트에 전달. (외부 서버는 클라이언트를 모름)
# '''

# from http.server import BaseHTTPRequestHandler, HTTPServer
# import urllib.request

# class Forward(BaseHTTPRequestHandler):
#     def do_GET(self):
#         # 클라이언트가 지정한 외부 URL(self.path)로 그대로 요청, 클라이언트가 가고 싶은 곳을 적어 보냄
#         res = urllib.request.urlopen(self.path).read() 
#         self.send_response(200); self.end_headers(); self.wfile.write(res)

# HTTPServer(('', 8888), Forward).serve_forever() # 접속: curl -x localhost:8888 http://example.com


# ############################ 역방향 프록시 서버
# '''
# 클라이언트: 프록시(8080)가 진짜 서버인 줄 알고 경로(/hello)만 요청함.
# 프록시: 숨겨둔 내부 서버(5000) 주소 뒤에 경로를 붙여 몰래 대신 요청함.
# 응답: 내부 서버가 준 결과를 자기 것인 양 클라이언트에 전달. (클라이언트는 내부 서버를 모름)
# '''
# from http.server import BaseHTTPRequestHandler, HTTPServer
# import urllib.request

# class Reverse(BaseHTTPRequestHandler):
#     def do_GET(self):
#         # 내부 서버("http://127.0.0.1:5000") 뒤에 경로만 붙여서 요청, 프록시가 자기 뒤쪽 서버로 몰래 연결함
#         res = urllib.request.urlopen("http://127.0.0.1:5000" + self.path).read()
#         self.send_response(200); self.end_headers(); self.wfile.write(res)

# HTTPServer(('', 8080), Reverse).serve_forever() # 접속: curl localhost:8080/hello

######################## http.server 모듈을 이용한 간단한 프록시 서버 예제
from http.server import BaseHTTPRequestHandler, HTTPServer

class MyServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        # 접속한 경로(self.path)를 포함해 응답 전송
        msg = f"Hello! You requested: {self.path}".encode()
        self.wfile.write(msg)

HTTPServer(('', 5000), MyServer).serve_forever()

'''
실행: python3 server.py
테스트: curl http://localhost:5000/test
출력 결과: Hello! You requested: /test
'''
########################### http.server 모듈을 이용한 간단한 프록시 서버 예제 
# 현재 작업 폴더(CH1_Networks) 안의 파일 목록을 HTML 웹페이지 형태로 응답받은 결과를 브라우저에서 확인 가능
'''
python -m http.server 5000
curl http://localhost:5000
'''
