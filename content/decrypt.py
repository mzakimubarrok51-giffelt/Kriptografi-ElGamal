"""decrypt.py - halaman dekripsi cipherteks dengan kunci privat."""
from __future__ import annotations

import streamlit as st

from . import elgamal as el
from .keygen import key_picker
from .ui import MODE_NUM, MODE_TEXT, result_box

EXAMPLE_CIPHER = "(1430, 697)"  # cipherteks contoh kuliah


def _fill_last() -> None:
    """Callback: isi kolom cipherteks dari hasil enkripsi terakhir."""
    last = st.session_state.get("last_cipher")
    if last:
        st.session_state["dec_input"] = last["text"]
        st.session_state["dec_mode"] = last["mode"]


def _compute(priv: dict[str, int], mode: str) -> dict:
    x, p = priv["x"], priv["p"]
    pairs = el.parse_ciphertext(st.session_state["dec_input"])
    rows = el.decrypt_blocks(pairs, x, p)
    blocks = [r["m"] for r in rows]
    res = {"rows": rows, "mode": mode, "x": x, "p": p, "text": None, "warning": None}
    if mode == MODE_TEXT:
        try:
            res["text"] = el.blocks_to_text(blocks, p)
        except ValueError as exc:
            res["warning"] = str(exc)
    return res


def _show_result(res: dict) -> None:
    p, x, rows = res["p"], res["x"], res["rows"]
    st.subheader("Hasil dekripsi")
    st.latex(r"m = b \cdot (a^{x})^{-1} \bmod p = b \cdot a^{\,p-1-x} \bmod p")

    table = []
    for r in rows:
        row = {"Blok": r["index"], "a": str(r["a"]), "b": str(r["b"]),
               "a^(p−1−x) mod p": str(r["inv"]), "m": str(r["m"])}
        if res["mode"] == MODE_TEXT:
            row["Isi"] = el.block_label(r["m"], p)
        table.append(row)
    st.dataframe(table, hide_index=True)

    if res["mode"] == MODE_TEXT:
        if res["warning"]:
            st.warning(res["warning"] + " Nilai m per blok tetap ditampilkan pada tabel.")
        else:
            result_box("Plainteks", res["text"], "plain")
    else:
        result_box("Plainteks (m)", ", ".join(str(r["m"]) for r in rows), "plain")

    with st.expander("Lihat perhitungan tiap blok"):
        s = el.short_int
        for r in rows:
            st.code(f"Blok {r['index']}  (a = {s(r['a'])}, b = {s(r['b'])})\n"
                    f"1/a^x = a^(p-1-x) mod p = {s(r['a'])}^{s(p - 1 - x)} mod {s(p)} = {s(r['inv'])}\n"
                    f"m = b · (1/a^x) mod p   = {s(r['b'])} · {s(r['inv'])} mod {s(p)} = {s(r['m'])}",
                    language=None)


def render() -> None:
    st.title("Dekripsi")
    st.write("Penerima membuka cipherteks (a, b) memakai kunci privat (x, p).")

    priv = key_picker("private")
    if priv is None:
        return

    st.session_state.setdefault("dec_input", EXAMPLE_CIPHER)
    st.session_state.setdefault("dec_mode", MODE_NUM)

    st.text_area("Cipherteks", key="dec_input", height=140,
                 help="Satu pasangan (a, b) per blok. Format (a, b), a,b, atau a b sama-sama diterima.")
    st.button("Isi dari hasil enkripsi terakhir", key="dec_fill", on_click=_fill_last,
              disabled=not st.session_state.get("last_cipher"))
    mode = st.radio("Tampilkan plainteks sebagai", [MODE_TEXT, MODE_NUM], horizontal=True, key="dec_mode")

    if st.button("Dekripsi cipherteks", type="primary", key="dec_btn"):
        try:
            st.session_state["dec_result"] = _compute(priv, mode)
        except ValueError as exc:
            st.session_state.pop("dec_result", None)
            st.error(str(exc))

    if st.session_state.get("dec_result"):
        _show_result(st.session_state["dec_result"])
