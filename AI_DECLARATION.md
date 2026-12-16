# Deklarasi penggunaan AI

Muhammad Fatih Al Fawwaz · 5054241007

| Kolom | Isi |
| --- | --- |
| Alat | OpenAI Codex (GPT‑6) |
| Tujuan | membantu saya untuk memahami ketentuan tugas, menyiapkan repositori, dan menulis kode |
| Prompt utama (parafrasa) | “Gunakan dokumen tugas Visi Komputer untuk menentukan metode yang sesuai dengan penugasan NRP. Siapkan repositori, README, dan coba jelasin agar aku paham.” |
| Bagian dari AI | Kode awal di `run_all.py`, `prepare.py`, dan `matting/`, rancangan data di `data/dataset.json`, serta draf dokumentasi. |
| Yang diubah dan alasannya | Pengaturan folder keluaran demo di `run_all.py` diperbaiki agar opsi `--out` berlaku di kedua posisi argumen. |

**Contoh kesalahan AI.** Versi awal mengabaikan folder yang diminta jika `--out` ditulis sebelum subperintah `demo`. Uji argumen CLI menemukan bahwa folder bawaan selalu menimpa pilihan tersebut. Nilai bawaan dipindahkan ke tahap setelah parsing, lalu kedua posisi `--out` diuji ulang.
