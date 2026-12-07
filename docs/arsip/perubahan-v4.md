# Perubahan v4: Mode Cari Lirik, Judul, dan Artis

Perubahan ini **menambah logika pencarian**, bukan hanya tampilan. Kerjakan **setelah paket v3 selesai**, berurutan, satu bagian per sesi (chat baru untuk tiap bagian). **Rumus tidak berubah**: TF-IDF dan cosine yang sama dipakai di ketiga mode.

Sumber kebenaran tampilan: `docs/design.md` (v3, bagian "Kontrol mode cari") dan gambar `mode-beranda.png`, `mode-judul.png`, `mode-artis.png` di `docs/references/`.

## Keputusan yang sudah final
- Tiga mode: **Lirik** (bawaan, seperti sekarang), **Judul**, **Artis**.
- Tiap mode punya index sendiri, dibuat oleh `build_index.py` (jalankan ulang sekali setelah Bagian 2).
- **Rumus sama persis** dengan `docs/prd.md` bagian 6. Yang berbeda hanya "dokumen" yang diindeks: lirik / judul lagu / nama artis, dan `N` serta `df` dihitung dalam kumpulan dokumen mode itu sendiri.
- **Preprocessing judul dan artis tanpa stopword removal.** Tahap lain (case folding, cleaning, tokenisasi, stemming) sama. Alasannya: judul dan nama pendek, dan kata seperti "the", "it", "me" sering penting ("Let It Be", "The Who").
- **Mode Judul:** hasil berupa daftar lagu (tabel seperti mode Lirik), kata cocok di-highlight di judul, kolom 4 berisi awal lirik.
- **Mode Artis:** hasil berupa **daftar nama artis** (bukan daftar lagu), tiap baris menampilkan nama artis dan jumlah lagunya, tanpa halaman detail. Satu artis = satu dokumen (nama artis unik).
- Maksimal 20 hasil per mode. Skor tetap 0 sampai 1, 3 desimal.
- Mode terbawa di URL: `/search?q=...&mode=lirik|judul|artis`. Tanpa `mode` berarti `lirik`.

## File yang boleh diubah
`preprocessing.py`, `build_index.py`, `search_engine.py`, `app.py`, `templates/*.html`, `static/style.css`, dan `tests/test_modes.py` (file **baru**, satu-satunya tambahan). **Jangan ubah** angka dan isi tes lama di `tests/test_formulas.py`, dan jangan mengubah rumus.

---

## Bagian 0: Sinkronkan dokumen
Izin khusus: boleh mengedit `AGENTS.md`, `docs/prd.md`, dan `docs/plan.md` hanya untuk edit di bawah. Jangan menghapus centang yang sudah ada.

**`AGENTS.md`**
1. Struktur Folder: tambahkan `tests/test_modes.py`.
2. Aturan Preprocessing: tambahkan di bawah daftar: "Khusus mode Judul dan Artis, tahap 4 (stopword removal) **dilewati**. Fungsi `preprocess` menerima parameter `remove_stopwords` (bawaan `True`). Tetap satu fungsi untuk semua mode."
3. Aturan Kode: tambahkan "Ada tiga index (lirik, judul, artis), semuanya dimuat satu kali saat server start. Mode dipilih lewat parameter `mode`; jangan menggandakan fungsi pencarian per mode, pakai logika cosine yang sama."
4. Dilarang: pastikan kalimat tentang "filter" hanya melarang filter tahun, halaman detail artis, dan daftar lagu per artis.

**`docs/prd.md`**
1. Bagian 4 (Fitur Wajib): tambahkan "Tiga mode cari: Lirik (bawaan), Judul, dan Artis, dipilih lewat kontrol segmen di bawah kotak cari (beranda) dan di navbar (halaman hasil)."
2. Bagian 5 (Alur Sistem), Offline: ubah menjadi membangun tiga index (lirik, judul, artis), dan simpan semuanya di `data/index.pkl`. Online: tambahkan "Mode menentukan index yang dipakai."
3. Bagian 6 (Rumus): tambahkan catatan "Rumus yang sama dipakai untuk ketiga mode. Dokumen = lirik (mode Lirik), judul lagu (mode Judul), atau nama artis unik (mode Artis). Judul dan nama artis tidak melewati stopword removal. Mode Artis: `N` = jumlah artis unik, hasil berupa daftar artis dengan jumlah lagunya."
4. Bagian 7 (Halaman): route Hasil menjadi `GET /search?q=...&mode=lirik|judul|artis`.
5. Bagian 9 (Titik Uji): tambahkan "Tes 4: `preprocess` dengan `remove_stopwords=False` mempertahankan kata seperti 'it' dan 'be', sedangkan bawaan membuangnya. Tes 5: pada kumpulan judul kecil, query yang sama persis dengan satu judul menghasilkan skor 1.000 untuk judul itu dan urutan peringkat benar. Tes 6: mode Artis mengembalikan artis unik dengan jumlah lagu yang benar."
6. Bagian 10 (Di Luar Cakupan): ganti "filter (artis/tahun)" menjadi "filter tahun, halaman detail artis, daftar lagu per artis".

**`docs/plan.md`**: tambahkan sebelum "Setelah Selesai":
```
## Perubahan v4: Mode Cari (lihat docs/perubahan-v4.md)
- [ ] Bagian 0: Sinkronkan dokumen
- [ ] Bagian 1: Preprocessing tanpa stopword
- [ ] Bagian 2: Index judul dan artis
- [ ] Bagian 3: Pencarian per mode
- [ ] Bagian 4: Tampilan mode
- [ ] Bagian 5: Cek akhir
```
Pindahkan `docs/perubahan-v3.md` (sudah selesai) ke `docs/arsip/`.

**Selesai kalau:** ketiga dokumen sinkron dan tidak ada kalimat yang bertentangan.

## Bagian 1: Preprocessing tanpa stopword
**Cakupan:** `preprocessing.py`, `tests/test_modes.py`.
- Tambahkan parameter `remove_stopwords=True` pada `preprocess`. Bila `False`, tahap stopword removal dilewati, tahap lainnya sama (termasuk buang token kurang dari 2 huruf dan stemming dengan cache).
- Perilaku bawaan **tidak boleh berubah** (semua pemanggilan lama tetap sama).
- Buat `tests/test_modes.py` dengan Tes 4 dari PRD.

**Selesai kalau:** semua tes lama tetap lulus dan Tes 4 lulus.

## Bagian 2: Index judul dan artis
**Cakupan:** `build_index.py`.
- Pakai fungsi rumus yang sudah ada (TF, IDF, bobot, panjang vektor), **jangan menulis ulang rumus**. Panggil dengan `remove_stopwords=False` untuk judul dan artis.
- Index **judul:** dokumen = judul tiap lagu (lagu berjudul sama dari artis berbeda tetap dokumen terpisah).
- Index **artis:** dokumen = nama artis unik. Simpan juga jumlah lagu per artis (setelah pembersihan dan duplikat dibuang).
- Simpan ketiganya di `data/index.pkl` dengan struktur yang jelas (misalnya kamus `lirik`, `judul`, `artis`), dengan struktur hemat memori seperti index lirik.
- Ringkasan akhir mencetak jumlah dokumen dan kata unik per index, waktu, dan ukuran file.

**Selesai kalau:** `python build_index.py` selesai tanpa error, ukuran file naik wajar, dan ringkasan menampilkan tiga index.

## Bagian 3: Pencarian per mode
**Cakupan:** `search_engine.py`, `tests/test_modes.py`.
- `search(query, mode="lirik", top_k=TOP_K)`. Untuk `lirik`, hasil dan angka **persis sama** seperti sebelumnya.
- Mode `judul`: sama seperti `lirik` tetapi memakai index judul dan preprocessing tanpa stopword. Tiap hasil berisi id, judul, artis, lirik, skor.
- Mode `artis`: memakai index artis. Tiap hasil berisi nama artis, jumlah lagu, skor. Urutan: skor menurun, lalu nama artis menaik.
- Satu fungsi cosine untuk semua mode (jangan digandakan). Tangani query kosong, query tanpa kata yang dikenal, dan mode yang tidak dikenal (kembali ke `lirik`).
- Tambahkan Tes 5 dan Tes 6 dari PRD.

**Selesai kalau:** semua tes lulus, hasil mode `lirik` sama dengan sebelum perubahan (bandingkan beberapa query), dan uji terminal: judul yang diketik persis muncul di peringkat 1 dengan skor 1.000, serta nama artis menampilkan artis dan jumlah lagunya.

## Bagian 4: Tampilan mode
**Cakupan:** `app.py`, `templates/home.html`, `templates/results.html`, `static/style.css`.
- Baca parameter `mode` di `/search` (bawaan `lirik`), kirim ke `search`.
- Kontrol segmen **Lirik | Judul | Artis** sesuai `design.md`: di beranda (di bawah kotak cari) dan navbar (kanan kotak cari). Berupa tautan biasa yang membawa `q` dan `mode`; form pencarian menyertakan `mode` sebagai input tersembunyi.
- Placeholder kotak cari per mode, label header ("HASIL PENCARIAN · JUDUL"), kolom 4 "AWAL LIRIK" untuk mode Judul, highlight di judul.
- Mode Artis: tabel `36px 56px 1fr 170px`, nama artis + "N lagu", sampul dari nama artis, ringkasan "N artis cocok". Tidak ada halaman detail.
- Pesan hasil kosong per mode, dan berfungsi di kedua tema.

**Selesai kalau:** ketiga mode tampil seperti `mode-beranda.png`, `mode-judul.png`, `mode-artis.png` (di kedua tema), mode bertahan saat mencari lagi, dan query berisi `<script>` tetap tampil sebagai teks biasa di semua mode.

## Bagian 5: Cek akhir
- Uji beberapa query di tiap mode (satu kata, banyak kata, kata yang tidak ada, kata stopword seperti "the").
- Cek waktu pencarian, waktu start server, dan pemakaian memori setelah tiga index dimuat.
- Jalankan seluruh tes, perbarui `README.md` (mode cari, jalankan ulang `build_index.py`), centang semua bagian di `docs/plan.md`, dan pindahkan file ini ke `docs/arsip/`.

**Selesai kalau:** semua kriteria di `docs/prd.md` bagian 11 terpenuhi untuk ketiga mode dan tes lulus.

---

## Prompt siap tempel (satu per sesi)
```
Baca AGENTS.md, docs/prd.md, docs/design.md, docs/plan.md, dan docs/perubahan-v4.md.
Lihat juga gambar di docs/references/.
Kerjakan HANYA Bagian N dari docs/perubahan-v4.md. Jangan mengubah rumus
dan jangan mengubah isi tes lama. Sebelum mulai, jelaskan singkat apa yang akan diubah.
Setelah selesai, jalankan tes, centang di docs/plan.md, dan jelaskan cara saya
mengeceknya sendiri. Berhenti di situ.
```
Ganti `N` dengan nomor bagian (0 sampai 5). Setelah Bagian 2, jalankan `python build_index.py` ulang.
