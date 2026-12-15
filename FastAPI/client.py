import json, socket
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import padding, rsa

HOST, PORT = "127.0.0.1", 9999
PSS = padding.PSS(padding.MGF1(hashes.SHA256()), padding.PSS.MAX_LENGTH)

my_key = rsa.generate_private_key(65537, 2048)
hacker_key = rsa.generate_private_key(65537, 2048)  # 해커의 가짜 키
my_pem = my_key.public_key().public_bytes(
    ser.Encoding.PEM, ser.PublicFormat.SubjectPublicKeyInfo).decode()


def send(sock, payload):
    sock.sendall(json.dumps(payload).encode())
    return json.loads(sock.recv(4096))


def transfer(sock, key, label):
    msg = input(f"[{label}] 송금 메시지 입력 (예: 철수에게 100만원 송금): ")
    sig = key.sign(msg.encode(), PSS, hashes.SHA256()).hex()
    res = send(sock, {"action": "TRANSFER", "msg": msg, "signature": sig})
    print(f"[은행 응답] {res['status']} - {res['detail']}\n")


with socket.socket() as s:
    s.connect((HOST, PORT))
    send(s, {"action": "REGISTER_KEY", "pem": my_pem})

    while True:
        choice = input("1) 은행 신원 확인  2) 나의 정상 송금  3) 해커의 위조 송금  0) 종료\n선택 > ")

        if choice == "1":
            res = send(s, {"action": "VERIFY_BANK"})
            bank_pub = ser.load_pem_public_key(res["pem"].encode())
            try:
                bank_pub.verify(bytes.fromhex(res["signature"]),
                                res["msg"].encode(), PSS, hashes.SHA256())
                print(f"[나] 확인 완료: '{res['msg']}' -> 진짜 은행!\n")
            except InvalidSignature:
                print("[나] 경고: 가짜 피싱 사이트입니다!\n")
        elif choice == "2":
            transfer(s, my_key, "Case 2-1 정상")
        elif choice == "3":
            transfer(s, hacker_key, "Case 2-2 해커")
        elif choice == "0":
            break