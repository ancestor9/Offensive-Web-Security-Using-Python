# Creating a Simple TCP Client
import socket
target_host = "example.com"
target_port = 80
# Create a socket object
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# Connect to the server
client.connect((target_host, target_port))
# Send data
client.send(b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n")
# Receive data
response = client.recv(4096)
# Print the response
print(response)





# import json
# import requests

# url = "https://httpbin.org/get"
# response = requests.get(url)

# # 방법 A: response.json()으로 받은 딕셔너리를 들여쓰기 4칸으로 예쁘게 출력
# print(json.dumps(response.json(), indent=4, ensure_ascii=False))

# # 방법 B: 문자열(response.text)을 직접 JSON으로 변환 후 출력
# parsed_data = json.loads(response.text)
# print(json.dumps(parsed_data, indent=4, ensure_ascii=False))

# # Sending an HTTP GET Request
# import requests

# # 유효한 실제 URL로 변경 (예: example.com 또는 httpbin.org)
# url = "https://example.com"

# response = requests.get(url)

# # Print the response content
# print(response.text)
# print("Status Code:", response.status_code)
# print("Headers:", response.headers)
# print("Content Type:", response.headers.get("Content-Type"))
# print("Content Length:", response.headers.get("Content-Length"))
# print("Encoding:", response.encoding)
# print("Elapsed Time:", response.elapsed.total_seconds(), "seconds")
# print("Cookies:", response.cookies)
# print("Request URL:", response.url)
# print("Request Method:", response.request.method)
# print("Request Headers:", response.request.headers)
# print("Request Body:", response.request.body)
# print("Is Redirect:\n", response.is_redirect)

# # Parsing HTML with BeautifulSoup
# from bs4 import BeautifulSoup

# html = """
# <html>
# <head>
# <title>Sample Page</title>
# </head>
# <body>
# <p>This is a sample paragraph.</p>
# </body>
# </html>
# """

# # Parse the HTML
# soup = BeautifulSoup(html, "html.parser")
# # Extract the text from the paragraph
# paragraph = soup.find("p")
# print(paragraph.text)


# import paramiko

# ssh_client = paramiko.SSHClient()
# ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

# # OverTheWire Bandit 공개 실습 서버 접속 (포트 2220)
# ssh_client.connect(
#     "bandit.labs.overthewire.org",
#     port=2220,
#     username="bandit0",
#     password="bandit0"
# )

# # 원격 명령어 실행
# stdin, stdout, stderr = ssh_client.exec_command("ls -la")

# # 실행 결과 출력
# print(stdout.read().decode("utf-8"))


# # 3. readme 파일 내용 읽기 명령어 실행
# stdin, stdout, stderr = ssh_client.exec_command("cat readme")

# # 4. 결과 출력 (공백/줄바꿈 제거)
# password_level1 = stdout.read().decode("utf-8").strip()
# print("Level 1 비밀번호:", password_level1)

# # 연결 종료
# ssh_client.close()
