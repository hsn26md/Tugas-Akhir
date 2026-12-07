# Perubahan v3: Logo, Tema Gelap/Terang, Jarum Piringan, 20 Hasil

Perubahan ini **hanya tampilan** (plus satu angka di `config.py`). Rumus, preprocessing, index, dan pencarian **tidak boleh disentuh**. Kerjakan **berurutan, satu bagian per sesi** (chat baru untuk tiap bagian). Perubahan v2 sudah selesai.

Sumber kebenaran tampilan: `docs/design.md` (v3) dan gambar di `docs/references/`. Kalau file ini berbeda dari `design.md`, `design.md` yang benar.

## Keputusan yang sudah final
- **Logo** buatan pengguna: `static/logo.svg` (hijau `#1ed760`) dan `static/logo-terang.svg` (hijau `#16b04c`). Jangan digambar ulang atau diubah.
- **Switch tema** gelap/terang di navbar (di beranda mengambang di pojok kanan atas). Bawaan gelap, pilihan disimpan di browser.
- **Piringan berputar** dengan **jarum**: terangkat saat diam, turun saat kotak cari fokus, dengan not melayang. Tanpa suara.
- **20 hasil** per pencarian, dengan keterangan di akhir daftar.
- Masih **desktop saja**. Animasi tetap ringan (`transform` dan `opacity`).
- Kontrol mode cari (Lirik/Judul/Artis) **belum dibuat di paket ini**. Itu bagian paket v4, karena butuh logika baru.

## File yang boleh diubah
`templates/*.html`, `static/style.css`, `static/main.js`, `static/logo.svg`, `static/logo-terang.svg` (hanya ditambahkan, tidak diubah isinya), `app.py` (hanya bila perlu untuk tampilan), dan `config.py` **hanya** satu baris (`TOP_K`, di Bagian 3). Dokumen sesuai Bagian 0.
**Jangan ubah:** `preprocessing.py`, `build_index.py`, `search_engine.py`, `tests/`, dan data.

---

## Bagian 0: Sinkronkan dokumen
Izin khusus: bagian ini **boleh** mengedit `AGENTS.md`, `docs/prd.md`, dan `docs/plan.md` hanya untuk edit di bawah. Jangan menghapus centang yang sudah ada di `plan.md`.

**`AGENTS.md`**
1. Di bagian Struktur Folder, di dalam `static/` tambahkan dua baris: `logo.svg` dan `logo-terang.svg`.
2. Di bagian Stack, kalimat tentang JavaScript diganti menjadi: "JavaScript biasa seminimal mungkin. Yang diizinkan: switch tema (menyimpan pilihan di `localStorage`) dan perilaku kecil serupa. Gerak jarum piringan memakai CSS, bukan JavaScript."
3. Di bagian Dilarang, **hapus** kalimat "Tema terang atau tombol ganti tema." dan tambahkan: "Menggambar ulang, mengubah, atau mengganti logo di `static/logo.svg` dan `static/logo-terang.svg`."

**`docs/prd.md`**
1. Ganti semua "10 teratas" menjadi "20 teratas", dan "10 hasil" menjadi "20 hasil" (Bagian 1 sampai 11, termasuk tabel Halaman).
2. Di Bagian 4 (Fitur Wajib) tambahkan: "Tema gelap dan terang dengan switch di navbar (pilihan tersimpan di browser). Di akhir daftar tampil keterangan 'Menampilkan N hasil teratas dari M lagu yang cocok' bila hasil melebihi N."
3. Di Bagian 10 (Di Luar Cakupan) **hapus** "tema terang".

**`docs/plan.md`**
1. Ganti "10 hasil" dengan "20 hasil" pada kalimat "Selesai kalau" di Tahap 5.
2. Tambahkan bagian baru sebelum "Setelah Selesai" (jangan mengubah bagian lain):
```
## Perubahan Desain v3 (lihat docs/perubahan-v3.md)
- [ ] Bagian 0: Sinkronkan dokumen
- [ ] Bagian 1: Logo
- [ ] Bagian 2: Tema gelap/terang
- [ ] Bagian 3: 20 hasil
- [ ] Bagian 4: Jarum piringan
- [ ] Bagian 5: Cek akhir
```
3. Folder `docs/references/` diisi gambar acuan baru (user yang menyediakan). Pindahkan gambar acuan lama v2 ke `docs/arsip/` agar tidak membingungkan.
4. Pindahkan `docs/perubahan.md` (v2, sudah selesai) ke `docs/arsip/`.

**Selesai kalau:** ketiga dokumen sinkron dan tidak ada lagi kalimat yang bertentangan dengan `design.md` v3 (cari "tema terang", "10 teratas", "10 hasil").

---

## Bagian 1: Logo
**Cakupan:** `templates/base.html`, `templates/home.html`, `templates/results.html`, `static/style.css`, `static/logo.svg`, `static/logo-terang.svg`.
- Taruh dua berkas logo (disediakan user) di `static/`.
- Ganti logo lama (piringan kecil) dengan `<img src="/static/logo.svg">` di navbar (tinggi 34px) dan beranda (tinggi 32px), lebar otomatis, jarak 10px ke wordmark "LyricSearch". Siapkan juga `<img src="/static/logo-terang.svg">` di sebelahnya dan sembunyikan dengan CSS (`display: none`) sampai Bagian 2 menyalakannya sesuai tema.
- Pasang `logo.svg` sebagai favicon (`<link rel="icon">`).
- Ikon equalizer di samping wordmark beranda tetap ada.

**Selesai kalau:** logo baru tampil di navbar dan beranda sesuai `docs/references/beranda.png` dan `hasil.png`, tab browser memakai logo sebagai ikon, dan tidak ada sisa logo lama.

## Bagian 2: Tema gelap/terang
**Cakupan:** `templates/base.html`, `templates/home.html`, `templates/results.html`, `static/style.css`, `static/main.js`.
- Definisikan **seluruh warna** sebagai CSS variables: gelap di `:root`, terang di `html[data-theme="light"]`, nilai persis dari tabel `design.md`. Tidak boleh ada warna tertulis langsung di tempat lain (kecuali sampul buatan, piringan, jarum, dan definisi aurora).
- Aurora terang, bayangan kaca terang, bar skor, `mark`, error, dan logo terang (tampilkan `logo-terang.svg`, sembunyikan `logo.svg`) mengikuti `design.md`.
- Skrip inline kecil di `<head>` yang membaca `localStorage` (`lyricsearch-theme`) dan memasang `data-theme` sebelum halaman digambar. Bungkus dengan `try/catch`.
- Komponen switch tema sesuai `design.md`: di navbar (paling kanan) dan mengambang di pojok kanan atas beranda. `main.js` hanya mengganti atribut dan menyimpan pilihan.

**Selesai kalau:** menekan switch mengganti tema tanpa memuat ulang, pilihan bertahan setelah halaman di-refresh dan di halaman lain, tidak ada kedipan tema saat memuat, dan kedua tema tampil seperti `beranda.png`, `beranda-terang.png`, `hasil.png`, dan `hasil-terang.png`.

## Bagian 3: 20 hasil
**Cakupan:** `config.py` (satu baris), `templates/results.html`, `static/style.css`.
- Ubah `TOP_K` menjadi `20` di `config.py`. **Hanya baris itu** yang boleh diubah di file tersebut.
- Tambahkan keterangan di akhir daftar: "Menampilkan 20 hasil teratas dari 1.234 lagu yang cocok" (angka dari data, tampil bila jumlah cocok melebihi yang ditampilkan).
- Batasi penundaan animasi muncul: baris ke-11 sampai 20 memakai penundaan yang sama dengan baris ke-10 (maksimal 400ms).
- Pastikan padding bawah halaman cukup dan tidak ada yang terpotong.

**Selesai kalau:** pencarian menampilkan 20 baris, keterangan akhir tampil dengan angka yang benar, skor dan urutan 10 baris pertama **tidak berubah** dibanding sebelumnya, waktu pencarian tidak naik terasa, dan `python -m unittest discover tests` lulus.

## Bagian 4: Jarum piringan
**Cakupan:** `templates/home.html`, `static/style.css`.
- Pasang jarum (SVG inline) dan dua not di kotak piringan beranda persis sesuai spesifikasi di `design.md` bagian "Piringan dan jarum" (ukuran, posisi, `transform-origin`, status diam dan aktif).
- Pemicu dengan CSS: `body:has(.search:focus-within) .tonearm` memutar jarum ke posisi aktif. Tanpa JavaScript untuk gerakan ini.
- Piringan berputar terus (24 detik). Not melayang hanya saat jarum turun.
- Hormati `prefers-reduced-motion`.

**Selesai kalau:** saat beranda dibuka jarum terangkat seperti `beranda.png`; mengklik kotak cari menurunkannya seperti `beranda-jarum-turun.png` dan not mulai melayang; meninggalkan kotak cari mengangkatnya lagi; tidak ada lag.

## Bagian 5: Cek akhir
- Bandingkan semua halaman dan kedua tema dengan gambar di `docs/references/`.
- Cek state (kosong, hanya stopword, index belum dibuat, loading) di kedua tema.
- Cari warna yang masih tertulis langsung di luar variabel, dan sisa gaya lama.
- Cek performa: waktu pencarian, tidak ada lag saat scroll 20 baris, dan animasi ringan.
- Jalankan seluruh tes dan perbarui `README.md` (logo, tema).
- Centang semua bagian di `docs/plan.md`, lalu pindahkan file ini ke `docs/arsip/`.

**Selesai kalau:** semua kriteria di `design.md` dan `docs/prd.md` terpenuhi di kedua tema dan tes lulus.

---

## Prompt siap tempel (satu per sesi)
```
Baca AGENTS.md, docs/prd.md, docs/design.md, docs/plan.md, dan docs/perubahan-v3.md.
Lihat juga gambar di docs/references/.
Kerjakan HANYA Bagian N dari docs/perubahan-v3.md. Ini perubahan tampilan saja,
jangan menyentuh preprocessing, index, pencarian, tes, atau rumus.
Sebelum mulai, jelaskan singkat apa yang akan diubah. Setelah selesai, jalankan tes,
centang di docs/plan.md, dan jelaskan cara saya mengeceknya sendiri. Berhenti di situ.
```
Ganti `N` dengan nomor bagian (0 sampai 5).
