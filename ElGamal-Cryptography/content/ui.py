"""ui.py - komponen tampilan yang dipakai bersama oleh semua halaman."""
from __future__ import annotations

from html import escape

import streamlit as st

NAV_ABOUT = "Tentang ElGamal"
NAV_KEYGEN = "Pembangkitan Kunci"
NAV_ENC = "Enkripsi"
NAV_DEC = "Dekripsi"
NAV_TEAM = "Detail Anggota" 
NAV_ALL = [NAV_ABOUT, NAV_KEYGEN, NAV_ENC, NAV_DEC, NAV_TEAM]

MODE_TEXT = "Teks"
MODE_NUM = "Angka (satu blok)"


def goto(page: str) -> None:
    """Callback tombol: pindah halaman lewat state radio navigasi."""
    st.session_state["nav"] = page


def go_button(label: str, page: str, key: str) -> None:
    st.button(label, key=key, on_click=goto, args=(page,))


def show_checks(checks: list[tuple[str, str]]) -> None:
    """Tampilkan hasil validasi sebagai daftar ringkas berwarna."""
    items = "".join(f'<li class="chk-{lvl}">{escape(msg)}</li>' for lvl, msg in checks)
    st.markdown(f'<ul class="checks">{items}</ul>', unsafe_allow_html=True)


def key_card(title: str, kind: str, items: list[tuple[str, int | str]], note: str) -> str:
    """HTML kartu kunci. kind: 'public' (teal) atau 'secret' (mawar)."""
    rows = "".join(f"<dt>{escape(k)}</dt><dd>{escape(str(v))}</dd>" for k, v in items)
    return (f'<div class="key-card key-{kind}"><h4>{escape(title)}</h4>'
            f'<dl>{rows}</dl><p>{escape(note)}</p></div>')


def result_box(label: str, value: str, kind: str = "cipher") -> None:
    """Kotak hasil utama. kind: 'cipher' (indigo) atau 'plain' (teal)."""
    st.markdown(f'<div class="result result-{kind}"><span>{escape(label)}</span>'
                f'<code>{escape(value)}</code></div>', unsafe_allow_html=True)
