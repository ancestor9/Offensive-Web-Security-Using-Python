import time

# 실행 시간을 재주는 데코레이터 정의
# 데코레이터를 만들어 두면 핵심 기능(포트 스캔) 코드만 깔끔하게 유지하면서, 
# 필요한 함수 위에 @timing_decorator 한 줄만 붙였다 떼었다 하면서 스톱워치 기능을 켜고 끌 수 있어서 편리
def timing_decorator(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()        # 시작 시간
        result = func(*args, **kwargs)  # 원래 함수 실행
        end_time = time.time()          # 종료 시간
        print(f"⏱️ 소요 시간: {end_time - start_time:.2f}초")
        return result
    return wrapper

# 1. @timing_decorator 가 있을 때
@timing_decorator
def work_with_timer():
    time.sleep(1)
    return "작업 A 완료"

# 2. @timing_decorator 가 없을 때
def work_without_timer_1():
    time.sleep(1)
    return "작업 B 완료"

def work_without_timer_2():
    time.sleep(1)
    return "작업 C 완료"

# --- 실행 비교 ---
print("=== 1. 데코레이터 있을 때 ===")
print(work_with_timer())

print("\n=== 2. 데코레이터 없을 때 ===")
print(work_without_timer_1())
print(work_without_timer_2())