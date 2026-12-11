# Algoritma ElGamal

Aplikasi web edukatif untuk algoritma kriptografi ElGamal (Streamlit).

## Menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Struktur
- `app.py` - entry point, navigasi sidebar, memuat `style.css`
- `content/elgamal.py` - logika inti (eksponensiasi modular, Miller-Rabin, blok teks, enkripsi/dekripsi)
- `content/keygen.py`, `encrypt.py`, `decrypt.py`, `about.py` - halaman web
- `content/ui.py` - komponen tampilan bersama
- `assets/elgamal_flow.svg` - diagram alur; `assets/background.jpg` - gambar latar
- `.streamlit/config.toml` - tema

Aplikasi ini untuk belajar, bukan untuk melindungi data sungguhan.
