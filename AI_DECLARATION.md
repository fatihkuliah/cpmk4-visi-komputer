# Deklarasi penggunaan AI

Muhammad Fatih Al Fawwaz · 5054241007

| Kolom | Isi |
| --- | --- |
| Alat | OpenAI Codex (GPT‑6) |
| Tujuan | Memahami isi tugas dan urutan pengerjaannya, lalu menyiapkan repo, kode, dan pengujian awal. |
| Prompt utama (parafrasa) | “Baca soal CPMK 4 Visi Komputer dan jelaskan tugas ini langkah demi langkah untuk NRP yang berakhiran 007. Tunjukkan bagaimana ketiga digit itu menentukan track dan metode wajib. Jelaskan fungsi setiap metode, foto apa yang perlu saya ambil, apa yang harus saya bandingkan, dan apa saja yang harus dikumpulkan.” |
| Bagian dari AI | Kode awal di `run_all.py`, `prepare.py`, dan `matting/`, rancangan data di `data/dataset.json`, serta draf dokumentasi. |
| Yang diubah dan alasannya | Pengaturan folder keluaran demo di `run_all.py` diperbaiki agar opsi `--out` berlaku di kedua posisi argumen. |

**Contoh kesalahan AI.** Versi awal mengabaikan folder yang diminta jika `--out` ditulis sebelum subperintah `demo`. Uji argumen CLI menemukan bahwa folder bawaan selalu menimpa pilihan tersebut. Nilai bawaan dipindahkan ke tahap setelah parsing, lalu kedua posisi `--out` diuji ulang.
