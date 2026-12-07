# Perubahan Desain v2: Gaya Streaming + Glass

Perubahan ini **hanya tampilan**. Rumus, preprocessing, index, dan pencarian **tidak boleh disentuh**. Kerjakan **berurutan, satu bagian per sesi** (chat baru untuk tiap bagian).

Sumber kebenaran tampilan: `docs/design.md` (v2) dan gambar acuan di `docs/references/`. Kalau `design.md` dan file ini berbeda, `design.md` yang benar.

## Keputusan yang sudah final
- Tampilan **desktop saja** (lebar minimum 1024px). Tidak ada tampilan HP.
- **Tema gelap saja.** Tidak ada tombol ganti tema, tidak ada tema terang.
- Tata letak hasil: tabel padat (nomor, sampul, judul + artis, cuplikan, bar skor).
- **Tidak ada bar bawah, tombol play, sidebar, atau menu palsu.**
- Font: Figtree dari Google Fonts (satu-satunya hal yang diambil dari internet).
- Sampul lagu dibuat otomatis dari gradasi warna, tanpa gambar.
- Animasi boleh, selama ringan (hanya `transform` dan `opacity`).
- Tidak ada contoh kata kunci di beranda.

## File yang boleh diubah dalam perubahan ini
`app.py` (hanya untuk menambah fungsi bantu sampul dan format angka; **bukan** logika pencarian), `templates/*.html`, `static/style.css`, `static/main.js`, dan dokumen di `docs/` serta `AGENTS.md` sesuai Bagian 0.
**Jangan ubah:** `preprocessing.py`, `build_index.py`, `search_engine.py`, `config.py`, `tests/`, dan data.

---

## Bagian 0: Sinkronkan dokumen
Izin khusus: bagian ini **boleh** mengedit `AGENTS.md`, `docs/prd.md`, dan `docs/plan.md` (aturan "jangan ubah tanpa izin" dikesampingkan hanya untuk edit di bawah ini). Jangan mengubah hal lain di file-file itu, dan **jangan menghapus centang** yang sudah ada di `plan.md`.

**`AGENTS.md`**
1. Di bagian Stack, ganti kalimat "Tanpa font atau script dari internet (harus jalan offline)." menjadi: "Satu-satunya sumber dari internet yang diizinkan adalah Google Fonts (Figtree) lewat tag `<link>` di `base.html`. Tidak ada script atau library dari internet. Halaman tetap harus tampil rapi tanpa internet (font cadangan sistem). Animasi memakai CSS, bukan library."
2. Di bagian Dilarang, tambahkan: "Tombol play, pemutar, sidebar, bar bawah, atau elemen palsu lain yang tampak berfungsi tapi tidak. Tema terang atau tombol ganti tema. Tampilan HP/responsif (hanya desktop, lebar minimum 1024px)."

**`docs/prd.md`**
1. Bagian 4 (Fitur Wajib): kalimat "Setiap hasil menampilkan: judul lagu, artis, cuplikan lirik, skor relevansi." diganti menjadi "Setiap hasil menampilkan: nomor urut, sampul buatan, judul lagu, artis, cuplikan lirik, skor relevansi."
2. Bagian 7 (Halaman): kolom Keterangan untuk Beranda diganti menjadi "Logo, judul besar, kotak cari, piringan hitam, keterangan jumlah lagu"; untuk Hasil: "Navbar dengan kotak cari, header (kata yang dicari, jumlah hasil, waktu), tabel 10 hasil".
3. Bagian 10 (Di Luar Cakupan): tambahkan "tampilan HP/responsif, tema terang, pemutar musik atau tombol play".
4. Bagian 11 (Kriteria Selesai): ganti "Tampilan rapi di desktop dan HP sesuai `docs/design.md`." menjadi "Tampilan rapi di desktop (lebar minimum 1024px) sesuai `docs/design.md`."

**`docs/plan.md`**
1. Hapus item "Tampilan HP" di Tahap 5, dan ubah "di desktop dan HP" menjadi "di desktop" pada kalimat "Selesai kalau" Tahap 5.
2. Di Tahap 6, ubah "tampilan di lebar HP" menjadi "tampilan di lebar desktop".
3. Tambahkan bagian baru sebelum "Setelah Selesai":
```
## Perubahan Desain v2 (lihat docs/perubahan.md)
- [ ] Bagian 0: Sinkronkan dokumen
- [ ] Bagian 1: Fondasi visual
- [ ] Bagian 2: Beranda
- [ ] Bagian 3: Halaman hasil
- [ ] Bagian 4: Animasi
- [ ] Bagian 5: Cek akhir
```
4. Pindahkan acuan: buat folder `docs/references/` dan taruh di dalamnya gambar `beranda.png`, `hasil.png`, dan `referensi.html` (user menyediakannya).

**Selesai kalau:** ketiga file sudah sinkron dan tidak ada lagi kalimat yang bertentangan dengan `design.md` v2 (cari kata "HP", "font dari internet", "offline").

---

## Bagian 1: Fondasi visual
**Cakupan:** `templates/base.html`, `static/style.css`.
- Tambahkan `<link>` Google Fonts Figtree (bobot 400, 600, 700, 800, 900, `display=swap`) di `base.html`, dengan `preconnect`.
- Pindahkan **semua warna** ke CSS variables di `:root` sesuai tabel warna `design.md`. Tidak boleh ada warna tertulis langsung di tempat lain (kecuali di dalam definisi aurora, sampul, dan bayangan).
- Pasang latar `--bg`, elemen `.aurora` (4 radial-gradient statis), `body { min-width: 1024px }`, font dan ukuran dasar.
- Buat komponen dasar sesuai `design.md`: efek kaca (dan cadangannya), kotak cari, tombol "Cari", logo (piringan + teks), `mark`, fokus yang terlihat.
- Gaya lama (warna ungu-biru, kartu lama) dibuang.

**Selesai kalau:** halaman lama masih jalan tanpa error, latar sudah gelap dengan aurora hijau-teal, font Figtree tampil, dan tidak ada warna lama (ungu `#A78BFA`, biru `#38BDF8`, dll.) tersisa. Tes `python -m unittest discover tests` tetap lulus.

## Bagian 2: Beranda
**Cakupan:** `templates/home.html`, `static/style.css`.
- Susun sesuai `design.md` bagian Beranda dan gambar `docs/references/beranda.png`: dua kolom, judul dua baris, subjudul, kotak cari 560px, piringan CSS 380px dengan bayangan hijau, footer dataset (jumlah lagu dari index).
- Piringan dibuat dengan CSS murni (tanpa gambar). Animasi belum dipasang (Bagian 4).

**Selesai kalau:** `/` mirip `docs/references/beranda.png`, kotak cari berfungsi (submit ke `/search`), footer menampilkan jumlah lagu yang benar.

## Bagian 3: Halaman hasil
**Cakupan:** `templates/results.html`, `templates/error.html`, `static/style.css`, dan `app.py` (hanya fungsi bantu).
- Navbar sticky (logo + kotak cari 620px).
- Header hasil: label, judul `“kata”` 48px, ringkasan jumlah hasil + waktu + urutan. **Tidak ada bar bawah.**
- Tabel hasil sesuai `design.md`: header kolom, 10 baris, nomor urut, sampul buatan, judul + artis, cuplikan (2 baris), bar skor + angka 3 desimal. Baris peringkat 1 berlatar kaca.
- Fungsi bantu di `app.py` untuk warna sampul: hash dari `"{judul}|{artis}"` dengan fungsi buatan sendiri (bukan `hash()` bawaan), menghasilkan `H1` dan `H2` sesuai `design.md`. Daftarkan sebagai filter/fungsi Jinja.
- Highlight kata kunci tetap aman (escape dulu, baru `<mark>`).
- State: hasil kosong, query hanya stopword, index belum dibuat, loading tombol, semuanya bergaya baru.

**Selesai kalau:** `/search?q=love` mirip `docs/references/hasil.png`; sampul sebuah lagu selalu sama setiap kali dimuat ulang; skor, urutan, dan jumlah hasil **tidak berubah** dibanding sebelum perubahan; query berisi `<script>` tetap tampil sebagai teks biasa.

## Bagian 4: Animasi
**Cakupan:** `static/style.css`, `static/main.js` (hanya bila perlu).
- Pasang animasi sesuai tabel di `design.md`: piringan berputar, equalizer logo, baris muncul bergantian (sekali), bar skor terisi, hover, dan equalizer saat loading.
- Hanya `transform` dan `opacity`. Aurora tetap statis.
- Tambahkan `@media (prefers-reduced-motion: reduce)` yang mematikan semuanya.

**Selesai kalau:** semua animasi tampil mulus tanpa membuat halaman berat (tidak ada lag saat scroll), dan dengan "reduce motion" aktif semuanya diam.

## Bagian 5: Cek akhir
- Bandingkan beranda dan hasil dengan gambar di `docs/references/`.
- Cek semua state (kosong, hanya stopword, index belum dibuat, loading).
- Cek waktu pencarian tidak naik dibanding sebelumnya, dan ukuran `style.css` wajar.
- Cari sisa warna atau gaya lama; semuanya harus lewat variabel di `:root`.
- Jalankan seluruh tes. Perbarui `README.md` bila ada perubahan cara pakai (font dari internet).
- Centang semua bagian di `docs/plan.md`.

**Selesai kalau:** semua kriteria di `design.md` dan `docs/prd.md` bagian 11 terpenuhi, dan tes lulus.

---

## Prompt siap tempel (satu per sesi)
```
Baca AGENTS.md, docs/prd.md, docs/design.md, docs/plan.md, dan docs/perubahan.md.
Lihat juga gambar di docs/references/.
Kerjakan HANYA Bagian N dari docs/perubahan.md. Ini perubahan tampilan saja,
jangan menyentuh preprocessing, index, pencarian, tes, atau rumus.
Sebelum mulai, jelaskan singkat apa yang akan diubah. Setelah selesai, jalankan tes,
centang di docs/plan.md, dan jelaskan cara saya mengeceknya sendiri. Berhenti di situ.
```
Ganti `N` dengan nomor bagian (0 sampai 5).
