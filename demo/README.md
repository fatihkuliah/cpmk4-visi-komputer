# Input dan contekan live demo

Jalankan dari folder repo. Hasil tiap perintah: `matte.png`, `alpha_placed.png`, 4 komposit, dan `grid.png` di folder `--out`.

## Set input siap pakai

Tiap folder berisi `foto.jpg`, `mask.png`, dan `latar.jpg` (900 × 1200, mask sudah seukuran foto).

| Folder | Mask | Yang diperlihatkan |
|---|---|---|
| `1_burung_gelap` | hitam-putih | Mask biner → trimap otomatis; Lab membuat burung abu di latar gelap |
| `2_mahkota_roster` | trimap | Bulu halus; latar sumber ramai ikut terbawa |
| `3_tumbler_sofa` | trimap | Objek bertepi tegas |
| `4_rubik_meja` | trimap | Coba level 6: warna meluber |
| `5_unta_gelap` | trimap | Beda cahaya nyata; Lab menyatukan objek |

**Web UI:** `.venv/bin/python app.py` → buka http://127.0.0.1:7860 → drag & drop ketiga file dari satu folder demo ke kotak paling atas (otomatis terisi ke Foto/Mask/Latar), atau klik baris di "Contoh input demo", lalu **Proses**.

**Terminal:**
```bash
.venv/bin/python run_all.py demo demo/1_burung_gelap/foto.jpg demo/1_burung_gelap/mask.png \
  --background demo/1_burung_gelap/latar.jpg --max-side 1200 --out output/demo/1

.venv/bin/python run_all.py demo demo/4_rubik_meja/foto.jpg demo/4_rubik_meja/mask.png \
  --background demo/4_rubik_meja/latar.jpg --max-side 1200 --placement 330 800 240 --levels 6 --out output/demo/4
```

**Notebook:** bagian terakhir `Matting.ipynb`, ganti `FOTO`, `MASK`, `LATAR` ke file di folder demo.

## Jika dosen meminta ubah satu parameter

| Parameter | Default | Dinaikkan | Diturunkan |
|---|---|---|---|
| `--levels` | 4 | Transisi pyramid makin lebar, tepi kabur, warna meluber (coba set 4 dengan 6) | 1 level ≈ alpha blending tanpa feather, tepi lebih tajam |
| `--feather` | 1,5 | Tepi feather makin lembut, lama-lama halo/kabur | 0 = tepi tajam seperti gunting |
| `--ring` | 24 | Warna acuan Lab diambil dari area latar lebih luas (lebih rata-rata) | Hanya latar dekat objek (lebih lokal) |
| `--mask-radius` | 6 | Pita unknown lebar: tepi bulu lebih lembut, tetapi warna latar lama bisa ikut | Pita sempit: tepi lebih tajam, bulu halus bisa terpotong |
| `--placement X Y LEBAR` | tengah | Posisi dan ukuran objek di latar (piksel kanvas kerja 900 × 1200) | |

## Catatan

- Mask harus seukuran foto asli atau foto kerja. Mask hitam-putih (0/255) otomatis dijadikan trimap dengan pita `--mask-radius` (default 6 px di terminal, slider "Pita mask" 10 px di web UI).
- Mask yang terlalu lebar membawa warna latar lama (cincin putih meja pada burung). Lebih baik mask sedikit di dalam objek; pita unknown yang mengisi tepi.
- Jika latar dari dosen jauh lebih kecil, turunkan `--placement` atau biarkan default.
