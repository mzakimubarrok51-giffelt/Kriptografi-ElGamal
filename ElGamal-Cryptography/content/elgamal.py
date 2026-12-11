"""
elgamal.py - logika inti algoritma ElGamal (tanpa dependensi Streamlit).

Mengikuti bahan kuliah IF4020 Kriptografi (Rinaldi Munir, STEI ITB):
  Kunci publik : (y, g, p)        y = g^x mod p
  Kunci privat : (x, p)           1 <= x <= p - 2
  Enkripsi     : a = g^k mod p,   b = y^k * m mod p
  Dekripsi     : m = b * a^(p-1-x) mod p

Modul ini hanya untuk pembelajaran, bukan untuk melindungi data sungguhan.
"""
from __future__ import annotations

import json
import math
import re
import secrets

# --------------------------------------------------------------------------
# Aritmetika modular
# --------------------------------------------------------------------------


def mod_exp(base: int, exp: int, mod: int) -> int:
    """Eksponensiasi modular dengan metode square-and-multiply: base^exp mod mod."""
    if mod == 1:
        return 0
    result, base = 1, base % mod
    while exp > 0:
        if exp & 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return result


def mod_inverse_fermat(a: int, x: int, p: int) -> int:
    """(a^x)^-1 mod p = a^(p-1-x) mod p, memakai Teorema Kecil Fermat (p prima)."""
    return mod_exp(a, p - 1 - x, p)


# --------------------------------------------------------------------------
# Bilangan prima
# --------------------------------------------------------------------------


def _sieve(limit: int) -> list[int]:
    flags = bytearray([1]) * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if flags[i]:
            flags[i * i :: i] = bytearray(len(flags[i * i :: i]))
    return [i for i, f in enumerate(flags) if f]


_SMALL_PRIMES = _sieve(1000)
_MR_DETERMINISTIC_LIMIT = 3_317_044_064_679_887_385_961_981  # valid untuk 13 basis prima pertama


def is_prime(n: int, rounds: int = 32) -> bool:
    """Uji keprimaan Miller-Rabin (deterministik untuk n < 3,3 x 10^24)."""
    if n < 2:
        return False
    for sp in _SMALL_PRIMES:
        if n == sp:
            return True
        if n % sp == 0:
            return False
    if n < 1009 * 1009:  # tidak punya faktor <= 997 -> pasti prima
        return True
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    if n < _MR_DETERMINISTIC_LIMIT:
        bases = _SMALL_PRIMES[:13]
    else:
        bases = [secrets.randbelow(n - 3) + 2 for _ in range(rounds)]
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def generate_safe_prime(bits: int) -> tuple[int, int]:
    """Bangkitkan prima aman p = 2q + 1 (q juga prima) dengan panjang tepat `bits` bit."""
    if bits < 12:
        raise ValueError("Panjang p minimal 12 bit.")
    sieve = _SMALL_PRIMES[1:]
    while True:
        q = secrets.randbits(bits - 1) | (1 << (bits - 2)) | 1
        p = 2 * q + 1
        if any(q % sp == 0 or p % sp == 0 for sp in sieve):
            continue
        if is_prime(q) and is_prime(p):
            return p, q


def _pollard_rho(n: int) -> int:
    if n % 2 == 0:
        return 2
    while True:
        c = secrets.randbelow(n - 1) + 1
        x = y = secrets.randbelow(n)
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
        if d != n:
            return d


def _factor_rec(m: int, factors: dict[int, int]) -> None:
    if m == 1:
        return
    if is_prime(m):
        factors[m] = factors.get(m, 0) + 1
        return
    d = _pollard_rho(m)
    _factor_rec(d, factors)
    _factor_rec(m // d, factors)


def factorize(n: int) -> dict[int, int]:
    """Faktorisasi prima n -> {prima: pangkat} (trial division + Pollard rho)."""
    factors: dict[int, int] = {}
    for sp in _SMALL_PRIMES:
        if sp * sp > n:
            break
        while n % sp == 0:
            factors[sp] = factors.get(sp, 0) + 1
            n //= sp
    if n > 1:
        _factor_rec(n, factors)
    return factors


def is_primitive_root(g: int, p: int) -> bool:
    """True jika g adalah akar primitif (pembangkit) modulo prima p."""
    if not 1 < g < p:
        return False
    return all(mod_exp(g, (p - 1) // q, p) != 1 for q in factorize(p - 1))


# --------------------------------------------------------------------------
# Pembangkitan kunci
# --------------------------------------------------------------------------

PRIMITIVE_CHECK_MAX_BITS = 96  # batas ukuran p untuk pengecekan akar primitif


def make_keys(p: int, g: int, x: int) -> dict[str, int]:
    """Hitung kunci publik y = g^x mod p dari parameter yang dipilih."""
    return {"p": p, "g": g, "x": x, "y": mod_exp(g, x, p)}


def generate_keys(bits: int) -> dict[str, int]:
    """Bangkitkan p (prima aman), g (akar primitif) dan x secara acak."""
    p, q = generate_safe_prime(bits)
    while True:  # p - 1 = 2q, jadi g generator <=> g^2 != 1 dan g^q != 1
        g = secrets.randbelow(p - 3) + 2
        if mod_exp(g, 2, p) != 1 and mod_exp(g, q, p) != 1:
            break
    x = secrets.randbelow(p - 2) + 1
    return make_keys(p, g, x)


def check_parameters(p: int, g: int, x: int | None = None) -> list[tuple[str, str]]:
    """Validasi parameter kunci. Mengembalikan daftar (level, pesan); level: ok/warn/error/info."""
    if p < 3 or not is_prime(p):
        return [("error", "p harus bilangan prima (p >= 3).")]
    checks = [("ok", f"p adalah bilangan prima ({p.bit_length()} bit).")]
    if not 1 < g < p:
        checks.append(("error", "g harus memenuhi 1 < g < p."))
    else:
        checks.append(("ok", "g berada pada rentang 1 < g < p."))
        if p.bit_length() <= PRIMITIVE_CHECK_MAX_BITS:
            if is_primitive_root(g, p):
                checks.append(("ok", "g adalah akar primitif modulo p (pembangkit)."))
            else:
                checks.append(("warn", "g bukan akar primitif modulo p. Algoritma tetap berjalan, "
                                       "tetapi himpunan nilai y menyempit sehingga lebih lemah."))
        else:
            checks.append(("info", "Pengecekan akar primitif dilewati karena p terlalu besar."))
    if x is not None:
        if 1 <= x <= p - 2:
            checks.append(("ok", "x berada pada rentang 1 <= x <= p - 2."))
        else:
            checks.append(("error", "x harus memenuhi 1 <= x <= p - 2."))
    if block_size(p) < 1:
        checks.append(("warn", "p <= 255, sehingga hanya bisa dipakai untuk pesan berupa angka (bukan teks)."))
    return checks


# --------------------------------------------------------------------------
# Konversi teks <-> blok angka
# --------------------------------------------------------------------------


def block_size(p: int) -> int:
    """Jumlah byte per blok agar nilai blok selalu < p."""
    return (p.bit_length() - 1) // 8


def text_to_blocks(text: str, p: int) -> list[int]:
    """Ubah teks (UTF-8) menjadi blok-blok bilangan bulat di dalam [0, p-1]."""
    n = block_size(p)
    if n < 1:
        raise ValueError("p terlalu kecil untuk mengenkripsi teks (butuh p > 255).")
    data = text.encode("utf-8")
    if not data:
        raise ValueError("Plainteks tidak boleh kosong.")
    if len(data) % n:
        data += b"\x00" * (n - len(data) % n)  # padding nol pada blok terakhir
    return [int.from_bytes(data[i : i + n], "big") for i in range(0, len(data), n)]


def blocks_to_bytes(blocks: list[int], p: int) -> bytes:
    n = block_size(p)
    try:
        return b"".join(m.to_bytes(n, "big") for m in blocks)
    except OverflowError as exc:
        raise ValueError("Nilai blok tidak bisa dipetakan ke teks (kunci atau cipherteks salah?).") from exc


def blocks_to_text(blocks: list[int], p: int) -> str:
    """Kebalikan text_to_blocks. Melempar ValueError bila hasil bukan teks UTF-8 yang valid."""
    data = blocks_to_bytes(blocks, p).rstrip(b"\x00")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Hasil dekripsi bukan teks UTF-8 yang valid (kunci atau cipherteks salah?).") from exc


def block_label(m: int, p: int) -> str:
    """Tampilan ringkas isi blok: karakter bila bisa dicetak, selain itu heksadesimal."""
    n = block_size(p)
    try:
        raw = m.to_bytes(n, "big")
        s = raw.decode("utf-8")
        if s.isprintable():
            return s
        return "0x" + raw.hex()
    except (OverflowError, UnicodeDecodeError, ValueError):
        return "-"


# --------------------------------------------------------------------------
# Enkripsi & dekripsi
# --------------------------------------------------------------------------


def random_k(p: int) -> int:
    return secrets.randbelow(p - 2) + 1  # 1 <= k <= p - 2


def encrypt_blocks(blocks: list[int], y: int, g: int, p: int, k: int | None = None) -> list[dict[str, int]]:
    """Enkripsi tiap blok m: a = g^k mod p, b = y^k * m mod p. k=None -> k acak tiap blok."""
    if k is not None and not 1 <= k <= p - 2:
        raise ValueError("k harus memenuhi 1 <= k <= p - 2.")
    rows = []
    for i, m in enumerate(blocks, 1):
        if not 0 <= m <= p - 1:
            raise ValueError(f"Blok {i}: nilai m harus berada di [0, p - 1].")
        ki = k if k is not None else random_k(p)
        rows.append({"index": i, "m": m, "k": ki,
                     "a": mod_exp(g, ki, p),
                     "b": (mod_exp(y, ki, p) * m) % p})
    return rows


def decrypt_blocks(pairs: list[tuple[int, int]], x: int, p: int) -> list[dict[str, int]]:
    """Dekripsi tiap pasangan (a, b): m = b * a^(p-1-x) mod p."""
    rows = []
    for i, (a, b) in enumerate(pairs, 1):
        if not 1 <= a <= p - 1 or not 0 <= b <= p - 1:
            raise ValueError(f"Blok {i}: a harus di [1, p - 1] dan b di [0, p - 1].")
        inv = mod_inverse_fermat(a, x, p)
        rows.append({"index": i, "a": a, "b": b, "inv": inv, "m": (b * inv) % p})
    return rows


# --------------------------------------------------------------------------
# Serialisasi
# --------------------------------------------------------------------------


def parse_int(text: str, name: str = "nilai") -> int:
    t = str(text).strip().replace(" ", "").replace("_", "")
    if not re.fullmatch(r"-?\d+", t):
        raise ValueError(f"{name} harus berupa bilangan bulat.")
    return int(t)


def short_int(n: int, head: int = 14, tail: int = 8, limit: int = 40) -> str:
    s = str(n)
    return s if len(s) <= limit else f"{s[:head]}...{s[-tail:]} ({len(s)} digit)"


def format_ciphertext(pairs: list[tuple[int, int]]) -> str:
    return "\n".join(f"({a}, {b})" for a, b in pairs)


def parse_ciphertext(text: str) -> list[tuple[int, int]]:
    """Baca cipherteks; semua bilangan bulat dipasangkan berurutan sebagai (a, b)."""
    nums = [int(t) for t in re.findall(r"\d+", text)]
    if not nums:
        raise ValueError("Cipherteks kosong. Masukkan pasangan (a, b).")
    if len(nums) % 2:
        raise ValueError("Jumlah angka ganjil; setiap blok membutuhkan pasangan (a, b).")
    return list(zip(nums[0::2], nums[1::2]))


def keys_to_json(keys: dict[str, int], part: str = "all") -> str:
    s = {k: str(v) for k, v in keys.items()}
    pub = {"type": "elgamal-public", "y": s["y"], "g": s["g"], "p": s["p"]}
    priv = {"type": "elgamal-private", "x": s["x"], "p": s["p"]}
    obj = pub if part == "public" else priv if part == "private" else {"public": pub, "private": priv}
    return json.dumps(obj, indent=2)


def keys_from_json(text: str) -> dict[str, int]:
    """Baca kunci dari JSON (kunci publik, privat, atau keduanya)."""
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("Berkas bukan JSON yang valid.") from exc
    if not isinstance(obj, dict):
        raise ValueError("Format JSON kunci tidak dikenali.")
    flat: dict[str, int] = {}
    for part in (obj, obj.get("public"), obj.get("private")):
        if isinstance(part, dict):
            for key in ("p", "g", "x", "y"):
                if key in part:
                    flat[key] = parse_int(part[key], key)
    return flat
