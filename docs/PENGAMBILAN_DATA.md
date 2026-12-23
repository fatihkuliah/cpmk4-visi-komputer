# Pengambilan data dan anotasi

## Daftar foto (dipotret 21 Desember 2026)

Foto 01–10 diambil dengan HP 2209116AG pada 21 Desember 2026 pukul 14.41–15.00 WIB, dalam ruangan dan di area rumah. Foto 11–12 diambil 23 Desember 2026 pukul 08.16–08.23 untuk memenuhi syarat pasangan dengan perbedaan pencahayaan nyata (L rata-rata 64 vs 28). Metadata GPS kedua foto dihapus tanpa mengubah piksel; EXIF lain tetap. Tidak ada orang yang tampak kecuali tangan pemotret di beberapa frame NRP. Nama asli dari kamera tercatat di [data/DAFTAR_FOTO.csv](../data/DAFTAR_FOTO.csv). Dataset 16 Desember diarsipkan di `data/lama/` karena belum memiliki latar kosong untuk pasangan beracuan.

| No. | Foto utama | Isi | Peran |
| --- | --- | --- | --- |
| 01 | `01_unta.jpg` | Boneka unta berbulu pendek di meja putih | Sumber tepi halus |
| 02 | `02_burung.jpg` | Boneka burung merah berbulu panjang di meja putih | Sumber tepi halus, bulu putih bawah mirip warna meja |
| 03 | `03_rubik.jpg` | Kubus rubik | Sumber tepi tegas, objek kecil |
| 04 | `04_tumbler.jpg` | Tumbler di meja putih | Sumber pasangan beracuan |
| 05 | `05_latar_roster.jpg` | Dinding roster dan lantai marmer | Latar target |
| 06 | `06_acuan_tumbler_meja.jpg` | Tumbler yang sama di meja kayu | Acuan foto nyata, kamera sama dengan 07 |
| 07 | `07_latar_meja_kosong.jpg` | Meja kayu kosong | Latar target pasangan beracuan |
| 08 | `08_latar_sofa_kulit.jpg` | Sofa kulit hitam | Latar target |
| 09 | `09_mahkota_bulu.jpg` | Mahkota hias berbulu di sofa hitam | Sumber tepi sangat halus, latar sumber ramai |
| 10 | `10_latar_sofa_abu.jpg` | Sofa kain abu | Latar target |
| 11 | `11_latar_semen_terang.jpg` | Sudut dinding semen, terang (23 Des 08.16) | Pembanding kondisi terang di lokasi yang sama |
| 12 | `12_latar_semen_gelap.jpg` | Sudut dinding semen yang sama, lampu mati (23 Des 08.23) | Latar target beda cahaya nyata untuk unta dan rubik |

Setiap foto memiliki frame `NN_nama_nrp.jpg` dengan tulisan 5054241007 dan tanggal pemotretan (21 12 26 untuk foto 01–10, 23 12 26 untuk foto 11–12). Foto 06 dan 07 diambil berurutan dari posisi kamera yang sama; selisih piksel latar keduanya hampir nol.

1. Potret sendiri di kampus ITS atau lingkungan pribadi. Sebelum memindahkan kamera/objek dari lokasi, ambil frame pendamping dengan kertas bertuliskan **5054241007** dan tanggal pemotretan. Gunakan selembar kertas yang sama dan ganti tanggal bila sesi berbeda.
2. Salin berkas asli lewat kabel, kartu memori atau unduhan kualitas asli. Simpan di `data/raw/`. Jika kamera menghasilkan HEIC, lebih mudah setel JPG sebelum mulai. Pertahankan EXIF dan format berkas asli. Buat turunan PNG di `output/`.
3. Pilih sudut tanpa orang jika memungkinkan. Jika ada orang yang dikenali, minta izin atas penggunaan dan akses repo, lalu catat izin secara ringkas di README. Gunakan repo privat jika lokasi, EXIF, atau identitas pihak lain perlu dibatasi. Periksa metadata lokasi sebelum memberikan akses.
4. Untuk foto 09–10, ambil dua gambar berurutan dengan tripod atau penyangga. Kunci exposure, white balance, fokus, dan panjang fokus jika kamera mendukung. Tandai titik tumpu dan skala produk. Ambil frame NRP sesudah masing-masing foto, dengan kertas keluar lagi untuk foto utama berikutnya.
5. Setelah mendapat foto, cek fixture kasus di manifest. Ubah `zoom`, `placement`, koordinat `alpha_gt.xy`, jenis ekstensi, dan label kondisi sesuai citra. Posisi default berada di tengah dan hanya untuk pemeriksaan awal. Sejajarkan pasangan beracuan berdasarkan titik tumpu dan ukuran objek sebelum mengukur. Catat penyelarasan dan perbedaan pose/cahaya yang tersisa.

## Trimap dan alpha acuan

1. Jalankan `python prepare.py preview data/raw/01_unta.jpg output/unta_kerja.png`. Ukuran dan orientasinya mengikuti pipeline. Pertahankan ukuran tersebut saat mengedit di GIMP/Krita.
2. Untuk trimap, gunakan grayscale putih (255) pada inti FG, hitam (0) pada BG pasti, dan abu (128) untuk tepi campuran, bulu, daun tipis serta celah yang meragukan. Gunakan pensil tanpa antialias untuk trimap. Jika mulai dari siluet biner manual, buat pita awal dengan `prepare.py trimap`, lalu cek dan koreksi area ketiga kelas sebelum ekspor PNG.
3. Pilih dua crop kerja 200 × 200 yang masing-masing melewati wilayah unknown. Ekspor crop sumber dengan `python prepare.py crop data/raw/01_unta.jpg output/unta_crop.png --xy 100 100` setelah menentukan koordinat tepi yang sesuai. Koordinat contoh di manifest sementara.
4. Di layer terpisah, lukis alpha grayscale 200 × 200 secara teliti sambil melihat foto pada pembesaran tinggi. Hitam untuk BG, putih untuk FG opak, nilai antara untuk piksel campuran. Beberapa pendekatan manual yang bisa dipakai ialah jalur subpiksel dengan antialias dan kuas abu tipis untuk helai semitransparan. Simpan file yang disebut di `alpha_gt.file`. Kerjakan sebelum membuka matte prediksi, lalu catat cara dan ketidakpastian anotasi.
5. Catat loncatan intensitas, bagian semi-transparan, lubang, dan hubungan tepi dengan bayangan di logbook. Uji lebih dari satu zoom bila ada halo di luar crop utama.

## Penilaian buta

1. Jalankan eksperimen. Bagikan folder `output/experiment/survey/` kepada setidaknya lima orang. Folder memuat halaman `index.html` dan PNG A–D. Simpan `survey_key.csv` untuk rekap setelah tanggapan diterima.
2. Gunakan satu ID anonim untuk setiap responden. Minta pilihan A–D per set. Salin jawabannya ke `data/votes.csv` memakai header `data/votes.template.csv`. Urutan metode diacak per set dengan seed tetap dan sama bagi semua responden.
3. Jalankan `python run_all.py --votes data/votes.csv`. Laporkan jumlah responden, tabel suara per kasus, total suara, dan alasan pilihan yang diberi responden secara sukarela. Hindari menggeneralisasi dari sampel kecil.
