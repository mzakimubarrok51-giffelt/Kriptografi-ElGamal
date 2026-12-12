"""about.py - halaman penjelasan teori, sejarah, rumus, dan contoh kasus ElGamal."""
from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

from . import elgamal as el
from .ui import NAV_KEYGEN, go_button

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def _svg_image(name: str, alt: str) -> None:
    """Sisipkan SVG dari folder assets sebagai gambar base64 (andal di semua versi Streamlit)."""
    path = ASSETS / name
    if not path.exists():
        st.info(f"Diagram {name} tidak ditemukan di folder assets.")
        return
    data = base64.b64encode(path.read_bytes()).decode()
    st.markdown(f'<div class="diagram"><img alt="{alt}" src="data:image/svg+xml;base64,{data}"></div>',
                unsafe_allow_html=True)


def _photo(name: str, alt: str, caption: str) -> None:
    """Sisipkan foto dari folder assets sebagai gambar base64 dengan keterangan."""
    path = ASSETS / name
    if not path.exists():
        return
    data = base64.b64encode(path.read_bytes()).decode()
    st.markdown(f'<figure class="portrait"><img alt="{alt}" src="data:image/jpeg;base64,{data}">'
                f'<figcaption>{caption}</figcaption></figure>', unsafe_allow_html=True)


def _tab_overview() -> None:
    c_photo, c_text = st.columns([1, 2.6], gap="large")
    with c_photo:
        _photo("taher_elgamal.jpg", "Foto Taher Elgamal", "Taher Elgamal")
    with c_text:
        st.subheader("Sejarah singkat")
        st.write("Algoritma ElGamal dibuat oleh Taher Elgamal pada tahun 1985 dan pertama kali diterbitkan "
                 "dalam makalah *A public key cryptosystem and a signature scheme based on discrete logarithms*. "
                 "Algoritma ini bersifat asimetris: kunci untuk mengenkripsi (publik) berbeda dari kunci "
                 "untuk mendekripsi (privat).")

        st.subheader("Dasar keamanan")
        st.write("Keamanan ElGamal bertumpu pada sulitnya menghitung **logaritma diskrit**: jika p bilangan "
                 "prima serta g dan y bilangan bulat, carilah x sehingga")
        st.latex(r"g^{x} \equiv y \pmod{p}")
        st.write("Menghitung y dari x mudah (eksponensiasi modular), sedangkan memulihkan x dari y sangat "
                 "sulit bila p besar.")
    st.subheader("Properti algoritma")
    st.markdown(
        "| Besaran | Keterangan | Sifat |\n|---|---|---|\n"
        "| p | bilangan prima | tidak rahasia |\n"
        "| g | bilangan acak, g < p | tidak rahasia |\n"
        "| x | bilangan acak, 1 ≤ x ≤ p − 2 | **rahasia** (kunci privat) |\n"
        "| y = gˣ mod p | hasil pemangkatan | tidak rahasia (kunci publik) |\n"
        "| m | plainteks | **rahasia** |\n"
        "| (a, b) | cipherteks | tidak rahasia |")
    st.subheader("Alur kerja")
    _svg_image("elgamal_flow.svg", "Diagram alur ElGamal antara penerima dan pengirim")

def _tab_formulas() -> None:
    st.subheader("1. Pembangkitan kunci")
    st.markdown("Pilih bilangan prima **p**, lalu dua bilangan acak **g** (g < p) dan **x** (1 ≤ x ≤ p − 2).")
    st.latex(r"y = g^{x} \bmod p")
    st.markdown("Kunci publik berupa tripel **(y, g, p)**; kunci privat berupa pasangan **(x, p)**.")

    st.subheader("2. Enkripsi")
    st.markdown("Susun plainteks menjadi blok-blok m dengan nilai di dalam [0, p − 1], lalu pilih bilangan "
                "acak **k** dengan 1 ≤ k ≤ p − 2. Setiap blok dienkripsi menjadi pasangan (a, b):")
    st.latex(r"a = g^{k} \bmod p \qquad b = y^{k} \cdot m \bmod p")
    st.markdown("Karena setiap blok menghasilkan dua bilangan, cipherteks berukuran **dua kali** plainteks.")

    st.subheader("3. Dekripsi")
    st.latex(r"(a^{x})^{-1} = a^{\,p-1-x} \bmod p")
    st.latex(r"m = b \cdot (a^{x})^{-1} \bmod p")
    st.markdown("Bentuk pertama memakai Teorema Kecil Fermat: karena p prima, "
                r"$a^{p-1} \equiv 1 \pmod p$, sehingga $a^{p-1-x}$ adalah invers dari $a^{x}$.")

    st.subheader("Mengapa dekripsi benar")
    st.latex(r"b \cdot a^{-x} = y^{k} m \cdot g^{-kx} = (g^{x})^{k}\, m\, g^{-kx} = m \pmod p")


def _tab_example() -> None:
    st.subheader("Contoh kasus: Alice dan Bob")
    st.write("Alice membangkitkan kunci, Bob mengenkripsi pesan dengan kunci publik Alice, lalu Alice "
             "mendekripsinya. Semua angka di bawah dihitung langsung oleh program ini.")

    p, g, x, k, m = 2357, 2, 1751, 1520, 2035
    y = el.mod_exp(g, x, p)
    a = el.mod_exp(g, k, p)
    b = (el.mod_exp(y, k, p) * m) % p
    inv = el.mod_inverse_fermat(a, x, p)
    m2 = (b * inv) % p

    st.markdown("**(a) Pembangkitan kunci oleh Alice** dengan p = 2357, g = 2, x = 1751")
    st.latex(rf"y = 2^{{1751}} \bmod 2357 = {y}")
    st.markdown(f"Kunci publik: (y = {y}, g = {g}, p = {p}). Kunci privat: (x = {x}, p = {p}).")

    st.markdown("**(b) Enkripsi oleh Bob** dengan pesan m = 2035 dan bilangan acak k = 1520")
    st.latex(rf"a = 2^{{1520}} \bmod 2357 = {a}")
    st.latex(rf"b = {y}^{{1520}} \cdot 2035 \bmod 2357 = {b}")
    st.markdown(f"Cipherteks yang dikirim ke Alice: **({a}, {b})**.")

    st.markdown("**(c) Dekripsi oleh Alice**")
    st.latex(rf"a^{{p-1-x}} = {a}^{{605}} \bmod 2357 = {inv}")
    st.latex(rf"m = {b} \cdot {inv} \bmod 2357 = {m2}")
    if m2 == m:
        st.success(f"Alice memperoleh kembali plainteks m = {m2}, sama dengan pesan Bob.")

    st.markdown("Untuk mencoba sendiri: pada halaman Pembangkitan Kunci pilih *Input manual* (nilai awal sudah "
                "terisi), lalu pada halaman Enkripsi pilih *Angka* dan k *Manual*.")
    go_button("Buka Pembangkitan Kunci", NAV_KEYGEN, "about_next")


def _tab_notes() -> None:
    st.subheader("Catatan penting")
    st.markdown(
        "- **Pakai k baru tiap blok.** Bila k yang sama dipakai dua kali, pihak penyadap bisa "
        "menghubungkan kedua plainteks: $b_1 / b_2 = m_1 / m_2$.\n"
        "- **Pilih g sebagai akar primitif.** Jika tidak, hanya sebagian nilai yang dapat dicapai oleh gˣ mod p.\n"
        "- **Ukuran p.** Contoh kuliah memakai p = 2357 agar mudah dihitung tangan. Praktik nyata "
        "memakai p minimal 2048 bit.\n"
        "- **ElGamal murni dapat dimodifikasi.** Mengalikan b dengan c menghasilkan cipherteks yang "
        "terdekripsi menjadi m · c. Sistem nyata menambahkan padding atau mekanisme otentikasi.\n"
        "- **Aplikasi ini untuk belajar.** Jangan dipakai untuk melindungi data sungguhan.")
    st.caption("Sumber materi: Rinaldi Munir, *Algoritma Elgamal*, bahan kuliah IF4020 Kriptografi, "
               "Program Studi Informatika, STEI ITB.")


def render() -> None:
    st.title("Tentang algoritma ElGamal")
    st.write("Sistem kriptografi kunci publik berbasis logaritma diskrit. Halaman ini merangkum teori, "
             "rumus, dan satu contoh lengkap.")
    t1, t2, t3, t4 = st.tabs(["Sejarah dan dasar", "Rumus", "Contoh kasus", "Catatan"])
    with t1:
        _tab_overview()
    with t2:
        _tab_formulas()
    with t3:
        _tab_example()
    with t4:
        _tab_notes()
