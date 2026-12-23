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

| Kolom | Isi |
| --- | --- |
| Alat | Claude Code (Opus 5.5) |
| Tujuan | asisten untuk mengecek data, menyiapkan draf trimap, merapikan notebook, slide, dan web UI demo, serta menjelaskan konsep agar saya paham |
| Prompt utama (parafrasa) | “Cek kelengkapan tugas terhadap PDF, bantu siapkan bagian yang kurang, dan jelaskan supaya aku paham.” |
| Bagian dari AI | Draf trimap di `data/annotations/*_trimap.png`, susunan `Matting.ipynb`, `app.py`, dan draf teks slide. |
| Yang dikerjakan sendiri | Pemotretan dan frame NRP, pemeriksaan trimap, anotasi alpha manual di Photopea, survei responden, keputusan analisis, dan pengecekan semua hasil. |

**Contoh kesalahan AI.** Trimap GrabCut pertama memasukkan celah dinding di leher unta dan memotong kepala. Saya temukan saat memeriksa overlay trimap pada foto, lalu diperbaiki dengan poligon latar dan kotak baru. Web UI juga sempat gagal saat drag & drop karena mask tersimpan sebagai WebP lossy; saya temukan dari error di terminal, lalu diganti ke PNG dan diuji ulang.
