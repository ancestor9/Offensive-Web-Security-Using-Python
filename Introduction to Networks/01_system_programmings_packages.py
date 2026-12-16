'''
Multiprocessing in Python
On operating systems that implement a forked system call, multiprocessing, rather than
threads, can be easily created to handle concurrency. Because it uses sub-processing
instead of threading, it allows multiple concurrent operations to be carried out without
the limitations of the Global Interpreter Lock (GIL) on Unix and Windows systems.
'''
import time
from multiprocessing import Pool

def heavy(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    jobs = [20_000_000] * 4

    t = time.perf_counter()
    [heavy(n) for n in jobs]
    print(f"순차 실행: {time.perf_counter() - t:.2f}초")

    t = time.perf_counter()
    with Pool(4) as pool:
        pool.map(heavy, jobs)
    print(f"멀티프로세싱(4개): {time.perf_counter() - t:.2f}초")


# '''
# Threading is a programming technique that allows an application to
# simultaneously execute several operations in the same memory space allocated to
# the process.
# "스레딩(Threading)은 애플리케이션이 프로세스에 할당된 동일한 메모리 공간 내에서 여러 작업을 동시에 실행할 수 있게 해주는 프로그래밍 기법입니다."
# subprocess가 아예 별도의 독립된 프로그램(프로세스)을 새로 띄우는 방식이었다면, 
# 스레딩(Threading)은 하나의 프로그램(프로세스) 안에서 일꾼(스레드)을 여러 명 두어 일을 나누어 처리하는 방식
# '''
# import threading

# def myTask():
#     print(f"Hello World: {threading.current_thread()}")

# myFirstThread = threading.Thread(target=myTask)
# myFirstThread.start()
# myFirstThread.join()
# print("** 메인 스레드 종료 **")
# '''
# myTask()를 메인 프로그램이 직접 부른 것이 아니라, 새로 만든 별도의 스레드(Thread-1)가 실행했다는 것을 보여주는 출력
# 메인 스레드는 MainThread라는 이름을 가지는데, 이 출력에는 Thread-1이 나왔으니 새 스레드에서 실행된 것이 맞습니다.
# '''


# def myTask():
#     print("\n실행한 쪽:", threading.current_thread().name)

# myTask()                                    # 메인이 직접 호출

# t = threading.Thread(target=myTask)
# t.start()                                   # 새 스레드가 호출
# t.join()

###################################################
# import asyncio

# async def check(port):
#     try:
#         _, w = await asyncio.wait_for(asyncio.open_connection("127.0.0.1", port), 0.5)
#         w.close()
#         print(f"{port}/tcp open")
#     except (OSError, asyncio.TimeoutError):
#         pass

# async def main():
#     await asyncio.gather(*(check(p) for p in range(1, 1025)))

# asyncio.run(main())

# import socket

# print("PORT        STATE        SERVICE")
# for port in range(1, 500):
#     with socket.socket() as s:
#         s.settimeout(0.2)
#         if s.connect_ex(("127.0.0.1", port)) == 0:
#             try:
#                 service = socket.getservbyport(port, "tcp")
#             except OSError:
#                 service = "unknown"
#             print(f"{f'{port}/tcp':<11} open  {service}")
            
            
# import socket

# for port in range(1, 500):
#     with socket.socket() as s:
#         s.settimeout(0.2)
#         if s.connect_ex(("127.0.0.1", port)) == 0:
#             print(f"{port}/tcp open")

##############################################
# from subprocess import Popen, PIPE
# process = Popen(['nmap','127.0.0.1'], stdout=PIPE, stderr=PIPE)
# stdout, stderr = process.communicate()
# print(stdout.decode())

##########################################
# import subprocess
# import sys

# if sys.platform != "win32":
#     sys.exit("이 스크립트는 Windows 환경에서만 실행됩니다.")

# r = subprocess.run(["ping", "-n", "1", "www.google.com"], capture_output=True)
# sys.stdout.write(r.stdout.decode("cp949", errors="replace"))
# sys.stderr.write(r.stderr.decode("cp949", errors="replace"))

# r = subprocess.run(["ping", "-4", "-n", "1", "www.google.com"], capture_output=True)
# sys.stdout.write(r.stdout.decode("cp949", errors="replace"))
# sys.stderr.write(r.stderr.decode("cp949", errors="replace"))

# # ping -4 -n 10 www.google.com
# # ping -6 -n 10 www.google.com
# # 어디가 더 빠른지 확인할 수 있음
#########################################
# import platform
# import subprocess

# print("\n\n[시스템 정보]")
# print(f"OS: {platform.system()} {platform.release()}")

# if platform.system() == "Windows":
#     result = subprocess.run(["dir"], shell=True, capture_output=True, encoding="cp949")
# else:
#     result = subprocess.run(["ls", "-la"], capture_output=True, text=True)

# print(result.stdout)

# #################################
# print("\n\n[시스템 프로그래밍 패키지]")
# print("os, sys, subprocess, platform, socket, threading, multiprocessing, signal, ctypes, struct, fcntl, select, termios")
# print("cryptography, pycryptodome, paramiko, scapy, psutil, pywin32, pyserial, pyusb, pyudev")
# print("numpy, pandas, matplotlib, seaborn, scikit-learn, tensorflow, pytorch")
# #######################################
# import os

# print("\n\n[현재 디렉토리 내용]")
# files = os.listdir(".")
# for f in files:
#     print(f)