"""keygen.py - halaman pembangkitan kunci + pemilih kunci untuk halaman lain."""
from __future__ import annotations

import streamlit as st

from . import elgamal as el
from .ui import NAV_ENC, go_button, key_card, show_checks

DEMO = {"p": "2357", "g": "2", "x": "1751"}  # contoh dari bahan kuliah


def _show_keys(keys: dict[str, int]) -> None:
    pub = key_card("Kunci publik", "public",
                   [("y", keys["y"]), ("g", keys["g"]), ("p", keys["p"])],
                   "Boleh dibagikan kepada pengirim pesan.")
    priv = key_card("Kunci privat", "secret",
                    [("x", keys["x"]), ("p", keys["p"])],
                    "Simpan sendiri. Siapa pun yang memilikinya bisa membaca pesan Anda.")
    st.markdown(f'<div class="key-grid">{pub}{priv}</div>', unsafe_allow_html=True)

    st.markdown("**Perhitungan kunci publik**")
    s = el.short_int
    st.code(f"y = g^x mod p\n  = {s(keys['g'])}^{s(keys['x'])} mod {s(keys['p'])}\n  = {s(keys['y'])}",
            language=None)

    c1, c2, c3 = st.columns(3)
    c1.download_button("Unduh kunci publik", el.keys_to_json(keys, "public"),
                       "elgamal_public.json", "application/json", key="dl_pub")
    c2.download_button("Unduh kunci privat", el.keys_to_json(keys, "private"),
                       "elgamal_private.json", "application/json", key="dl_priv")
    c3.download_button("Unduh keduanya", el.keys_to_json(keys),
                       "elgamal_keys.json", "application/json", key="dl_all")


def _auto_mode() -> None:
    bits = st.select_slider("Panjang p (bit)", options=[16, 32, 64, 128, 256], value=64, key="kg_bits")
    st.caption("p dibangkitkan sebagai prima aman (p = 2q + 1), g sebagai akar primitif, "
               "dan x acak pada 1 ≤ x ≤ p − 2. Untuk pemakaian nyata, p setidaknya 2048 bit.")
    if st.button("Bangkitkan kunci", type="primary", key="kg_auto_btn"):
        with st.spinner("Mencari bilangan prima..."):
            st.session_state["keys"] = el.generate_keys(bits)


def _manual_mode() -> None:
    c1, c2, c3 = st.columns(3)
    p_s = c1.text_input("p (bilangan prima)", value=DEMO["p"], key="kg_p")
    g_s = c2.text_input("g (1 < g < p)", value=DEMO["g"], key="kg_g")
    x_s = c3.text_input("x (1 ≤ x ≤ p − 2)", value=DEMO["x"], key="kg_x")
    st.caption("Nilai awal adalah contoh dari bahan kuliah (p = 2357, g = 2, x = 1751).")
    try:
        p, g, x = el.parse_int(p_s, "p"), el.parse_int(g_s, "g"), el.parse_int(x_s, "x")
    except ValueError as exc:
        st.error(str(exc))
        return
    checks = el.check_parameters(p, g, x)
    show_checks(checks)
    ok = not any(level == "error" for level, _ in checks)
    if st.button("Hitung kunci publik", type="primary", disabled=not ok, key="kg_manual_btn"):
        st.session_state["keys"] = el.make_keys(p, g, x)


def _upload_section() -> None:
    with st.expander("Muat kunci dari berkas JSON"):
        f = st.file_uploader("Berkas kunci lengkap (public + private)", type=["json"], key="kg_upload")
        if f is None:
            return
        try:
            data = el.keys_from_json(f.getvalue().decode("utf-8"))
            if not {"p", "g", "x"} <= data.keys():
                raise ValueError("Berkas harus memuat p, g, dan x (gunakan 'Unduh keduanya').")
            checks = el.check_parameters(data["p"], data["g"], data["x"])
            if any(level == "error" for level, _ in checks):
                show_checks(checks)
                return
            if st.button("Pakai kunci ini", key="kg_upload_btn"):
                st.session_state["keys"] = el.make_keys(data["p"], data["g"], data["x"])
        except (ValueError, UnicodeDecodeError) as exc:
            st.error(str(exc))


def render() -> None:
    st.title("Pembangkitan Kunci")
    st.write("Penerima pesan membuat sepasang kunci. Kunci publik dibagikan ke pengirim, "
             "kunci privat disimpan sendiri.")
    mode = st.radio("Cara membuat kunci", ["Bangkitkan otomatis", "Input manual"],
                    horizontal=True, key="kg_mode")
    if mode == "Bangkitkan otomatis":
        _auto_mode()
    else:
        _manual_mode()
    _upload_section()

    keys = st.session_state.get("keys")
    if keys:
        st.subheader("Kunci aktif")
        _show_keys(keys)
        go_button("Lanjut ke Enkripsi", NAV_ENC, "kg_next")
    else:
        st.info("Belum ada kunci. Bangkitkan atau masukkan kunci di atas.")


# --------------------------------------------------------------------------
# Pemilih kunci untuk halaman Enkripsi / Dekripsi
# --------------------------------------------------------------------------

_FIELDS = {"public": ("y", "g", "p"), "private": ("x", "p")}
_DEMO_FIELDS = {"y": "1185", "g": "2", "p": "2357", "x": "1751"}
_STORED = "Kunci dari halaman Pembangkitan Kunci"


def key_picker(kind: str) -> dict[str, int] | None:
    """Tampilkan pemilih sumber kunci. kind: 'public' atau 'private'. None bila belum valid."""
    fields = _FIELDS[kind]
    options = ([_STORED] if st.session_state.get("keys") else []) + ["Input manual", "Unggah berkas JSON"]
    source = st.radio("Sumber kunci", options, horizontal=True, key=f"{kind}_src")

    if source == _STORED:
        keys = st.session_state["keys"]
        return {f: keys[f] for f in fields}

    if source == "Input manual":
        cols = st.columns(len(fields))
        try:
            vals = {f: el.parse_int(cols[i].text_input(f, value=_DEMO_FIELDS[f], key=f"{kind}_in_{f}"), f)
                    for i, f in enumerate(fields)}
        except ValueError as exc:
            st.error(str(exc))
            return None
    else:
        up = st.file_uploader("Berkas JSON kunci", type=["json"], key=f"{kind}_upload")
        if up is None:
            st.info("Unggah berkas JSON hasil unduhan dari halaman Pembangkitan Kunci.")
            return None
        try:
            data = el.keys_from_json(up.getvalue().decode("utf-8"))
            missing = [f for f in fields if f not in data]
            if missing:
                raise ValueError(f"Berkas tidak memuat: {', '.join(missing)}.")
            vals = {f: data[f] for f in fields}
        except (ValueError, UnicodeDecodeError) as exc:
            st.error(str(exc))
            return None

    p = vals["p"]
    if p < 3 or not el.is_prime(p):
        st.error("p harus bilangan prima (p >= 3).")
        return None
    if kind == "public" and not (1 < vals["g"] < p and 0 < vals["y"] < p):
        st.error("Kunci publik tidak valid: butuh 1 < g < p dan 0 < y < p.")
        return None
    if kind == "private" and not 1 <= vals["x"] <= p - 2:
        st.error("Kunci privat tidak valid: butuh 1 ≤ x ≤ p − 2.")
        return None
    return vals
