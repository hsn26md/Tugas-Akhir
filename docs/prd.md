# PRD: LyricSearch (Mesin Pencari Lirik dengan Skor Relevansi)

## 1. Tujuan
Membuat mesin pencari sederhana ala Google untuk dataset lirik lagu. Pengguna mengetik kata kunci, sistem menampilkan lagu yang paling relevan **diurutkan dari skor tertinggi**, dan setiap hasil menampilkan **nilai relevansinya**.

Ini tugas mata kuliah Information Retrieval. Tujuannya bukan membuat produk, melainkan menerapkan materi kuliah dengan benar: preprocessing, inverted index, TF-IDF, Vector Space Model, dan cosine similarity. Jalan lokal (tanpa hosting) dengan Python + Flask.

## 2. Dataset
- **Spotify Million Song Dataset** (Kaggle, `notshrirang/spotify-million-song-dataset`), berkas `spotify_millsongdata.csv`, sekitar 75 MB.
- Kolom: `artist`, `song`, `link`, `text` (lirik). Bahasa Inggris.
- Satu lagu = satu **dokumen**. Seluruh lagu dipakai (`MAX_DOCS = None`), dengan opsi membatasi lewat `config.py` kalau komputer berat.
- Pembersihan sebelum diindeks: buang baris yang liriknya kosong, dan buang baris dengan lirik yang sama persis (simpan yang pertama).
- Kolom `link` tidak dipakai.
- Lirik harus diperiksa utuh (pratinjau Kaggle terlihat terpotong dengan "..."). Kalau ternyata benar-benar terpotong di CSV, **tanya user** sebelum lanjut.

## 3. Pengguna
Satu jenis pengguna: siapa saja yang membuka halaman lokal. Tidak ada login, tidak ada akun.

## 4. Fitur

### Wajib
- Kotak pencarian (halaman beranda dan halaman hasil).
- Query diproses dengan preprocessing yang sama seperti dokumen.
- Skor relevansi (cosine similarity, 0 sampai 1) dihitung untuk setiap lagu yang memuat minimal satu kata query.
- Hasil diurutkan dari skor tertinggi, tampil **10 teratas**. Setiap hasil menampilkan: judul lagu, artis, cuplikan lirik, skor relevansi.
- Jumlah lagu yang cocok ditampilkan ("Sekitar N hasil") beserta waktu pencarian.
- Pesan yang ramah untuk: hasil kosong, query kosong, query yang semuanya stopword, dan index belum dibuat.

### Bonus kecil (kerjakan hanya setelah semua yang wajib beres)
- Highlight kata kunci di cuplikan lirik.

### Opsional (hanya jika user meminta, di Tahap 7)
- BM25 sebagai pembanding. Tidak menggantikan cosine TF-IDF.

## 5. Alur Sistem

**Offline (dijalankan sekali: `python build_index.py`)**
1. Baca CSV, buang baris kosong dan duplikat.
2. Preprocessing setiap lirik: case folding, cleaning, tokenisasi, stopword removal, stemming.
3. Hitung TF setiap kata di setiap lagu, dan df setiap kata di seluruh lagu.
4. Hitung IDF setiap kata, lalu bobot TF-IDF setiap kata di setiap lagu.
5. Hitung panjang vektor `||d||` setiap lagu.
6. Bangun **inverted index**: kata -> daftar (id lagu, bobot).
7. Simpan semua (index, `||d||`, N, metadata artis, judul, lirik) ke `data/index.pkl`.

**Online (setiap pencarian)**
1. Pengguna mengetik query.
2. Query diproses dengan fungsi preprocessing yang sama.
3. Hitung bobot TF-IDF untuk setiap kata query (memakai IDF dari korpus).
4. Untuk setiap kata query yang ada di index, ambil daftar lagunya dan kumpulkan dot product per lagu.
5. Hitung cosine, urutkan, ambil 10 teratas.
6. Tampilkan hasil.

## 6. Rumus (WAJIB sama dengan slide dosen)

| Besaran | Rumus |
|---|---|
| TF | `TF(t,d) = f(t,d) / jumlah seluruh token di dokumen d` |
| IDF | `IDF(t) = log10((1 + N) / (1 + df(t)))` |
| Bobot | `TFIDF(t,d) = TF(t,d) x IDF(t)` |
| Dot product | `q . d = jumlah dari (bobot q(t) x bobot d(t))` untuk setiap kata t |
| Panjang vektor | `||d|| = akar(jumlah bobot^2)` |
| Cosine | `cos(q,d) = (q . d) / (||q|| x ||d||)` |

Keterangan:
- `N` = jumlah seluruh lagu yang diindeks. `df(t)` = jumlah lagu yang memuat kata `t`.
- "Jumlah seluruh token" dihitung **setelah preprocessing** (sudah tanpa stopword dan sudah di-stem).
- Vektor query dihitung dengan rumus yang sama: TF dari kata-kata query, IDF dari korpus. Kata query yang tidak ada di index diabaikan.
- **Penyaringan kata langka (`MIN_DF`, default 2):** saat membangun index, kata yang muncul di kurang dari `MIN_DF` lagu tidak dimasukkan ke index (hemat memori; sejalan dengan prinsip Luhn di modul). `N` tetap jumlah seluruh lagu, dan TF tetap dibagi jumlah token **sebelum** penyaringan ini. Rumus-rumus di atas tidak berubah, dan `MIN_DF = 1` berarti tidak ada kata yang dibuang. Tes rumus memanggil fungsi rumus langsung sehingga tidak terpengaruh.
- Kata yang muncul di semua lagu punya IDF 0. Itu normal dan bukan error.
- Lagu dengan 0 token setelah preprocessing tidak mendapat skor (hindari pembagian dengan nol). Query dengan `||q|| = 0` menghasilkan hasil kosong.
- Urutan: skor menurun, kalau sama maka id lagu menaik.
- Skor tampil sebagai angka 0 sampai 1 dengan 3 desimal (misalnya `0.482`), bukan persen.

## 7. Halaman

| Halaman | Route | Keterangan |
|---|---|---|
| Beranda | `GET /` | Logo, kotak cari besar di tengah, keterangan jumlah lagu yang diindeks |
| Hasil | `GET /search?q=...` | Kotak cari di atas, daftar 10 hasil, jumlah hasil dan waktu |
| Error | (otomatis) | Pesan jika index belum dibuat |

Detail tampilan ada di `docs/design.md`.

## 8. Aturan Perilaku
- Query kosong atau hanya spasi: kembali ke beranda, tidak mencari.
- Query lebih panjang dari `MAX_QUERY_LENGTH` dipotong.
- Query yang setelah preprocessing tidak punya kata yang dikenal: tampil pesan "tidak ada hasil", bukan error.
- Cuplikan lirik: sekitar `SNIPPET_LENGTH` karakter, diambil di sekitar kata query pertama yang cocok. Kalau tidak ada, ambil dari awal lirik. Spasi dan baris baru dirapikan.
- Index tidak ada saat server dijalankan: tampil halaman error yang menyuruh menjalankan `python build_index.py`.

## 9. Titik Uji (angka dari slide, wajib lulus di `tests/test_formulas.py`)

**Tes 1: TF-IDF** (slide "Latihan TF-IDF", N = 3). Token diberikan langsung ke fungsi rumus (tanpa preprocessing). Untuk D3, kata "kecerdikannya" ditulis `cerdik` sesuai hasil stemming di slide.

| Dokumen | Token |
|---|---|
| D1 | kancil, menipu, buaya, di, sungai (5 kata) |
| D2 | anak, anak, melihat, buaya, sedang, berjemur, di, sungai (8 kata) |
| D3 | kancil, menggunakan, cerdik, mengalahkan, buaya (5 kata) |

| Kata | df | IDF | TF d1 | TF d2 | TF d3 |
|---|---|---|---|---|---|
| kancil | 2 | 0.124 | 0.2 | 0 | 0.2 |
| buaya | 3 | 0 | 0.2 | 0.125 | 0.2 |
| sungai | 2 | 0.124 | 0.2 | 0.125 | 0 |
| anak | 1 | 0.301 | 0 | 0.25 | 0 |
| cerdik | 1 | 0.301 | 0 | 0 | 0.2 |

Contoh TF-IDF: kancil d1 = 0.024, sungai d2 = 0.015, anak d2 = 0.075, cerdik d3 = 0.06. Toleransi tes: 0.002 (slide membulatkan angkanya).

**Tes 2: Cosine** (slide "Latihan Cosine"). Vektor (cerita, kancil, buaya), query Q = (2, 1, 2), `||Q|| = 3`.

| Dokumen | Vektor | `||D||` | Q . D | Cosine |
|---|---|---|---|---|
| D1 | (1, 2, 2) | 3 | 8 | 0.889 |
| D2 | (4, 2, 4) | 6 | 18 | 1.000 |
| D3 | (0, 3, 4) | 5 | 11 | **0.733** |
| D4 | (6, 0, 0) | 6 | 12 | 0.667 |

Urutan yang benar: D2, D1, D3, D4.

> Catatan: slide dosen menulis `11/15 = 0.773` untuk D3. Itu salah ketik, 11/15 = 0.7333. Tes memakai **0.733**. Urutan peringkat tidak berubah.

**Tes 3: Preprocessing.** Contoh kalimat melewati kelima tahap dengan hasil yang bisa diperiksa mata (misalnya `"I don't love you, running!"` menjadi token tanpa stopword dan berbentuk kata dasar).

## 10. Di Luar Cakupan
Akun/login, database server atau SQLite, riwayat pencarian, autocomplete, "maksud kamu...?", filter (artis/tahun), pagination, operator Boolean, evaluasi precision/recall/MAP, embedding, machine learning, LLM/RAG, crawler, hosting/deploy, aplikasi mobile, multi-bahasa. BM25 hanya jika diminta di Tahap 7.

Kalau rubrik penilaian dosen nanti menyebut hal di luar daftar ini (misalnya evaluasi), tanyakan ke user dulu. Jangan menambah sendiri.

## 11. Kriteria Selesai
- `python build_index.py` selesai tanpa error dan mencetak ringkasan (jumlah lagu, jumlah kata unik, waktu, ukuran file).
- `python -m unittest discover tests` lulus semua.
- Mencari "love", "broken heart", atau satu kata unik menampilkan hasil terurut dengan skor yang menurun.
- Waktu pencarian tipikal di bawah 1 detik pada dataset penuh.
- Tampilan rapi di desktop dan HP sesuai `docs/design.md`.
- User bisa menjelaskan setiap rumus dan setiap tahap preprocessing di kodenya ke dosen.
