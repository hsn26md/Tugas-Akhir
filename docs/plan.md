# Plan Pengerjaan

Aturan: kerjakan **satu tahap per sesi**. Setelah tiap tahap, jalankan, tes, lalu centang. Baru lanjut. Commit ke git di akhir tiap tahap.

Awal tiap sesi baru, bilang ke AI:
> "Baca AGENTS.md, docs/prd.md, docs/design.md, dan docs/plan.md. Kita lanjut mengerjakan Tahap X."

---

## Tahap 0: Persiapan
- [x] Pastikan Python 3.10+ terpasang (`python --version`)
- [x] Buat folder proyek `lyricsearch`, taruh `AGENTS.md` di root, dan `prd.md`, `design.md`, `plan.md` di `docs/`
- [x] Unduh dataset dari Kaggle, taruh sebagai `data/spotify_millsongdata.csv`
- [x] `pip install flask nltk`, lalu `python -c "import nltk; nltk.download('stopwords')"`
- [x] Buat `requirements.txt` (flask, nltk) dan `config.py` berisi semua pengaturan: `CSV_PATH`, `INDEX_PATH`, `MAX_DOCS = None`, `MIN_DF = 2`, `TOP_K = 10`, `SNIPPET_LENGTH = 200`, `MAX_QUERY_LENGTH = 200`
- [x] `git init`

**Selesai kalau:** `import flask, nltk` tidak error dan stopword bahasa Inggris bisa dimuat.

## Tahap 1: Memuat dan Membersihkan Data
- [x] Fungsi membaca CSV (pakai modul `csv`, bukan pandas) di `build_index.py`
- [x] Buang baris dengan lirik kosong dan baris dengan lirik yang sama persis
- [x] Hormati `MAX_DOCS` (None = semua)
- [x] Cetak ringkasan: jumlah baris awal, jumlah setelah dibersihkan, 3 contoh lagu
- [x] Periksa apakah lirik di CSV utuh (tidak terpotong "...")

**Selesai kalau:** ringkasan tampil dan lirik terlihat utuh. Kalau lirik terpotong, berhenti dan tanya user.

## Tahap 2: Preprocessing
- [x] `preprocessing.py` dengan fungsi per tahap: case folding, cleaning, tokenisasi, stopword removal, stemming (dengan cache)
- [x] Satu fungsi gabungan `preprocess(teks)` yang mengembalikan daftar token (dipakai untuk lirik **dan** query)
- [x] Skrip kecil atau tes yang menampilkan hasil tiap tahap pada satu lirik, supaya terlihat perubahannya (seperti di tutorial dosen)
- [x] Ukur waktu preprocessing pada 1.000 lagu dan perkirakan total waktu untuk seluruh dataset

**Selesai kalau:** contoh kalimat menghasilkan token yang benar dan perkiraan waktu total diketahui.

## Tahap 3: Index dan Bobot TF-IDF
- [x] Hitung TF, df, IDF (`log10((1+N)/(1+df))`), bobot TF x IDF, dan `||d||` setiap lagu sesuai PRD bagian 6
- [x] Bangun inverted index dengan struktur hemat memori
- [x] Simpan ke `data/index.pkl` (index, `||d||`, N, artis, judul, lirik)
- [x] Cetak ringkasan: jumlah lagu, jumlah kata unik, jumlah entri index, waktu, ukuran file
- [x] `tests/test_formulas.py` bagian TF-IDF (Tes 1 di PRD bagian 9)

**Selesai kalau:** `python build_index.py` selesai tanpa error dan tes TF-IDF lulus.

## Tahap 4: Pencarian dan Cosine Similarity
- [x] `search_engine.py`: muat index sekali, fungsi `search(query, top_k)` mengikuti alur online di PRD bagian 5
- [x] Hasil berisi: id, judul, artis, lirik, skor; juga jumlah lagu yang cocok dan waktu pencarian
- [x] Tangani query kosong, query semua stopword, dan kata yang tidak ada di index
- [x] Tes cosine (Tes 2 di PRD bagian 9, ingat D3 = 0.733) dan tes urutan peringkat
- [x] Uji lewat terminal pada beberapa query (misalnya "love", "broken heart", satu kata unik) dan periksa bahwa skor menurun

**Selesai kalau:** semua tes lulus dan hasil di terminal masuk akal (judul/lirik berisi kata yang dicari).

## Tahap 5: Halaman Web
- [x] `app.py` Flask: route `/` dan `/search`, index dimuat sekali saat start, `use_reloader=False`
- [x] `templates/` (base, home, results, error) dan `static/style.css` sesuai `docs/design.md`
- [x] Kartu hasil: judul, artis, cuplikan (sekitar `SNIPPET_LENGTH` karakter di sekitar kata cocok), skor 3 desimal dengan bar
- [x] Jumlah hasil dan waktu pencarian
- [x] State: hasil kosong, query kosong, query hanya stopword, index belum dibuat, tombol loading
- [x] (Bonus kecil, setelah semua di atas beres) highlight kata kunci di cuplikan, dengan escape yang aman

**Selesai kalau:** mengetik query di browser menampilkan 20 hasil terurut dengan skor, dan tampilan rapi di desktop.

## Tahap 6: Rapikan
- [x] Cek semua state (kosong, error, loading) dan tampilan di lebar desktop
- [x] Cek performa: waktu start server, waktu pencarian pada dataset penuh, pemakaian memori
- [x] Cek keamanan dasar: query berisi `<script>` tampil sebagai teks biasa
- [x] Rapikan kode dan komentar (setiap rumus ada komentar singkat)
- [x] Tulis `README.md`: cara instalasi, cara menjalankan, penjelasan singkat alur dan rumus
- [x] Jalankan seluruh tes sekali lagi

**Selesai kalau:** semua kriteria di PRD bagian 11 terpenuhi dari awal sampai akhir tanpa error.

---

## Perubahan Desain v2 (lihat docs/perubahan.md)
- [x] Bagian 0: Sinkronkan dokumen
- [x] Bagian 1: Fondasi visual
- [x] Bagian 2: Beranda
- [x] Bagian 3: Halaman hasil
- [x] Bagian 4: Animasi
- [x] Bagian 5: Cek akhir

## Perubahan Desain v3 (lihat docs/perubahan-v3.md)
- [x] Bagian 0: Sinkronkan dokumen
- [x] Bagian 1: Logo
- [x] Bagian 2: Tema gelap/terang
- [x] Bagian 3: 20 hasil
- [x] Bagian 4: Jarum piringan
- [x] Bagian 5: Cek akhir

## Perubahan v4: Mode Cari (lihat docs/perubahan-v4.md)
- [x] Bagian 0: Sinkronkan dokumen
- [x] Bagian 1: Preprocessing tanpa stopword
- [x] Bagian 2: Index judul dan artis
- [x] Bagian 3: Pencarian per mode
- [x] Bagian 4: Tampilan mode
- [x] Bagian 5: Cek akhir

---

## Setelah Selesai (opsional, hanya jika user meminta)
- [ ] Tahap 7: BM25 sebagai pembanding skor. Tanya user dulu cara menampilkannya. Cosine TF-IDF tetap metode utama.
