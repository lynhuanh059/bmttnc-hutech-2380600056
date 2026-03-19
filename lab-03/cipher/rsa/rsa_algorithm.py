import os
import json
import math
from hashlib import sha256


def _egcd(a, b):
    if a == 0:
        return b, 0, 1
    else:
        g, y, x = _egcd(b % a, a)
        return g, x - (b // a) * y, y


def _modinv(a, m):
    g, x, _ = _egcd(a, m)
    if g != 1:
        raise ValueError("No modular inverse")
    return x % m


class RSACipher:
    def __init__(self, key_dir=None):
        self.key_dir = key_dir or os.path.join(os.path.dirname(__file__), "keys")
        os.makedirs(self.key_dir, exist_ok=True)
        self.private_file = os.path.join(self.key_dir, "private_key.json")
        self.public_file = os.path.join(self.key_dir, "public_key.json")

    def generate_keys(self):
        p = 3557
        q = 3671
        n = p * q
        phi = (p - 1) * (q - 1)

        e = 65537
        if math.gcd(e, phi) != 1:
            e = 17

        d = _modinv(e, phi)

        private = {"d": d, "n": n}
        public = {"e": e, "n": n}

        with open(self.private_file, "w", encoding="utf-8") as f:
            json.dump(private, f)

        with open(self.public_file, "w", encoding="utf-8") as f:
            json.dump(public, f)

        return private, public

    def load_keys(self):
        if not os.path.exists(self.private_file) or not os.path.exists(self.public_file):
            self.generate_keys()

        with open(self.private_file, "r", encoding="utf-8") as f:
            private = json.load(f)

        with open(self.public_file, "r", encoding="utf-8") as f:
            public = json.load(f)

        return private, public

    def encrypt(self, message: str, key: dict) -> bytes:
        if "e" not in key and "d" not in key:
            raise ValueError("Key missing e/d")

        exp = key.get("e") or key.get("d")
        n = key["n"]
        blocks = [str(pow(ord(c), exp, n)) for c in message]
        return ",".join(blocks).encode("utf-8")

    def decrypt(self, ciphertext: bytes, key: dict) -> str:
        if "d" not in key:
            raise ValueError("Private key required for decryption")

        d = key["d"]
        n = key["n"]
        text = ciphertext.decode("utf-8")
        if text == "":
            return ""

        blocks = text.split(",")
        return "".join(chr(pow(int(b), d, n)) for b in blocks)

    def sign(self, message: str, private_key: dict) -> bytes:
        d = private_key.get("d")
        n = private_key.get("n")
        if d is None or n is None:
            raise ValueError("Private key required for signing")
        digest = int.from_bytes(sha256(message.encode("utf-8")).digest(), "big")
        digest_mod = digest % n
        signature_int = pow(digest_mod, d, n)
        size = (n.bit_length() + 7) // 8
        return signature_int.to_bytes(size, "big")

    def verify(self, message: str, signature: bytes, public_key: dict) -> bool:
        e = public_key.get("e")
        n = public_key.get("n")
        if e is None or n is None:
            raise ValueError("Public key required for verification")

        digest = int.from_bytes(sha256(message.encode("utf-8")).digest(), "big")
        digest_mod = digest % n
        signature_int = int.from_bytes(signature, "big")
        computed = pow(signature_int, e, n)
        return computed == digest_mod
