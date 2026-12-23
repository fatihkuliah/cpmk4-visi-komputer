# Video (maks. 8 menit) dan live demo

Syarat video: wajah dan suara tampil sepanjang video, screen recording menjalankan kode (input → proses → output), dan satu fungsi inti dijelaskan baris per baris.

## Persiapan

- OBS: tangkapan layar + webcam kecil di pojok. Font terminal/editor diperbesar.
- Sudah terbuka: terminal di folder repo (`.venv` aktif, `app.py` belum dijalankan), `Matting.ipynb` (sudah dijalankan), PDF presentasi.
- Rekam per bagian, gabungkan. Unggah YouTube *Unlisted* atau Drive "siapa saja dengan link"; uji di jendela incognito.

## Alur 7,5 menit: PPT dulu, lalu demo dan kode

| Waktu | Layar | Isi |
|---|---|---|
| 0:00–0:30 | Slide 1–2 | Nama, NRP 5054241007. D1 = 7 → Track M; D2 = 0 → Laplacian pyramid buatan sendiri; D3 = 0 → closed-form matting + trimap. |
| 0:30–1:00 | Slide 3–4 | 12 foto sendiri + frame NRP, EXIF asli; 3 objek berbulu; 2 pasangan beda cahaya. Empat hipotesis ditulis 16 Des sebelum eksperimen. |
| 1:00–1:45 | Slide 5–6 | Pipeline: trimap → closed-form (alpha, F) → feather atau pyramid → opsional Lab. Rumus I = αF + (1 − α)B. |
| 1:45–3:00 | Slide 7–10 | Feather tanpa Lab terbaik (LPIPS 0,139; 53/75 suara). MSE alpha unta 0,0043, burung 0,0070. Ablation: level naik → lebih buruk. H1 terdukung; H2–H4 tidak, masing-masing satu alasan. |
| 3:00–3:30 | Slide 11–12 | Tumbler kabur: *color bleeding* pita frekuensi rendah. Mahkota: asumsi *color line* gagal di latar ramai. Burung abu: Lab ikut menyamakan kanal a → koreksi L saja. |
| 3:30–3:45 | Slide 13–14 | Penggunaan AI di deklarasi; foto milik sendiri tanpa GPS; etika. |
| 3:45–5:15 | Terminal → web UI | `python app.py` → drag & drop `foto.jpg`, `mask.png`, `latar.jpg` dari `demo/1_burung_gelap` → **Proses**. Tunjukkan alpha dan empat hasil. Ubah **Level piramida** 4 → 6, ucapkan prediksi dulu, **Proses**, bandingkan. |
| 5:15–7:15 | `Matting.ipynb` bagian 6 | `gaussian_pyr`, `laplacian_pyr`, `pyramid_blend` baris per baris (naskah di bawah). |
| 7:15–7:30 | Terminal | `python run_all.py --votes data/votes.csv` mereproduksi semua hasil. Terima kasih. |

## Naskah fungsi inti

- `gaussian_pyr`: `cv2.pyrDown` = blur Gaussian lalu perkecil setengah, diulang per level.
- `laplacian_pyr`: level kecil diperbesar `cv2.pyrUp` (buram); gambar tajam dikurangi versi buram = detail level itu. Level terakhir = gambar terkecil (warna dan cahaya umum).
- `pyramid_blend`: F dan B → piramida Laplacian, alpha → piramida Gaussian. Tiap level `α·F + (1−α)·B`: level halus alpha tajam (tepi rapi), level kasar alpha blur (transisi halus). Rekonstruksi dari level terkecil: `pyrUp` lalu tambah detail level berikutnya; `np.clip` ke 0–1.
- Dari OpenCV hanya `pyrDown`/`pyrUp`; susunan piramida, campuran per level, dan rekonstruksi ditulis sendiri.

## Prediksi parameter (untuk video dan tanya jawab)

Ucapkan prediksi sebelum menekan **Proses**, lalu rujuk fungsi yang mengubahnya. Versi terminal: `run_all.py demo <foto> <mask> --background <latar>` (lihat `demo/README.md`).

| Parameter | Prediksi | Kode |
|---|---|---|
| Level naik | Tepi pyramid kabur, warna latar meluber | `pyramid_blend` |
| Feather naik / 0 | Tepi lebih lembut / tajam seperti gunting | `alpha_blend` |
| Cincin Lab | Acuan warna latar lebih luas / lebih lokal | `harmonisasi_lab` |
| Pita mask naik | Bulu lebih tertangkap, tetapi warna latar lama bisa ikut | `buat_trimap` |
