#!/usr/bin/env python3
"""정강정 요청함 풀기 도구 (본부 전용).

여는 열쇠가 있어야 동작한다. 여는 열쇠는 공개 보관함에 없다.
  JKJ_INBOX_KEY_FILE = 관리자 비밀번호로 잠긴 여는 열쇠 파일 (inbox_key.enc)
  JKJ_ADMIN_PW       = 관리자 비밀번호
사용법:
  python3 jkj_unlock.py < 게시글.txt        # 글 안의 잠긴 덩어리를 모두 풀어 출력
  python3 jkj_unlock.py --issue 12          # 게시판 12번 글과 댓글을 풀어 출력 (gh 필요)
"""
import sys, os, re, json, base64, subprocess
from cryptography.hazmat.primitives import serialization, hashes, padding as sympad
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

REPO = "zhoonk-art/jkj-dashboard"
BLOCK = re.compile(r"-----BEGIN JKJ LOCKED-----\s*(.*?)\s*-----END JKJ LOCKED-----", re.S)

def private_key():
    raw = open(os.environ["JKJ_INBOX_KEY_FILE"], "rb").read()
    ki = PBKDF2HMAC(hashes.SHA256(), 48, raw[:16], 50000).derive(os.environ["JKJ_ADMIN_PW"].encode())
    d = Cipher(algorithms.AES(ki[:32]), modes.CBC(ki[32:])).decryptor()
    u = sympad.PKCS7(128).unpadder()
    pem = u.update(d.update(raw[16:]) + d.finalize()) + u.finalize()
    return serialization.load_pem_private_key(pem, None)

def unlock_block(priv, blob: str) -> str:
    j = json.loads(base64.b64decode(re.sub(r"\s+", "", blob)))
    key = priv.decrypt(base64.b64decode(j["k"]), padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    return AESGCM(key).decrypt(base64.b64decode(j["iv"]), base64.b64decode(j["ct"]), None).decode("utf-8")

def unlock_text(priv, text: str) -> str:
    def rep(m):
        try:
            return "[풀림]\n" + unlock_block(priv, m.group(1)) + "\n[/풀림]"
        except Exception as e:
            return f"[풀기 실패: {type(e).__name__}]"
    return BLOCK.sub(rep, text)

if __name__ == "__main__":
    priv = private_key()
    if len(sys.argv) > 2 and sys.argv[1] == "--issue":
        n = sys.argv[2]
        iss = json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/issues/{n}"]))
        cms = json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/issues/{n}/comments?per_page=100"]))
        print(f"# {iss['number']} {iss['title']}  [{', '.join(l['name'] for l in iss['labels'])}]\n")
        print(unlock_text(priv, iss.get("body") or ""))
        for c in cms:
            print(f"\n--- 댓글 {c['user']['login']} {c['created_at']}\n" + unlock_text(priv, c["body"] or ""))
    else:
        print(unlock_text(priv, sys.stdin.read()))
