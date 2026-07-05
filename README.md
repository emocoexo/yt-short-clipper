# YT Short Clipper — Open Source Edition

Aplikasi Python open-source untuk memotong video YouTube publik menjadi
klip vertikal (Shorts) menggunakan AI untuk mendeteksi bagian menarik.

Fungsinya sama seperti file yang tadi kamu punya, tapi:
- Kodenya bisa dibaca sepenuhnya (tidak ada exe misterius)
- Cookies dan API key kamu HANYA dikirim ke YouTube (untuk auth download)
  dan ke endpoint AI yang kamu tentukan sendiri (untuk analisis transcript)

## Cara 1: Jalankan langsung dengan Python (paling gampang, tanpa exe)

Butuh: Python 3.10+ dan [ffmpeg](https://ffmpeg.org/download.html) (taruh
`ffmpeg.exe` di folder `ffmpeg/` di sebelah `app.py`, atau pastikan sudah
ada di PATH).

```bash
pip install -r requirements.txt
python app.py
```

Jendela aplikasi akan terbuka. Isi URL YouTube, (opsional) cookies.txt,
API key AI kamu, lalu klik "Process Video".

## Cara 2: Dapatkan file .exe lewat GitHub Actions (otomatis, gratis)

Karena membuat .exe Windows perlu compiler Windows, cara paling praktis
tanpa perlu komputer Windows sendiri adalah lewat GitHub Actions
(server Windows gratis milik GitHub):

1. Buat repository baru di GitHub (bisa private), lalu upload semua isi
   folder ini ke repo tersebut.
2. Push ke branch `main` — workflow di `.github/workflows/build-exe.yml`
   akan otomatis jalan.
3. Buka tab **Actions** di repo kamu, tunggu sampai selesai (~3-5 menit).
4. Di halaman run yang selesai, scroll ke bagian **Artifacts** →
   download `yt-short-clipper-windows.zip`.
5. Extract zip itu — isinya `yt-short-clipper.exe` + folder `ffmpeg/`.
   Taruh keduanya di folder yang sama, lalu double-click exe-nya.

Kamu juga bisa trigger build manual kapan saja lewat tombol
**"Run workflow"** di tab Actions, tanpa perlu push kode baru.

## Cara mendapatkan cookies.txt (opsional, hanya untuk video yang butuh login)

1. Login YouTube di browser.
2. Install extension "Get cookies.txt LOCALLY".
3. Export cookies dari youtube.com, simpan sebagai `cookies.txt`.
4. Pilih file itu di aplikasi lewat tombol "Browse".

⚠️ Cookies ini setara sesi login akun kamu — jangan bagikan file cookies.txt
ke siapapun atau upload ke aplikasi/tool yang tidak kamu percaya.

## Struktur proyek

```
app.py                          # GUI utama (Tkinter)
utils/downloader.py             # Download video via yt-dlp
utils/transcript.py             # Parsing subtitle .vtt
utils/highlighter.py            # Panggil AI untuk cari highlight
utils/clipper.py                # Potong video dengan ffmpeg
requirements.txt
.github/workflows/build-exe.yml # Build otomatis jadi .exe
```

## Catatan legalitas

Tool ini mendownload video YouTube publik untuk keperluan pengeditan
pribadi. Mengunduh/mendistribusikan ulang video milik orang lain tanpa
izin dapat melanggar Terms of Service YouTube dan hak cipta pembuat
konten — pastikan kamu punya izin atau hanya menggunakan untuk video
yang kamu punya haknya (video sendiri, lisensi CC, dsb).
