# ElGamal-Cryptography (desktop Windows)

## Struktur
    app.py            jendela PyWebView, bridge JS<->Python, --selftest
    elgamal.py        logika inti (murni Python)
    build.bat         membuat dist\ElGamal-Cryptography.exe
    requirements.txt
    .github/workflows/build.yml   alternatif build di GitHub Actions
    assets/           icon.ico, icon.png, gambar, foto, elgamal_flow.svg
    assets/web/       index.html, app.js, style.css, base.css, katex/, fonts/

## Membuat .exe
Butuh Windows 10/11 64-bit, Python 3.12 (dari python.org, dengan launcher `py`), dan internet saat build saja.
Klik dua kali `build.bat`. Komputer pemakai tidak perlu Python atau browser, tetapi perlu
**Microsoft Edge WebView2 Runtime** (bawaan Windows 11, umumnya sudah ada di Windows 10).
Di komputer tanpa runtime itu, pasang dulu lewat Evergreen Standalone Installer dari Microsoft (bisa offline).

Tanpa memasang Python: unggah isi folder ini ke repo GitHub, buka tab Actions, jalankan `build-exe`, unduh artifact-nya.

## Verifikasi .exe
1. `dist\selftest.log` berisi `OK: kripto, modul GUI, dan aset lengkap` (dibuat otomatis oleh build.bat).
2. Salin .exe ke komputer tanpa Python, matikan internet, lalu buka.
3. Tab Contoh kasus menampilkan cipherteks (1430, 697); rumus, foto, dan diagram tampil.
4. Bangkitkan kunci 256 bit, enkripsi teks, Lanjut ke Dekripsi, pilih Teks: hasil sama dengan pesan awal.
5. Simpan kunci JSON dan cipherteks .txt, lalu muat kembali JSON-nya.
6. Cek ikon .exe di Explorer dan keenam foto di Detail Anggota.

Jika SmartScreen memperingatkan (exe tidak bertanda tangan): More info > Run anyway.
