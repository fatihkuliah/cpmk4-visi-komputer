# Logbook CPMK 4

Muhammad Fatih Al Fawwaz · 5054241007

| Tanggal (WIB) | Yang dicoba | Hasil dan keputusan |
| --- | --- | --- |
| 16 Desember 2026 | Membaca tugas dan menghitung NRP `007`. Menulis hipotesis awal. | Track M, Laplacian pyramid blending, closed-form matting. Hipotesis dicatat di commit `8a3cd5d` sebelum uji teknis. |
| 16 Desember 2026 | Menyiapkan repo lokal, lingkungan Python 3.12 CPU, dan rencana 10 foto serta frame NRP. | Lima kasus komposit direncanakan. Gunakan foto 09–10 untuk acuan komposit dan foto 01–02 untuk crop alpha. |
| 16 Desember 2026 | Menguji demo mask biner serta eksperimen pada lima kasus sintetis, dengan ukuran citra 321 × 241. | Matte, empat komposit, metrik nyata dari input uji, zoom, grafik empat level, dan halaman pemilihan gambar berhasil dihasilkan. Pengujian ini dipakai untuk memeriksa kode. |
| 16 Desember 2026 | Memeriksa parsing direktori keluaran demo. | Opsi `--out` sebelum subperintah semula tertimpa default. Perilaku kedua posisi opsi diperbaiki dan diuji ulang. |
| 21 Desember 2026 | Memeriksa dataset 16 Desember: EXIF dan frame NRP lengkap, tetapi tidak ada latar kosong untuk pasangan beracuan dan trimap GrabCut memotong bagian objek. | Dataset diarsipkan ke `data/lama/`. Pemotretan ulang direncanakan dengan pasangan latar kosong dan acuan dari kamera diam. |
| 21 Desember 2026, 14.41–15.00 WIB | Memotret ulang 10 foto + 10 frame NRP di rumah: unta, burung, rubik, tumbler, mahkota bulu, serta latar roster, meja kayu, sofa kulit, dan sofa abu. | Foto 06 (tumbler di meja) dan 07 (meja kosong) diambil dari posisi kamera yang sama; selisih latar hampir nol. Semua dalam ruangan, sehingga perbedaan cahaya antarpasangan ringan. |
| 21 Desember 2026 | Membuat trimap dengan GrabCut ditambah poligon latar manual (celah leher unta, rongga mahkota, dinding samping tumbler), pita unknown 4–12 px. Menyejajarkan tumbler ke foto acuan dari lebar dan tinggi badan (skala 1,172 vs 1,173). | Pratinjau komposit: harmonisasi Lab menarik warna objek mendekati abu latar (unta, burung, rubik). Bulu putih burung di meja putih dan pantulan tumbler di meja acuan menjadi calon kasus gagal. |
| 21–22 Desember 2026, 19.57–10.14 WIB | Survei buta lewat Google Form: 15 responden, 5 set A–D. Jawaban dianonimkan menjadi R1–R15 di `data/votes.csv`. | Feather 53, pyramid 20, feather + Lab 2, pyramid + Lab 0 dari 75 suara; feather menang di semua set. Pilihan responden sejalan dengan LPIPS dan menolak H2. |
| 22 Desember 2026 | Membuat dua anotasi alpha 200 × 200 (unta, burung) di Photopea: Magic Wand pada latar, Select Inverse, Refine Edge pada ujung bulu, lalu ekspor PNG transparan; kanal alpha disimpan sebagai `data/annotations/*_alpha.png`. Menjalankan ulang `run_all.py` lengkap. | Anotasi cocok 100% dengan area pasti-FG/BG trimap. MSE unknown unta 0,0043, burung 0,0070; burung lebih kontras (ΔE 72 vs 40) tetapi galat lebih besar, sehingga H4 tidak terdukung. Galat terkumpul di ujung bulu panjang. |

Entri berikutnya mencatat tanggal kegiatan aktual, lokasi umum pengambilan foto, setelan kamera, pemeriksaan frame NRP dan EXIF, revisi trimap, serta keputusan berdasarkan hasil. Tambahkan progres nyata minggu berikutnya sesuai soal. Catat minimal tiga kasus gagal dengan tautan gambar dan zoom sebelum mengisi slide hasil.
