
# 제너레이터 함수 정의 (return 대신 yield 사용)
def number_ticket():
    yield "1번 손님"
    yield "2번 손님"
    yield "3번 손님"

# 1. 제너레이터 객체 생성 (아직 실행 안 됨, 기계만 준비)
machine = number_ticket()
print("\n제너레이터 객체(machine) 생성 완료 (아직 실행 안 됨):\n", machine)

# 2. next()로 필요할 때마다 한 개씩 꺼내기
print("\n=== next()로 한 개씩 꺼내기 ===")
print(next(machine))  # 출력: 1번 손님 (여기서 일시정지)
print(next(machine))  # 출력: 2번 손님 (여기서 일시정지)
print(next(machine))  # 출력: 3번 손님 (끝)
# print(next(machine))  # StopIteration 예외 발생 (더 이상 꺼낼 손님 없음)

print("\n=== 제너레이터 반복문으로 꺼내기 ===")
# 3. 반복문으로 한 번에 꺼내기 (자동으로 next() 호출)
for ticket in number_ticket():
    print(ticket)  # 1번, 2번, 3번을 순서대로 꺼내어 출력

#####################################
import time

# 1. return 방식 (일괄 배송): 3개가 다 구워질 때까지 3초 동안 아무것도 안 나옴
def bake_return():
    breads = []
    for i in range(1, 4):
        time.sleep(1)  # 1초 동안 굽기
        breads.append(f"{i}번 붕어빵")
    return breads      # 3초가 다 지난 뒤에야 한꺼번에 반환

# 2. yield 방식 (실시간 퀵배송): 1초마다 구워지는 즉시 하나씩 바로 나옴
def bake_yield():
    for i in range(1, 4):
        time.sleep(1)  # 1초 동안 굽기
        yield f"{i}번 붕어빵"  # 구워지자마자 즉시 하나씩 내보냄

# --- 직접 실행해서 화면에 글자가 뜨는 타이밍을 비교해 보세요 ---
print("=== 1. return 방식 시작 (3초 동안 멈춰있다가 한 번에 뜸) ===")
for bread in bake_return():
    print("손님 받음:", bread)

print("\n=== 2. yield 방식 시작 (1초마다 하나씩 바로바로 뜸) ===")
for bread in bake_yield():
    print("손님 받음:", bread)