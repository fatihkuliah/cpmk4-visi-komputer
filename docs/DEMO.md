# Video dan live demo

## Video maksimal 8 menit

Wajah dan suara Muhammad Fatih Al Fawwaz harus tampil. Gunakan screen recording dengan webcam kecil dan rekam urutan foto + trimap → perintah → proses → file hasil.

| Waktu | Yang ditampilkan dan dijelaskan |
| --- | --- |
| 0:00–0:35 | Identitas, NRP 5054241007, Track M, Laplacian pyramid, closed-form matting. |
| 0:35–1:25 | Foto asli, frame NRP, EXIF, dua jenis tantangan, dan cara mengambil foto acuan. |
| 1:25–2:40 | Jalankan `python run_all.py demo foto.jpg trimap.png --background latar.jpg --levels 4`. Buka alpha matte, grid, dan zoom. |
| 2:40–4:30 | Buka `pyramid_blend` di `matting/methods.py`. Jelaskan setiap langkah dan tunjukkan direkonstruksinya detail dari kasar ke halus. |
| 4:30–5:45 | Ulangi dengan `--levels 6 --out output/demo_6`. Prediksi dampaknya pada halo, tunjukkan hasil aktual dan beri alasan jika berbeda. |
| 5:45–7:20 | Laporkan metrik personal, satu contoh kasus gagal, dan hasil ablation. Hubungkan kesimpulan dengan hipotesis. |
| 7:20–7:50 | Sebut penggunaan AI dan satu perbaikan yang bisa dibuktikan, izin foto, dan lokasi README. |

## Penjelasan fungsi inti

- Guard di awal `pyramid_blend` memastikan level valid terhadap ukuran input.
- `laplacian_pyramid` membentuk dua daftar band. Setiap band menyimpan detail yang hilang setelah `pyrDown` dan `pyrUp`. Elemen terakhir menyimpan versi low-pass.
- `gaussian_pyramid(alpha, levels)` menghasilkan mask yang lebih halus pada skala kasar. `[..., None]` menambah dimensi kanal agar bobot 2D dapat dikalikan dengan RGB.
- Pada setiap level, campur `weight * fg + (1 - weight) * bg`. Tepi halus dan transisi warna frekuensi rendah tercampur pada skalanya masing-masing.
- Mulai dari residual dan tambahkan band detail setelah setiap `pyrUp`. `dstsize` menyamakan ukuran dengan level tujuan termasuk input berdimensi ganjil. Klip RGB setelah seluruh level direkonstruksi.

## Latihan tanya jawab

| Pertanyaan | Pokok jawaban |
| --- | --- |
| Mengapa harus ada tiga wilayah trimap? | FG dan BG pasti menjadi kendala. Wilayah unknown adalah piksel yang α-nya diperkirakan dari hubungan warna lokal. |
| Apa yang terjadi bila pita unknown menelan seluruh objek kecil? | Inti FG bisa hilang akibat erosi. Kecilkan radius atau beri label FG secara manual. Periksa juga bahwa area unknown masih melewati tepi yang dicari. |
| Mengapa ukur statistik Lab pada cincin BG? | Latar dekat objek relevan untuk transisi visual. Cincin bertekstur kuat atau berpencahayaan campur dapat menarik statistik menjauh dari tampilan alami objek. |
| Mengapa level 1 berbeda dari baseline? | Level 1 mencampur dengan alpha tanpa Gaussian feather eksplisit. Baseline melembutkan alpha terlebih dahulu. |
| Mengapa PSNR bisa kalah padahal gambar dipilih responden? | Pergeseran kecil, bayangan, dan exposure mengubah galat piksel. Preferensi realisme juga dipengaruhi bentuk tepi, warna, dan persepsi manusia. |
| Apa yang perlu dicari saat zoom? | Halo, hilangnya bulu/daun, kebocoran warna sumber, atau objek terlihat melayang akibat bayangan yang tidak ikut dipindahkan. |

Alokasi demo langsung sekitar 4 menit untuk input baru dan satu perubahan parameter, lalu 6 menit untuk tanya jawab. Siapkan terminal repo, venv aktif, dan file contoh untuk pemanasan sebelum dosen memberi input baru.
