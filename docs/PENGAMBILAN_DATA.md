# Pengambilan data dan anotasi

## Daftar foto yang direncanakan

Ini rencana pemotretan. Nama berkas mengikuti `data/dataset.json`. Sesuaikan nama, ekstensi, dan label kondisi dengan pemotretan yang benar-benar dilakukan.

| No. | Foto utama | Frame pendamping | Yang perlu dicari |
| --- | --- | --- | --- |
| 01 | `01_tanaman.jpg` | `01_nrp.jpg` | Tanaman dengan celah dan daun kecil, cahaya dalam ruang. Cari latar sumber yang sedikit serupa warna daun untuk satu contoh sulit. |
| 02 | `02_boneka.jpg` | `02_nrp.jpg` | Boneka berbulu, cahaya lampu dalam ruang. Sisakan ruang untuk crop tepi bulu dengan latar kontras. |
| 03 | `03_botol.jpg` | `03_nrp.jpg` | Botol opak dengan tepi tegas dan pantulan. |
| 04 | `04_sepatu.jpg` | `04_nrp.jpg` | Sepatu dengan tekstur detail dan bidang yang menapak. |
| 05 | `05_produk.jpg` | `05_nrp.jpg` | Produk kecil opak berwarna, dilihat dari sudut yang akan dipakai di foto 10. Foto di depan latar sumber yang mudah ditrimap. |
| 06 | `06_latar_taman.jpg` | `06_nrp.jpg` | Latar taman ITS di luar ruang, pasangan 01. |
| 07 | `07_latar_teras.jpg` | `07_nrp.jpg` | Teras dengan cahaya alami, pasangan 02. |
| 08 | `08_latar_polos.jpg` | `08_nrp.jpg` | Bidang/meja dengan ruang kosong, pasangan 03 dan 04. |
| 09 | `09_latar_acuan_kosong.jpg` | `09_nrp.jpg` | Adegan target tanpa produk, kamera diam, exposure/WB/fokus tetap. |
| 10 | `10_acuan_produk.jpg` | `10_nrp.jpg` | Masukkan produk yang sama dengan foto 05 ke adegan 09. Pertahankan posisi kamera dan pengaturan. Foto ini jadi acuan. |

1. Potret sendiri di kampus ITS atau lingkungan pribadi. Sebelum memindahkan kamera/objek dari lokasi, ambil frame pendamping dengan kertas bertuliskan **5054241007** dan tanggal pemotretan. Gunakan selembar kertas yang sama dan ganti tanggal bila sesi berbeda.
2. Salin berkas asli lewat kabel, kartu memori atau unduhan kualitas asli. Simpan di `data/raw/`. Jika kamera menghasilkan HEIC, lebih mudah setel JPG sebelum mulai. Pertahankan EXIF dan format berkas asli. Buat turunan PNG di `output/`.
3. Pilih sudut tanpa orang jika memungkinkan. Jika ada orang yang dikenali, minta izin atas penggunaan dan akses repo, lalu catat izin secara ringkas di README. Gunakan repo privat jika lokasi, EXIF, atau identitas pihak lain perlu dibatasi. Periksa metadata lokasi sebelum memberikan akses.
4. Untuk foto 09–10, ambil dua gambar berurutan dengan tripod atau penyangga. Kunci exposure, white balance, fokus, dan panjang fokus jika kamera mendukung. Tandai titik tumpu dan skala produk. Ambil frame NRP sesudah masing-masing foto, dengan kertas keluar lagi untuk foto utama berikutnya.
5. Setelah mendapat foto, cek fixture kasus di manifest. Ubah `zoom`, `placement`, koordinat `alpha_gt.xy`, jenis ekstensi, dan label kondisi sesuai citra. Posisi default berada di tengah dan hanya untuk pemeriksaan awal. Sejajarkan pasangan beracuan berdasarkan titik tumpu dan ukuran objek sebelum mengukur. Catat penyelarasan dan perbedaan pose/cahaya yang tersisa.

## Trimap dan alpha acuan

1. Jalankan `python prepare.py preview data/raw/01_tanaman.jpg output/tanaman_kerja.png`. Ukuran dan orientasinya mengikuti pipeline. Pertahankan ukuran tersebut saat mengedit di GIMP/Krita.
2. Untuk trimap, gunakan grayscale putih (255) pada inti FG, hitam (0) pada BG pasti, dan abu (128) untuk tepi campuran, bulu, daun tipis serta celah yang meragukan. Gunakan pensil tanpa antialias untuk trimap. Jika mulai dari siluet biner manual, buat pita awal dengan `prepare.py trimap`, lalu cek dan koreksi area ketiga kelas sebelum ekspor PNG.
3. Pilih dua crop kerja 200 × 200 yang masing-masing melewati wilayah unknown. Ekspor crop sumber dengan `python prepare.py crop data/raw/01_tanaman.jpg output/tanaman_crop.png --xy 300 180` setelah menentukan koordinat tepi yang sesuai. Koordinat contoh di manifest sementara.
4. Di layer terpisah, lukis alpha grayscale 200 × 200 secara teliti sambil melihat foto pada pembesaran tinggi. Hitam untuk BG, putih untuk FG opak, nilai antara untuk piksel campuran. Beberapa pendekatan manual yang bisa dipakai ialah jalur subpiksel dengan antialias dan kuas abu tipis untuk helai semitransparan. Simpan file yang disebut di `alpha_gt.file`. Kerjakan sebelum membuka matte prediksi, lalu catat cara dan ketidakpastian anotasi.
5. Catat loncatan intensitas, bagian semi-transparan, lubang, dan hubungan tepi dengan bayangan di logbook. Uji lebih dari satu zoom bila ada halo di luar crop utama.

## Penilaian buta

1. Jalankan eksperimen. Bagikan folder `output/experiment/survey/` kepada setidaknya lima orang. Folder memuat halaman `index.html` dan PNG A–D. Simpan `survey_key.csv` untuk rekap setelah tanggapan diterima.
2. Gunakan satu ID anonim untuk setiap responden. Minta pilihan A–D per set. Salin jawabannya ke `data/votes.csv` memakai header `data/votes.template.csv`. Urutan metode diacak per set dengan seed tetap dan sama bagi semua responden.
3. Jalankan `python run_all.py --votes data/votes.csv`. Laporkan jumlah responden, tabel suara per kasus, total suara, dan alasan pilihan yang diberi responden secara sukarela. Hindari menggeneralisasi dari sampel kecil.
