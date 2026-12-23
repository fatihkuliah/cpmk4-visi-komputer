# Video (maks. 8 menit) dan live demo

Syarat video: wajah dan suara tampil sepanjang video, screen recording menjalankan kode (input → proses → output), dan satu fungsi inti dijelaskan baris per baris.

## Persiapan

- OBS: tangkapan layar + webcam kecil di pojok. Font terminal/editor diperbesar.
- Sudah terbuka: terminal di folder repo (`.venv` aktif), `Matting.ipynb` (sudah dijalankan), PDF presentasi.
- Rekam per bagian, gabungkan. Unggah YouTube *Unlisted* atau Drive "siapa saja dengan link"; uji di jendela incognito.

## Alur 7 menit

| Waktu | Layar | Isi |
|---|---|---|
| 0:00–0:30 | Slide 1–2 | Nama, NRP 5054241007. D1 = 7 → Track M; D2 = 0 → Laplacian pyramid buatan sendiri; D3 = 0 → closed-form matting + trimap. |
| 0:30–1:00 | Slide 3 | 12 foto sendiri + frame NRP, EXIF asli; 3 objek berbulu; 2 pasangan beda cahaya (ruang terang vs gelap). |
| 1:00–2:30 | Terminal | `python run_all.py demo demo/1_burung_gelap/foto.jpg demo/1_burung_gelap/mask.png --background demo/1_burung_gelap/latar.jpg --max-side 1200 --out output/video` → buka `grid.png`. Jelaskan: mask → trimap → closed-form → alpha → empat komposit. |
| 2:30–3:00 | Terminal | Ulangi dengan `--levels 6 --out output/video6`. Ucapkan prediksi dulu: tepi lebih kabur karena alpha level kasar sangat blur. Bandingkan dua grid. |
| 3:00–5:00 | `Matting.ipynb` bagian 6 | Jelaskan `gaussian_pyr`, `laplacian_pyr`, `pyramid_blend` baris per baris (naskah di bawah). |
| 5:00–6:15 | Slide 7–10 | Feather tanpa Lab terbaik (LPIPS 0,139; 53/75 suara). MSE alpha unta 0,0043, burung 0,0070. Ablation: level naik → lebih buruk. H1 terdukung; H2–H4 tidak, masing-masing satu alasan. |
| 6:15–6:45 | Slide 11–12 | Tumbler kabur: *color bleeding* pita frekuensi rendah. Mahkota: asumsi *color line* closed-form gagal di latar ramai. Burung abu: Lab ikut menyamakan kanal a → koreksi L saja. |
| 6:45–7:00 | Slide 13–14 | Penggunaan AI ada di deklarasi; foto milik sendiri tanpa GPS; `python run_all.py --votes data/votes.csv` mereproduksi semua hasil. |

## Naskah fungsi inti

- `gaussian_pyr`: `cv2.pyrDown` = blur Gaussian lalu perkecil setengah, diulang per level.
- `laplacian_pyr`: level kecil diperbesar `cv2.pyrUp` (buram); gambar tajam dikurangi versi buram = detail level itu. Level terakhir = gambar terkecil (warna dan cahaya umum).
- `pyramid_blend`: F dan B → piramida Laplacian, alpha → piramida Gaussian. Tiap level `α·F + (1−α)·B`: level halus alpha tajam (tepi rapi), level kasar alpha blur (transisi halus). Rekonstruksi dari level terkecil: `pyrUp` lalu tambah detail level berikutnya; `np.clip` ke 0–1.
- Dari OpenCV hanya `pyrDown`/`pyrUp`; susunan piramida, campuran per level, dan rekonstruksi ditulis sendiri.

## Live demo (input dari dosen)

1. `python app.py` → drag & drop foto, mask, latar → **Proses**. Cadangan: `run_all.py demo <foto> <mask> --background <latar>` (lihat `demo/README.md`).
2. Saat diminta ubah parameter, ucapkan prediksi sebelum menekan Proses, lalu rujuk fungsi yang mengubahnya:

| Parameter | Prediksi | Kode |
|---|---|---|
| Level naik | Tepi pyramid kabur, warna latar meluber | `pyramid_blend` |
| Feather naik / 0 | Tepi lebih lembut / tajam seperti gunting | `alpha_blend` |
| Cincin Lab | Acuan warna latar lebih luas / lebih lokal | `harmonisasi_lab` |
| Pita mask naik | Bulu lebih tertangkap, tetapi warna latar lama bisa ikut | `buat_trimap` |
