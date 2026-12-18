# Template Addon NovarioN

Titik awal paling sederhana untuk membuat addon sumber musik NovarioN
sendiri. Katalognya dibaca dari berkas `tracks.json`; ganti isinya dengan
daftar trek milikmu, jalankan servernya, selesai. Dua trek contoh di
`tracks.json` menunjuk ke rekaman netlabel publik di Internet Archive
supaya template ini langsung bisa dicoba.

Penulis: Novarion Cosmos. Lisensi: MIT (lihat `LICENSE`). Silakan salin,
ubah nama, dan jadikan addonmu sendiri.

## Menjalankan

Butuh Python 3.9 atau lebih baru. Tidak ada dependensi lain.

```bash
python3 server.py
```

Server berjalan di `http://127.0.0.1:8715`. Alamat manifest:
`http://127.0.0.1:8715/manifest.json`.

Pengaturan lewat environment variable:

| Variable | Bawaan | Keterangan |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | Alamat dengar. Isi `0.0.0.0` untuk jaringan rumah. |
| `PORT` | `8715` | Port server. |
| `TRACKS_FILE` | `tracks.json` di folder ini | Berkas katalog yang dibaca. |

## Format tracks.json

Daftar objek, satu per trek:

```json
[
  {
    "id": "id-unik-trek",
    "title": "Judul Lagu",
    "artist": "Nama Artis",
    "format": "flac",
    "duration": 213,
    "url": "https://example.com/lagu.flac"
  }
]
```

- `id`, `title`, dan `url` wajib. `url` harus menunjuk langsung ke berkas
  audio, bukan halaman web dan bukan manifest HLS/DASH (`.m3u8`/`.mpd`).
- `duration` dalam detik; isi sejujurnya, NovarioN memakainya untuk
  memastikan versi lagu yang sama.
- `format` mengikuti berkas aslinya. Jangan menulis `flac` untuk berkas
  MP3: label kualitas di NovarioN ditentukan dari header berkas, jadi
  klaim palsu tidak akan lolos dan hanya membingungkan.

Bila katalogmu berisi berkas lossless, tambahkan opsi kualitas `lossless`
di urutan pertama pada manifest di `server.py` (opsi terbaik ditulis
paling depan).

## Memasang di NovarioN

1. Jalankan server ini di komputer atau server milikmu.
2. Di NovarioN buka Pengaturan, lalu Sumber.
3. Tempel alamat manifest, misalnya
   `http://192.168.1.10:8715/manifest.json` (ganti dengan alamat IP
   komputermu di jaringan rumah), lalu ketuk Tes sambungan.
4. Beberapa addon bisa ditempel sekaligus, pisah koma; dicoba berurutan.

Untuk akses dari luar rumah, pasang di belakang reverse proxy HTTPS milikmu
sendiri. Jangan membuka port ini langsung ke internet tanpa HTTPS.

## Cara kerja

- `GET /manifest.json` — identitas addon dan opsi kualitas.
- `GET /search?q=judul+artis&quality=high` — mencari di `tracks.json`.
  Format lama `GET /search?title=...&artist=...&dur=...` juga didukung dan
  mengembalikan satu hasil `{url, format, duration}`.
- `GET /stream/{id}` — mengembalikan `{url, format}` trek tersebut.

Panduan protokol lengkap ada di repo `novarion-addon-docs`.

## Tes

```bash
python3 test_addon.py
```

Tes menjalankan server, lalu memeriksa manifest, pencarian, dan stream
trek contoh.
