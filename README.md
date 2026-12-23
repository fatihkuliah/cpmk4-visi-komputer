# Matting dan Compositing Foto Personal

**Muhammad Fatih Al Fawwaz · NRP 5054241007**

EA234503 Visi Komputer · Institut Teknologi Sepuluh Nopember

Tenggat **23 Desember 2026, pukul 23.59 WIB** melalui myITS Classroom.

## Penugasan NRP

| Digit | Nilai | Ketentuan |
| --- | --- | --- |
| D1 | 7 (ganjil) | Track M. Ekstraksi alpha matte, alpha blending dengan feathering, dan harmonisasi mean/simpangan baku per kanal CIELAB. |
| D2 | 0 mod 3 = 0 | Metode kedua Laplacian pyramid blending. Konstruksi, blending tiap level, dan rekonstruksi diimplementasikan di repo ini. Downsample dan upsample memakai OpenCV. |
| D3 | 0 mod 2 = 0 | Closed-form matting melalui PyMatting dengan trimap buatan sendiri. |

## Jalankan

Gunakan Python **3.12**. Contoh setup Linux dengan PyTorch CPU dan `uv`.

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install --index https://download.pytorch.org/whl/cpu torch==2.7.1 torchvision==0.22.1
uv pip install -r requirements.txt
python run_all.py download-weights
```

Perintah terakhir mengunduh AlexNet untuk LPIPS satu kali, sekitar 233 MiB. PyMatting menjalankan closed-form pada CPU. Bobot LPIPS hanya dipakai untuk evaluasi dan disimpan di cache Torch. Untuk Windows, aktifkan venv dengan `.venv\Scripts\Activate.ps1` di PowerShell.

### Notebook visual

Untuk presentasi, buka [Matting_Sederhana.ipynb](Matting_Sederhana.ipynb): seluruh metode ditulis singkat di notebook (±120 baris), dicek sama dengan `matting/methods.py`, lalu dijalankan pada satu contoh. Web UI untuk mencoba foto, mask, dan latar sendiri: `python app.py`, lalu buka http://127.0.0.1:7860.

Buka [Matting_Compositing.ipynb](Matting_Compositing.ipynb) untuk melihat alur dari trimap dan alpha matte hingga komposit, zoom, metrik, dan ablation.

```bash
uv pip install jupyterlab
jupyter lab Matting_Compositing.ipynb
```

Jalankan **Run All** dari kernel Python 3.12 proyek. Notebook terbuka dengan kasus `unta`. Ubah `CASE_ID` ke `burung`, `rubik`, `tumbler`, atau `mahkota` untuk kasus lain. Gunakan `python run_all.py` untuk menghasilkan laporan lengkap semua kasus.

### Eksperimen dengan foto personal

Siapkan **10 foto asli minimum + satu frame NRP bertanggal per foto** dengan EXIF asli di `data/raw/`. Lihat [daftar pemotretan dan panduan anotasi](docs/PENGAMBILAN_DATA.md). Manifest [data/dataset.json](data/dataset.json) berisi 12 foto dan tujuh kasus: `unta`, `burung`, `rubik`, `tumbler` (beracuan foto 06), `mahkota`, serta `unta_gelap` dan `rubik_gelap` (latar ruang gelap, ditambahkan 23 Des setelah survei ditutup sehingga `survey: false`). Trimap ada di `data/annotations/`. Dua anotasi alpha 200 × 200 (`unta_alpha.png`, `burung_alpha.png`) dilukis manual dari crop di `output/anotasi/`. Foto eksternal, jika diperlukan sebagai pembanding tambahan, harus berawalan `ext_`.

```bash
python run_all.py
```

Hasil tersimpan di `output/experiment/`. Untuk manifest lain, jalankan `python run_all.py --manifest path/ke/dataset.json --out path/ke/hasil`. Manifest mengacu ke subfolder `raw/` dan `annotations/` di sebelahnya.

| Keluaran | Isi |
| --- | --- |
| `data_personal.png` | Kolase foto asli dan frame NRP. |
| `alpha_metrics.csv` | SAD dan MSE hanya pada piksel unknown di masing-masing crop anotasi. Alpha [0,1], SAD berupa jumlah absolut tanpa pembagi 1000, MSE dibagi jumlah piksel unknown. |
| `composite_metrics.csv` | PSNR, SSIM dan LPIPS AlexNet pada RGB seluruh citra untuk setiap pasangan yang punya acuan foto nyata. PSNR/SSIM lebih tinggi dan LPIPS lebih rendah berarti lebih dekat ke foto acuan. |
| `lab_differences.csv` | Selisih absolut mean dan simpangan baku per kanal CIELAB antara FG hampir opak dan cincin BG di sekitar objek. Statistik sesudah harmonisasi diukur dari hasil konversi kembali ke RGB. |
| `ablation.csv`, `ablation.png` | Ablation Laplacian pyramid + Lab pada level 1, 2, 4 dan 6, dengan acuan, penempatan, alpha dan harmonisasi tetap. |
| `<kasus>/grid.png`, `zoom.png` | Foto sumber, trimap, latar, empat versi komposit, serta acuan jika tersedia. Zoom memakai koordinat yang sama untuk gambar di kanvas target. |
| `<kasus>/alpha_evaluation.png`, `ablation_zoom.png` | Visual alpha manual vs prediksi pada dua crop dan detail perubahan tepi pada pasangan beracuan. |
| `survey/index.html`, `survey_key.csv` | Gambar penilaian buta dengan urutan metode diacak per set. Setelah ≥5 responden, reproduksi tabel suara dengan `python run_all.py --votes data/votes.csv`. |

Ukuran kerja ditetapkan di manifest. `placement: [x, y, width]` memakai piksel kanvas target setelah resize, dengan titik asal di kiri atas. Crop `alpha_gt.xy` memakai piksel foto sumber setelah orientasi EXIF dan resize. `zoom: [x, y, width, height]` memakai piksel kanvas target. Tujuh kasus mencakup tiga sumber bertepi halus (unta, burung, mahkota), tiga pasangan dengan perbedaan cahaya ringan, dan dua pasangan dengan perbedaan cahaya nyata (ruang terang → ruang gelap). Acuan komposit harus menampilkan objek yang sama di lokasi target dengan geometri kamera yang sedekat mungkin. Perbedaan pose, skala, atau cahaya dapat memengaruhi skor.

### Demo dengan input baru

```bash
python run_all.py demo foto.jpg trimap.png --background latar.jpg --levels 4
python run_all.py demo foto.jpg trimap.png --background latar.jpg --levels 6 --out output/demo_6
```

Gambar dibaca setelah orientasi EXIF. Demo menerima trimap PNG 0/128/255 atau mask biner 0/255. Untuk mask biner, `--mask-radius 6` menentukan pita unknown. Jika latar tidak disediakan, demo membuat latar netral. Buka `output/demo/grid.png` dan `output/demo/matte.png`. Pilihan live lain ialah `--feather 3`, `--placement X Y WIDTH`, dan `--ring 24`. Siapkan satu uji coba sebelum presentasi karena PyMatting bisa melakukan kompilasi fungsi saat pertama dijalankan.

## Bagaimana metode bekerja

1. **Closed-form matting.** Model pembentukan piksel adalah `I = αF + (1 − α)B`. PyMatting menyusun Laplacian berdasarkan asumsi warna FG dan BG berubah perlahan secara lokal, lalu memecahkan alpha dengan kendala pada label pasti di trimap. Estimasi warna FG multilevel membantu memisahkan residu warna BG pada tepi sumber. [Levin dkk.](https://cs.brown.edu/courses/cs129/2011/results/final/ha4/index.files/Matting-Levin-Lischinski-Weiss-CVPR06.pdf) · [PyMatting](https://pymatting.github.io/examples.html)
2. **Alpha blending.** Baseline memburamkan alpha dengan Gaussian (σ default 1,5 piksel kerja), kemudian menjumlahkan warna FG dan BG menurut bobot tersebut. σ yang lebih besar memperlebar transisi sekaligus bisa mengikis detail halus.
3. **Laplacian pyramid.** Susun citra Gaussian per skala, hitung tiap band sebagai selisih terhadap versi skala berikutnya yang dibesarkan, lalu campur band FG/BG dengan Gaussian pyramid dari alpha. Rekonstruksi memulai dari residual low-pass. [Burt dan Adelson](https://cs.brown.edu/courses/cs129/2020_Fall/labs/lab_compositing/BurtAdelson_LaplacianPyramidBlending_1983.pdf)
4. **Harmonisasi CIELAB.** Hitung statistik FG pada α ≥ 0,95 dan statistik BG pada cincin di luar objek. Per kanal, terapkan `F' = (F − μ_F) σ_B / max(σ_F, ε) + μ_B`. Pemetaan ini menyesuaikan statistik global per kanal. Bayangan, arah cahaya, dan pantulan memerlukan pemodelan tambahan. Metode ini memakai pencocokan momen yang terinspirasi Reinhard dkk. dengan ruang CIELAB sesuai tugas. [Reinhard dkk.](https://www.cs.northwestern.edu/~bgooch/PDFs/ColorTransfer.pdf)
5. **Perbandingan.** Kedua metode memakai alpha dan geometri penempatan yang sama. Masing-masing dijalankan dengan dan tanpa harmonisasi, menghasilkan empat varian. LPIPS memakai bobot versi 0.1 dengan AlexNet. [Zhang dkk.](https://github.com/richzhang/PerceptualSimilarity)

## Catatan pengumpulan

- [Hipotesis prapercobaan](HIPOTESIS.md), [logbook](LOGBOOK.md), dan [deklarasi AI](AI_DECLARATION.md).
- [Naskah 14 slide](docs/PRESENTASI.md) dan [alur video serta live demo](docs/DEMO.md).
- **Izin foto** — Semua foto di `data/raw/` dipotret sendiri pada 21 dan 23 Desember 2026 di lingkungan pribadi. Tidak ada orang lain yang tampak; yang terlihat hanya tangan pemotret di beberapa frame NRP. Foto tidak memuat metadata GPS.
- **Status** — Data personal (12 foto + 12 frame NRP), trimap, penempatan, zoom, dua anotasi alpha manual (`unta_alpha.png`, `burung_alpha.png`), survei 15 responden (`data/votes.csv`, anonim), serta PPTX/PDF di `docs/` sudah tersedia. `python run_all.py --votes data/votes.csv` mereproduksi semua tabel dan gambar di `output/experiment/`. Yang belum: video berwajah/bersuara. Repositori pengumpulan disiapkan di GitHub dengan akses privat. Beri akses kepada akun dosen yang ditentukan sebelum mengirim tautannya lewat myITS.
