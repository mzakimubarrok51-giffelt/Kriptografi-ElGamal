"""team.py - halaman Detail Anggota (dibuka dari kotak 'Kriptografi - Tugas 2' di sidebar)."""
from __future__ import annotations

import base64
import io
from html import escape
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

TEAM_DIR = Path(__file__).resolve().parent.parent / "assets" 
COURSE = "Kriptografi - Tugas 2"
GROUP = "Kelompok 5"

# ---------------------------------------------------------------------------
# DATA ANGGOTA - ubah di sini.
#   photo     : nama file TANPA ekstensi di assets/team/ (jpg, jpeg, png, atau webp)
#   instagram / linkedin / github : isi URL lengkap (https://...) agar ikonnya muncul; kosongkan bila tidak ada
# ---------------------------------------------------------------------------
MEMBERS = [
    {"name": "M. Zaki Mubarrok", "nrp": "5002231051", "photo": "zaki",
     "instagram": "", "linkedin": "", "github": ""},
    {"name": "Tisha Anargya Megandana", "nrp": "5002231079", "photo": "gya",
     "instagram": "", "linkedin": "", "github": ""},
    {"name": "Jaya Perkasa", "nrp": "5002231086", "photo": "yasa",
     "instagram": "", "linkedin": "", "github": ""},
    {"name": "M. Rangga Arisandy", "nrp": "5002231105", "photo": "rangga",
     "instagram": "", "linkedin": "", "github": ""},
    {"name": "M. Zidhan Ikbar H.S", "nrp": "5002231119", "photo": "zidhan",
     "instagram": "", "linkedin": "", "github": ""},
    {"name": "Yohana Ayudyah Pramesti", "nrp": "5002231124", "photo": "yohana",
     "instagram": "", "linkedin": "", "github": ""},
]

_ICONS = {
    "instagram": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#101A8C" '
                  'stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/>'
                  '<circle cx="17.5" cy="6.5" r="1.1" fill="#101A8C" stroke="none"/></svg>'),
    "linkedin": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#101A8C" d="M20.447 '
                 '20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414'
                 'v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-'
                 '2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-'
                 '2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792'
                 ' 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>'),
    "github": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#101A8C" d="M12 .297c-6.63 0-12'
               ' 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-'
               '4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 '
               '1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466'
               '-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 '
               '3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 '
               '1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315'
               '.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>'),
}
_LABELS = {"instagram": "Instagram", "linkedin": "LinkedIn", "github": "GitHub"}


def _icon_uri(kind: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(_ICONS[kind].encode()).decode()


def _find_photo(stem: str) -> Path | None:
    for ext in (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG", ".WEBP"):
        p = TEAM_DIR / f"{stem}{ext}"
        if p.exists():
            return p
    return None


@st.cache_data(show_spinner=False)
def _photo_uri(path: str, mtime: float) -> str:
    """Foto dipotong persegi dan diperkecil (400 px) agar halaman tetap ringan."""
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    img = ImageOps.fit(img, (400, 400), Image.LANCZOS, centering=(0.5, 0.35))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _initials(name: str) -> str:
    parts = [w for w in name.replace(".", " ").split() if w]
    return "".join(w[0] for w in parts[:2]).upper()


def _card(m: dict) -> str:
    name = escape(m["name"])
    photo = _find_photo(m["photo"])
    if photo:
        img = f'<img class="ph" alt="Foto {name}" src="{_photo_uri(str(photo), photo.stat().st_mtime)}">'
    else:
        img = f'<div class="ph placeholder" role="img" aria-label="Foto {name} belum tersedia">{escape(_initials(m["name"]))}</div>'
    links = ""
    for kind in ("instagram", "linkedin", "github"):
        url = (m.get(kind) or "").strip()
        if url.startswith(("http://", "https://")):
            links += (f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer" '
                      f'aria-label="{_LABELS[kind]} {name}"><img alt="" src="{_icon_uri(kind)}"></a>')
    links_html = f'<div class="links">{links}</div>' if links else ""
    return (f'<article class="member">{img}<div class="info"><h4>{name}</h4>'
            f'<div class="nrp">{escape(m["nrp"])}</div>{links_html}</div></article>')


def render() -> None:
    st.title("Detail Anggota")
    st.write(f"{COURSE}, {GROUP}. Aplikasi ini disusun bersama oleh anggota kelompok berikut.")
    cards = "".join(_card(m) for m in MEMBERS)
    st.markdown(f'<div class="team-grid">{cards}</div>', unsafe_allow_html=True)