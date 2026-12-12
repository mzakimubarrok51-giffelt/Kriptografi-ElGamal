"""Aplikasi desktop ElGamal (PyWebView). Logika kripto ada di elgamal.py."""
import json
import sys
from pathlib import Path

import elgamal as el


def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    return str(Path(base) / rel)


def S(d):  # bilangan besar dikirim ke JavaScript sebagai string
    return {k: str(v) for k, v in d.items()}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


class Api:
    _window = None

    def call(self, name, args):
        try:
            return getattr(self, "_" + name)(*args)
        except (ValueError, KeyError, OSError) as exc:
            return {"error": str(exc)}

    def _bundle(self, k):
        return {**S(k), "bits": k["p"].bit_length(), "checks": el.check_parameters(k["p"], k["g"], k["x"]),
                "json": {n: el.keys_to_json(k, n) for n in ("public", "private", "all")}}

    def _generate(self, bits):
        need(16 <= int(bits) <= 256, "Panjang p harus 16 sampai 256 bit.")
        return self._bundle(el.generate_keys(int(bits)))

    def _nums(self, p, g, x):
        return el.parse_int(p, "p"), el.parse_int(g, "g"), el.parse_int(x, "x")

    def _check(self, p, g, x):
        return {"checks": el.check_parameters(*self._nums(p, g, x))}

    def _make(self, p, g, x):
        p, g, x = self._nums(p, g, x)
        bad = [m for lvl, m in el.check_parameters(p, g, x) if lvl == "error"]
        need(not bad, " ".join(bad))
        return self._bundle(el.make_keys(p, g, x))

    def _parse_keys(self, text):
        return S(el.keys_from_json(text))

    def _encrypt(self, y, g, p, message, mode, k):
        y, g, p = (el.parse_int(v, n) for v, n in ((y, "y"), (g, "g"), (p, "p")))
        need(p >= 3 and el.is_prime(p), "p harus bilangan prima (p >= 3).")
        need(1 < g < p and 0 < y < p, "Kunci publik tidak valid: butuh 1 < g < p dan 0 < y < p.")
        blocks = el.text_to_blocks(message, p) if mode == "text" else [el.parse_int(message, "m")]
        rows = el.encrypt_blocks(blocks, y, g, p, None if k is None else el.parse_int(k, "k"))
        return {"cipher": el.format_ciphertext([(r["a"], r["b"]) for r in rows]),
                "block": el.block_size(p),
                "rows": [{**S(r), "label": el.block_label(r["m"], p)} for r in rows]}

    def _decrypt(self, x, p, cipher, mode):
        x, p = el.parse_int(x, "x"), el.parse_int(p, "p")
        need(p >= 3 and el.is_prime(p), "p harus bilangan prima (p >= 3).")
        need(1 <= x <= p - 2, "Kunci privat tidak valid: butuh 1 <= x <= p - 2.")
        rows = el.decrypt_blocks(el.parse_ciphertext(cipher), x, p)
        blocks = [r["m"] for r in rows]
        out = {"exp": str(p - 1 - x), "warning": None, "plain": ", ".join(map(str, blocks)),
               "rows": [{**S(r), "label": el.block_label(r["m"], p)} for r in rows]}
        if mode == "text":
            try:
                out["plain"] = el.blocks_to_text(blocks, p)
            except ValueError as exc:
                out["warning"] = str(exc)
        return out

    def _save(self, filename, content):
        import webview
        path = self._window.create_file_dialog(webview.SAVE_DIALOG, save_filename=filename)
        if not path:
            return {"saved": None}
        path = path if isinstance(path, str) else path[0]
        Path(path).write_text(content, encoding="utf-8")
        return {"saved": path}


def selftest() -> int:
    """ElGamal-Cryptography.exe --selftest  -> menulis selftest.log di samping exe."""
    log = []
    try:
        import clr  # noqa: F401  (pythonnet, dibutuhkan WebView2)
        import webview  # noqa: F401
        api = Api()
        demo = api.call("encrypt", ["1185", "2", "2357", "2035", "num", "1520"])
        need(demo["cipher"] == "(1430, 697)", "contoh kuliah tidak cocok")
        k = api.call("generate", [128])
        msg = "Halo, ElGamal! \u2713 uji multi-blok"
        c = api.call("encrypt", [k["y"], k["g"], k["p"], msg, "text", None])
        need(api.call("decrypt", [k["x"], k["p"], c["cipher"], "text"])["plain"] == msg, "round-trip gagal")
        files = ["web/index.html", "web/app.js", "web/katex/katex.min.js", "background.jpg",
                 "Taher_Elgamal.jpg", "elgamal_flow.svg", "zaki.png", "yohana.png"]
        for f in files:
            need(Path(resource_path("assets/" + f)).is_file(), "aset hilang: " + f)
        log.append("OK: kripto, modul GUI, dan aset lengkap")
        code = 0
    except Exception as exc:  # laporkan apa pun ke log
        log.append(f"GAGAL: {exc!r}")
        code = 1
    here = Path(sys.executable if getattr(sys, "frozen", False) else __file__).parent
    (here / "selftest.log").write_text("\n".join(log), encoding="utf-8")
    return code


def main():
    import webview
    api = Api()
    api._window = webview.create_window("Algoritma ElGamal", Path(resource_path("assets/web/index.html")).as_uri(),
                                        js_api=api, width=1280, height=820, min_size=(900, 600),
                                        text_select=True)
    try:
        webview.start(gui="edgechromium" if sys.platform == "win32" else None)
    except Exception as exc:
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                0, f"Gagal membuka jendela. Pasang Microsoft Edge WebView2 Runtime.\n\n{exc}", "ElGamal", 0x10)
        raise


if __name__ == "__main__":
    sys.exit(selftest()) if "--selftest" in sys.argv else main()
