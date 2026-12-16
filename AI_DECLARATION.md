# Deklarasi penggunaan AI

Muhammad Fatih Al Fawwaz · 5054241007

| Kolom | Isi |
| --- | --- |
| Alat | OpenAI Codex berbasis GPT‑6. Nomor build antarmuka tidak tersedia. |
| Tujuan | Membaca spesifikasi, menghitung penugasan NRP, merancang eksperimen, menyiapkan repo, mengimplementasikan pipeline, dan menguji fungsi menggunakan gambar sintetis. |
| Prompt utama | “Coba pelajari ini dong … namaku Muhammad Fatih Al Fawwaz NRP 5054241007, kerjakan semua yang bisa dikerjakan dulu, termasuk setup repo, readme Dll lengkap ini.” |
| Bagian dari AI | Repo awal: semua kode di `run_all.py`, `prepare.py` dan `matting/*.py`, manifest rencana `data/dataset.json`, dokumentasi README dan `docs/`, serta draf hipotesis, logbook, dan deklarasi ini. |
| Yang diubah dan alasannya | Selama pengujian, Codex memperbaiki prioritas argumen `--out` pada demo agar hasil masuk ke direktori yang diminta. Koordinat, anotasi, foto, izin, hasil, serta penjelasan yang direvisi oleh mahasiswa perlu dicatat di sini setelah sesi kerja berikutnya. |

## Contoh kesalahan AI dan perbaikannya

Versi awal CLI memberi parser utama dan subparser `demo` opsi `--out`. Subparser selalu menetapkan default-nya. Dalam uji dengan `python run_all.py --out hasil_khusus demo foto.jpg trimap.png`, argumen demo yang diterima berisi direktori default `output/demo`, sehingga folder yang diminta pengguna terabaikan. Hal ini terdeteksi dengan mengganti fungsi demo sementara dalam uji dan membandingkan argumen yang diterima dengan argumen yang diberikan.

Perbaikannya ada di `main()` pada `run_all.py`. Default subparser dihilangkan dengan `argparse.SUPPRESS`, lalu folder default dipilih jika belum ada nilai dari baris perintah. Uji memeriksa kedua posisi argumen dan perilaku tanpa `--out`.

## Data dan hasil

Citra sintetis dipakai sementara untuk memeriksa jalannya kode, ekspor, metrik, dan rekap suara. Data personal, anotasi alpha acuan, izin foto, tanggapan responden, hasil eksperimen, dan rekaman video harus berasal dari kegiatan yang benar-benar dilakukan.
