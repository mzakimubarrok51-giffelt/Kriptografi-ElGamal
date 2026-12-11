"""encrypt.py - halaman enkripsi pesan dengan kunci publik."""
from __future__ import annotations

import streamlit as st

from . import elgamal as el
from .keygen import key_picker
from .ui import MODE_NUM, MODE_TEXT, NAV_DEC, go_button, result_box

K_RANDOM = "Acak untuk tiap blok (disarankan)"
K_MANUAL = "Manual (satu nilai k untuk semua blok)"


def _compute(pub: dict[str, int], mode: str, k: int | None) -> dict:
    p, g, y = pub["p"], pub["g"], pub["y"]
    if mode == MODE_TEXT:
        blocks = el.text_to_blocks(st.session_state["enc_text"], p)
    else:
        m = el.parse_int(st.session_state["enc_num"], "m")
        if not 0 <= m <= p - 1:
            raise ValueError("Pesan m harus berada di [0, p - 1].")
        blocks = [m]
    rows = el.encrypt_blocks(blocks, y, g, p, k)
    pairs = [(r["a"], r["b"]) for r in rows]
    return {"rows": rows, "pairs": pairs, "mode": mode, "p": p, "g": g, "y": y,
            "text": el.format_ciphertext(pairs)}


def _show_result(res: dict) -> None:
    p, g, y, rows = res["p"], res["g"], res["y"], res["rows"]
    st.subheader("Hasil enkripsi")
    st.latex(r"a = g^{k} \bmod p \qquad b = y^{k} \cdot m \bmod p")

    table = []
    for r in rows:
        row = {"Blok": r["index"]}
        if res["mode"] == MODE_TEXT:
            row["Isi"] = el.block_label(r["m"], p)
        row.update({"m": str(r["m"]), "k": str(r["k"]), "a": str(r["a"]), "b": str(r["b"])})
        table.append(row)
    st.dataframe(table, hide_index=True)

    result_box("Cipherteks (a, b) per blok", res["text"], "cipher")
    st.caption(f"{len(rows)} blok menjadi {2 * len(rows)} bilangan: cipherteks berukuran dua kali plainteks. "
               f"Dihitung dengan p = {el.short_int(p)}.")

    with st.expander("Lihat perhitungan tiap blok"):
        s = el.short_int
        for r in rows:
            st.code(f"Blok {r['index']}  (m = {s(r['m'])}, k = {s(r['k'])})\n"
                    f"a = g^k mod p   = {s(g)}^{s(r['k'])} mod {s(p)} = {s(r['a'])}\n"
                    f"b = y^k·m mod p = {s(y)}^{s(r['k'])} · {s(r['m'])} mod {s(p)} = {s(r['b'])}",
                    language=None)

    c1, c2 = st.columns(2)
    c1.download_button("Unduh cipherteks (.txt)", res["text"], "cipherteks_elgamal.txt",
                       "text/plain", key="enc_dl")
    with c2:
        go_button("Lanjut ke Dekripsi", NAV_DEC, "enc_next")


def render() -> None:
    st.title("Enkripsi")
    st.write("Pengirim mengenkripsi pesan memakai kunci publik penerima (y, g, p).")

    pub = key_picker("public")
    if pub is None:
        return
    p = pub["p"]

    mode = st.radio("Jenis pesan", [MODE_TEXT, MODE_NUM], horizontal=True, key="enc_mode")
    if mode == MODE_TEXT:
        n = el.block_size(p)
        if n < 1:
            st.error("p terlalu kecil untuk teks (butuh p > 255). Gunakan mode angka atau p yang lebih besar.")
            return
        st.text_area("Plainteks", value="Halo, ElGamal!", key="enc_text")
        st.caption(f"p berukuran {p.bit_length()} bit, sehingga teks dipecah menjadi blok {n} byte "
                   f"(nilai tiap blok selalu < p).")
    else:
        st.text_input("Pesan m (0 ≤ m ≤ p − 1)", value="2035", key="enc_num")

    k_mode = st.radio("Bilangan acak k", [K_RANDOM, K_MANUAL], key="enc_kmode")
    k_val = None
    if k_mode == K_MANUAL:
        k_s = st.text_input("k (1 ≤ k ≤ p − 2)", value="1520", key="enc_k")
        st.warning("Memakai k yang sama untuk beberapa pesan membocorkan hubungan antar plainteks. "
                   "Gunakan hanya untuk mencocokkan contoh kuliah.")
        try:
            k_val = el.parse_int(k_s, "k")
        except ValueError as exc:
            st.error(str(exc))
            return

    if st.button("Enkripsi pesan", type="primary", key="enc_btn"):
        try:
            res = _compute(pub, mode, k_val)
            st.session_state["enc_result"] = res
            st.session_state["last_cipher"] = {"text": res["text"], "mode": mode}
        except ValueError as exc:
            st.session_state.pop("enc_result", None)
            st.error(str(exc))

    if st.session_state.get("enc_result"):
        _show_result(st.session_state["enc_result"])
