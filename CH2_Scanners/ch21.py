import socket
import time

class PortScanner:
    def __init__(self, target_host, start_port, end_port):
        self.target_host = target_host
        self.start_port = start_port
        self.end_port = end_port

    # 1. 시간 측정 데코레이터: 기존 함수의 앞뒤에 '시간 재기' 기능을 덧씌움
    def timing_decorator(func):
        def wrapper(*args, **kwargs):
            start_time = time.time()        # 시작 시간 기록
            result = func(*args, **kwargs)  # 원래 함수 실행
            end_time = time.time()          # 종료 시간 기록
            print(f"Scanning took {end_time - start_time:.2f} seconds.")
            return result
        return wrapper

    def is_port_open(self, port):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                s.connect((self.target_host, port))
            return True
        except (socket.timeout, ConnectionRefusedError):
            return False

    # 2. 기존 리스트 방식 (@timing_decorator로 시간 자동 측정), 일괄 배송
    @timing_decorator
    def scan_ports(self):
        return [port for port in range(self.start_port, self.end_port + 1) if self.is_port_open(port)]

    # 3. 제너레이터 방식 (열린 포트를 찾을 때마다 yield로 하나씩 즉시 내보냄), 실시간 배송
    @timing_decorator
    def scan_ports_generator(self):
        for port in range(self.start_port, self.end_port + 1):
            if self.is_port_open(port):
                yield port

# --- 실제 테스트 ---
scanner = PortScanner("scanme.nmap.org", 20, 25)

print("1) 리스트 방식 결과:", scanner.scan_ports())
print("2) 제너레이터 방식 결과:", list(scanner.scan_ports_generator()))

print("main() 함수 실행 시, 스캔할 대상과 포트 범위를 입력받아 스캐너 객체를 생성하고, 스캔을 실행하여 결과를 출력합니다.")
def main():
    # 1. 사용자에게 스캔할 대상과 포트 범위 입력받기
    target_host = input("스캔할 IP 또는 도메인을 입력하세요 (예: scanme.nmap.org): ")
    start_port = int(input("시작 포트 번호를 입력하세요 (예: 20): "))
    end_port = int(input("끝 포트 번호를 입력하세요 (예: 85): "))

    # 2. 입력받은 값으로 스캐너 객체(실물) 생성
    scanner = PortScanner(target_host, start_port, end_port)

    # 3. 스캔 실행 및 결과 출력
    open_ports = scanner.scan_ports()
    print("열려 있는 포트:", open_ports)

# 4. 이 파일을 직접 실행했을 때만 main()을 시작하라는 시동 장치
if __name__ == "__main__":
    main()

############################################################

# import socket

# class PortScanner:
#     # 1. 스캐너 생성 시 기본 정보(IP, 시작/끝 포트) 저장
#     def __init__(self, target_host, start_port, end_port):
#         self.target_host = target_host
#         self.start_port = start_port
#         self.end_port = end_port
#         self.open_ports = []

#     # 2. 단일 포트 확인 메서드 (self.target_host를 직접 꺼내 씀)
#     def is_port_open(self, port):
#         try:
#             with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                 s.settimeout(1)
#                 s.connect((self.target_host, port))
#             return True
#         except (socket.timeout, ConnectionRefusedError):
#             return False

#     # 3. 범위 스캔 메서드 (self에 저장된 시작/끝 포트를 사용)
#     def scan_ports(self):
#         open_ports = [port for port in range(self.start_port, self.end_port + 1) if self.is_port_open(port)]
#         return open_ports

# # --- 실제 테스트 ---
# scanner = PortScanner("scanme.nmap.org", 20, 25)  # 1. 스캐너 객체 생성
# result = scanner.scan_ports()                     # 2. 스캔 실행
# print("열려 있는 포트:", result)                    # [22] 출력

########################################################################
# import socket
# # 2단계에서 만든 단일 포트 확인 함수
# def is_port_open(target_host, port):
#     try:
#         with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#             s.settimeout(1)
#             s.connect((target_host, port))
#         return True
#     except (socket.timeout, ConnectionRefusedError):
#         return False
# # 여러 포트를 범위로 스캔하는 함수
# def scan_ports(target_host, start_port, end_port):
#     # 리스트 컴프리헨션: 범위 내 포트 중 True인 것만 리스트에 담음
#     open_ports = [port for port in range(start_port, end_port + 1) if is_port_open(target_host, port)]
#     return open_ports
# # --- 실제 테스트 (20번 ~ 25번 포트 스캔) ---
# result = scan_ports("scanme.nmap.org", 20, 25)
# print("열려 있는 포트:", result)  # [22] 출력

########################################################################
# import socket

# # 포트가 열려 있으면 True, 닫혀 있으면 False를 돌려주는 함수
# def is_port_open(target_host, port):
#     try:
#         # with 문을 쓰면 작업이 끝난 뒤 s.close()를 자동으로 해줍니다.
#         with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#             s.settimeout(1)
#             s.connect((target_host, port))
#         return True
#     except (socket.timeout, ConnectionRefusedError):
#         return False

# # --- 실제 테스트 ---
# print("80번 포트 결과:", is_port_open("scanme.nmap.org", 80))   # True 출력
# print("81번 포트 결과:", is_port_open("scanme.nmap.org", 81))   # False 출력

#########################################################################
# import socket

# # 1. 통신 도구(소켓) 준비 (IPv4, TCP 방식)
# s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# # 2. 응답 기다리는 시간 제한 (1초)
# s.settimeout(1)
# # 3. 연결 시도 및 결과 확인
# try:
#     # s.connect(("192.168.1.1", 80))  # 대상 IP와 포트 번호
#     # s.connect(("scanme.nmap.org", 80))  # 웹(HTTP) 포트가 항상 열려 있음
#     s.connect(("www.google.com", 80))  # 80 또는 443 모두 열려 있음
#     print("가 열려 있습니다!")
# except (socket.timeout, ConnectionRefusedError):
#     print("80번 포트가 닫혀 있습니다.")
# finally:
#     s.close()  # 사용한 통신 도구 닫기