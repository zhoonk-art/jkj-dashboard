#!/usr/bin/env node
// 정강정 요청함 잠금 도구 (Node.js 18+, 설치할 것 없음).
// 사용법: echo '항목: 가스비 ...' | node jkj_lock.mjs   또는   node jkj_lock.mjs 내용.txt
import { publicEncrypt, randomBytes, createCipheriv, constants } from 'node:crypto';
import { readFileSync } from 'node:fs';

const PUBLIC_KEY = `-----BEGIN PUBLIC KEY-----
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
`;

export function lock(text) {
  const key = randomBytes(32), iv = randomBytes(12);
  const c = createCipheriv('aes-256-gcm', key, iv);
  const ct = Buffer.concat([c.update(text, 'utf8'), c.final(), c.getAuthTag()]);
  const k = publicEncrypt({ key: PUBLIC_KEY, padding: constants.RSA_PKCS1_OAEP_PADDING, oaepHash: 'sha256' }, key);
  const blob = Buffer.from(JSON.stringify({ v: 1, k: k.toString('base64'), iv: iv.toString('base64'), ct: ct.toString('base64') })).toString('base64');
  return '-----BEGIN JKJ LOCKED-----\n' + blob.match(/.{1,76}/g).join('\n') + '\n-----END JKJ LOCKED-----';
}

const src = process.argv[2] ? readFileSync(process.argv[2], 'utf8') : readFileSync(0, 'utf8');
console.log(lock(src.trim()));
