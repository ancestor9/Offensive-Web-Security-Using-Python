import json, socket
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import padding, rsa

HOST, PORT = "127.0.0.1", 9999
PSS = padding.PSS(padding.MGF1(hashes.SHA256()), padding.PSS.MAX_LENGTH)

bank_key = rsa.generate_private_key(65537, 2048)
bank_pem = bank_key.public_key().public_bytes(
    ser.Encoding.PEM, ser.PublicFormat.SubjectPublicKeyInfo).decode()
client_pub = None

with socket.socket() as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen()
    print(f"[은행 서버] {HOST}:{PORT} 대기 중...")
    conn, addr = s.accept()
    with conn:
        print(f"[은행 서버] 고객 연결됨: {addr}")
        while data := conn.recv(4096):
            req = json.loads(data)
            act = req["action"]

            if act == "REGISTER_KEY":  # 고객 공개키 등록
                client_pub = ser.load_pem_public_key(req["pem"].encode())
                res = {"status": "OK"}
                print("[등록] 고객 공개키 등록 완료")

            elif act == "VERIFY_BANK":  # Case 1: 은행 신원 증명
                msg = "나는 진짜 OO은행입니다."
                sig = bank_key.sign(msg.encode(), PSS, hashes.SHA256()).hex()
                res = {"pem": bank_pem, "msg": msg, "signature": sig}
                print("[Case 1] 은행 서명 전송")

            elif act == "TRANSFER":  # Case 2: 고객 서명 검증
                try:
                    client_pub.verify(bytes.fromhex(req["signature"]),
                                      req["msg"].encode(), PSS, hashes.SHA256())
                    res = {"status": "SUCCESS", "detail": f"'{req['msg']}' 송금 완료"}
                except InvalidSignature:
                    res = {"status": "REJECTED", "detail": "서명이 일치하지 않습니다!"}
                print(f"[Case 2] {res['status']} -> '{req['msg']}'")

            conn.sendall(json.dumps(res).encode())