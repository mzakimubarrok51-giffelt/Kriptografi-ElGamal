"""app.py - entry point aplikasi web ElGamal (jalankan: streamlit run app.py)."""
import base64
import io
from pathlib import Path

import streamlit as st
from PIL import Image

from content import about, decrypt, encrypt, keygen, team
from content.ui import NAV_ABOUT, NAV_ALL, NAV_DEC, NAV_ENC, NAV_KEYGEN, NAV_TEAM, goto

BASE = Path(__file__).resolve().parent

ICON = BASE / "assets" / "icon.png"
st.set_page_config(page_title="Algoritma ElGamal", page_icon=Image.open(ICON), layout="wide")

def _bg_data_uri(path: Path, landscape: bool) -> str:
    """Muat gambar latar sebagai data URI dengan orientasi yang diminta.

    landscape=True  -> untuk halaman utama (gambar potret diputar 90 derajat)
    landscape=False -> untuk sidebar (orientasi potret/asli; gambar landscape diputar balik)
    Orientasi file sumber tidak berpengaruh, hasilnya selalu sesuai target.
    """
    img = Image.open(path).convert("RGB")
    if (img.height > img.width) == landscape:
        img = img.rotate(90 if landscape else -90, expand=True)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=84)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


@st.cache_resource
def _build_styles(css_mtime: float, bg_mtime: float) -> str:
    """Cache dikunci pada waktu ubah file, sehingga mengganti style.css / background.jpg langsung berlaku."""
    css = (BASE / "style.css").read_text(encoding="utf-8")
    bg = BASE / "assets" / "background.jpg"
    var = ""
    if bg.exists():
        var += f':root {{ --bg-img: url("{_bg_data_uri(bg, True)}"); }}\n'    # halaman utama
        var += f':root {{ --bg-side: url("{_bg_data_uri(bg, False)}"); }}\n'  # sidebar
    return f"<style>\n{var}{css}\n</style>"


def load_styles() -> str:
    css, bg = BASE / "style.css", BASE / "assets" / "background.jpg"
    return _build_styles(css.stat().st_mtime, bg.stat().st_mtime if bg.exists() else 0.0)


st.markdown(load_styles(), unsafe_allow_html=True)

PAGES = {
    NAV_ABOUT: about.render,
    NAV_KEYGEN: keygen.render,
    NAV_ENC: encrypt.render,
    NAV_DEC: decrypt.render,
    NAV_TEAM: team.render,
}

st.session_state.setdefault("nav", NAV_ABOUT)

with st.sidebar:
    st.markdown('<div class="brand">Algoritma ElGamal</div>'
                '<div class="brand-sub">Belajar Kriptografi Kunci Asimetri</div>', unsafe_allow_html=True)
    for i, name in enumerate(NAV_ALL):
        st.button(name, key=f"nav_{i}", on_click=goto, args=(name,),
                  type="primary" if st.session_state["nav"] == name else "secondary")
    st.write("")
    keys = st.session_state.get("keys")
    if keys:
        st.markdown(f'<div class="key-status on">Kunci aktif: p berukuran {keys["p"].bit_length()} bit</div>',
                    unsafe_allow_html=True)
    else:
        st.markdown('<div class="key-status">Belum ada kunci aktif</div>', unsafe_allow_html=True)
        # Kotak identitas tugas = tombol menuju halaman Detail Anggota (tombol transparan menutupi kotak)
    with st.container(key="side_footer"):
        active = " active" if st.session_state["nav"] == NAV_TEAM else ""
        st.markdown(f'<div class="side-footer{active}"><span>Kriptografi - Tugas 2</span><span>Kelompok 5</span></div>',
                    unsafe_allow_html=True)
        st.button("Buka detail anggota", key="team_btn", on_click=goto, args=(NAV_TEAM,))

PAGES[st.session_state["nav"]]()
