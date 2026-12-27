#!/usr/bin/env python3
"""정강정 요청함 잠금 도구 (누구나 사용 가능).

금액 같은 민감한 내용을 잠가서 공개 게시판(GitHub Issues)에 붙여 넣을 수 있게 만든다.
잠그는 열쇠(아래 공개 열쇠)는 공개돼 있어도 안전하다. 여는 열쇠는 본부만 갖고 있다.

사용법:
  echo '항목: 가스비 ...' | python3 jkj_lock.py
  python3 jkj_lock.py 내용.txt
필요: pip install cryptography
"""
import sys, os, json, base64, textwrap
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

PUBLIC_KEY = b"""-----BEGIN PUBLIC KEY-----
MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAqD8OG5KpcFuFYwrmDHo2
5JEkBCSauO7qVSltA2c/RjZbg80447v7Az1a6VLjDyeMoEC8xN6e0aikLCAJgnV4
RC3YpzSvFGAS8ILidtnm9op5aiS6Yzf3GV0wSK9Nt5ba4yZPvsVGkV3m1heuzQMJ
S7U4dW+jcrqMSFFrDiZZlP44NyELfwSGisyXFotAPiCaqsxTIE84OKhgm/b3V3Re
6BHTzc5QRH2ihEfr5xwpF9IC94bO23mPNMpPNV9n9NcxOHDOUatpUf2LrytX3Sgk
AcmbWXQHuVbAnoLQt5Acm/vJPOzlPEiGs3oA3ECmyVV56u/GjUGPsEf3i2ytWHb0
HIYi4GG2fIHcap5yjUIA3cya2HwCVQK64usyDyCAXR7oej2not8jvBE/vtAJgZDp
HiR81hnOH1/uIg/E2cjfoqsTNGo+Gd/Z4r/RpDJ9dRBZ2etcl16QKFm7R9yyOh10
ZZcHTNPXlQEZrCsYU28By3ZRoQhOVdiHgi09+jgErLPfAgMBAAE=
-----END PUBLIC KEY-----
"""

def lock(text: str) -> str:
    pub = serialization.load_pem_public_key(PUBLIC_KEY)
    key = AESGCM.generate_key(bit_length=256)
    iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, text.encode("utf-8"), None)
    wk = pub.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    b = lambda x: base64.b64encode(x).decode()
    blob = base64.b64encode(json.dumps({"v": 1, "k": b(wk), "iv": b(iv), "ct": b(ct)}).encode()).decode()
    return "-----BEGIN JKJ LOCKED-----\n" + "\n".join(textwrap.wrap(blob, 76)) + "\n-----END JKJ LOCKED-----"

if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    print(lock(src.strip()))
