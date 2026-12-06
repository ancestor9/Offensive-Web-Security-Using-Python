'''
안전한 쿼리 실행 (핵심 방어 코드)

cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))

물음표(?) 플레이스홀더를 사용하여 SQL 명령어 틀을 먼저 고정한 뒤, 사용자 입력값 (username, password)을 튜플 형태로 별도 전달합니다.

만약 공격자가 username에 ' OR 1=1--를 입력하더라도, DB는 이를 SQL 명령어가 아닌 문자 그대로 "' OR 1=1--"라는 이름을 가진 사용자로만 검색하므로 인증 우회가 불가능합니다.
'''
import sqlite3

# 1. DB 연결
conn = sqlite3.connect('example.db')
cursor = conn.cursor()

# 2. [추가] users 테이블이 없으면 생성하고 테스트 계정 등록
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
""")
cursor.execute("INSERT OR IGNORE INTO users (username, password) VALUES ('ancestor9', '1111')")
conn.commit()

# 3. 사용자 입력 받기 및 로그인 검증
username = input("Enter username: ")
password = input("Enter password: ")

# 파라미터 바인딩을 사용한 안전한 쿼리 실행
cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
result = cursor.fetchone()

if result:
    print("Login successful!")
else:
    print("Invalid credentials.")

conn.close()