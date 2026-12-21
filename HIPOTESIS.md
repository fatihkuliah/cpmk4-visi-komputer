# Hipotesis sebelum eksperimen

Muhammad Fatih Al Fawwaz · 5054241007 · 16 Desember 2026

Skenario usulan ialah memindahkan tanaman berdaun halus, boneka berbulu, dan produk bertepi tegas ke latar lain. Hipotesis ini dicatat sebelum uji teknis maupun pengukuran pada foto personal.

| ID | Hipotesis dan alasannya | Cara menilai |
| --- | --- | --- |
| H1 | Pada pasangan dengan pencahayaan berbeda, harmonisasi menurunkan selisih mean dan simpangan baku Lab karena kedua momen itu ditargetkan langsung. Koreksi yang besar bisa mengubah warna khas objek. | Bandingkan selisih per kanal sebelum dan sesudah, lalu periksa zoom dan suara responden yang relevan. |
| H2 | Pada latar bersih dengan transisi halus, pyramid 4 level menghasilkan seam yang lebih lembut daripada feathering. Pada daun atau bulu tipis, penyebaran informasi frekuensi rendah dapat membuat halo sehingga feathering bisa lebih baik. | Bandingkan komposit pada tingkat harmonisasi yang sama. Gunakan PSNR, SSIM, LPIPS pada pasangan beracuan dan periksa zoom serta suara per kasus. |
| H3 | Pada pasangan beracuan, 2 atau 4 level akan memberi LPIPS lebih rendah daripada 1 dan 6. Satu level setara pencampuran alpha tanpa feathering. Enam level berpotensi menyebarkan transisi terlalu jauh. | Ubah hanya jumlah level (1, 2, 4, 6), pakai target dan harmonisasi tetap, baca LPIPS bersama PSNR, SSIM dan zoom. |
| H4 | Alpha pada crop yang tepi halusnya kontras terhadap latar sumber akan memiliki MSE unknown lebih rendah daripada crop bertepi halus dengan warna FG/BG serupa. | Buat dua anotasi alpha independen berukuran 200 × 200. Catat SAD, MSE, jumlah piksel unknown, dan inspeksi kesalahan lokal. |

Setelah eksperimen, masukkan bukti dan status setiap hipotesis ke slide 10. Jika referensi atau hasilnya tidak memadai untuk suatu klaim, jelaskan keterbatasannya.

**Catatan 21 Desember 2026.** Objek akhir berbeda dari skenario usulan: tanaman diganti boneka unta, boneka burung berbulu panjang, dan mahkota berbulu; produk tepi tegas berupa rubik dan tumbler. Isi H1–H4 tidak diubah setelah pemotretan.
