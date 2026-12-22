# Naskah presentasi CPMK 4

Muhammad Fatih Al Fawwaz · NRP 5054241007 · EA234503 Visi Komputer

Naskah mengikuti susunan 14 slide dari soal. Deck jadi: [Presentasi_CPMK4_5054241007.pptx](Presentasi_CPMK4_5054241007.pptx) dan PDF-nya, memakai template TC. Angka di slide berasal dari `output/experiment/` hasil `run_all.py --votes data/votes.csv`.

| Slide dan layout wajib | Isi slide dan bahan |
| --- | --- |
| 1 · Judul Presentasi | **Matting dan Compositing Objek pada Foto Personal**. Subjudul *Track M — Matting & Compositing*. Tulis nama, NRP, dan mata kuliah. |
| 2 · Judul dan Konten | **Penugasan dari tiga digit NRP**. Tampilkan `007`, D1 = 7 → Track M, D2 = 0 → Laplacian pyramid sendiri, D3 = 0 → closed-form + trimap manual. |
| 3 · Gambar dan Konten | **Data personal dan bukti pengambilan**. Sisipkan `data_personal.png`. Tandai dua foto bertepi halus, dua pasangan cahaya berbeda, dan pasangan latar kosong dengan acuan nyata. |
| 4 · Judul dan Konten | **Hipotesis sebelum eksperimen**. Ringkas H1–H4 dari `HIPOTESIS.md`. Tampilkan tanggal 16 Desember 2026 dan commit `8a3cd5d`. |
| 5 · Judul dan Konten / Gambar | **Dari trimap ke alpha**. Tampilkan I = αF + (1 − α)B, kendala trimap 0/128/255 dan asumsi warna lokal. Tunjukkan gambar sumber, trimap, dan matte. |
| 6 · Judul dan Konten / Gambar | **Dua blending dengan dan tanpa harmonisasi**. Tampilkan alur alpha → penempatan → feather atau band Laplacian → komposit. Tunjukkan persamaan transfer mean/std per kanal Lab dan region FG/BG. |
| 7 · Perbandingan | **Galat matte dan kedekatan pada foto acuan**. Tabel SAD/MSE dua crop, PSNR/SSIM/LPIPS empat varian, ringkas Δ mean/std Lab sebelum/sesudah dari CSV. Sebut jumlah acuan. |
| 8 · Gambar | **Tepi objek dan pilihan realisme**. Tampilkan satu grid utuh, satu atau dua zoom, dan suara dari ≥5 responden. Cantumkan jumlah suara per metode dan kasus. |
| 9 · Judul dan Konten | **Pengaruh jumlah level piramida**. Tampilkan `ablation.png`, empat level, dan beberapa crop dari `ablation_zoom.png`. Jelaskan perubahan transisi serta trade-off berdasarkan pengukuran. |
| 10 · Perbandingan Tekstual | **Hipotesis dibanding hasil**. H1 Δ Lab, H2 seam vs detail, H3 skor ablation, H4 galat alpha dua crop. Isi status tiap hipotesis dan berikan alasan dari angka serta visual. |
| 11 · Gambar dan Konten | **Dua kegagalan pada tepi**. Masukkan dua gejala yang benar-benar terlihat: contoh kandidat halo pyramid dan alpha daun/bulu hilang. Tunjukkan citra asli, komposit, zoom, penyebab, dan usulan perbaikan untuk tiap kasus. |
| 12 · Gambar dan Konten | **Satu kegagalan pencahayaan atau warna**. Cari bukti pergeseran warna atau bayangan kontak hilang. Jika hasil berbeda, gunakan kasus lain yang benar-benar tampak. Pakai urutan bukti, teori, perbaikan. |
| 13 · Judul dan Konten | **Deklarasi penggunaan AI**. Ringkas alat, prompt, kontribusi, kesalahan yang dapat direproduksi, dan perbaikan dari `AI_DECLARATION.md`. |
| 14 · Penutup | **Kesimpulan, etika, dan referensi**. Nyatakan hasil dengan batasannya, status izin foto, dan perlakuan EXIF. Cantumkan Levin dkk., Burt dan Adelson, Reinhard dkk., serta Zhang dkk. menggunakan tautan README. |

## Format pembahasan kasus gagal

Gunakan tiga kasus teramati. Untuk setiap kasus, catat ID sumber dan target, metode, parameter, gambar utuh, koordinat zoom, gejala, dugaan mekanisme, dan perubahan yang bisa diuji. Contoh gejala di naskah adalah panduan inspeksi. Tambahkan catatan jika sebuah gejala dipengaruhi kesalahan geometri acuan atau ketidakpastian anotasi.
