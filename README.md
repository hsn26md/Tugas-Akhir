# LyricSearch

Mesin pencari lirik lagu lokal berbasis **Vector Space Model (TF-IDF + Cosine Similarity)** yang dibangun dengan Python dan Flask untuk tugas mata kuliah **Information Retrieval**.

Pengguna mengetik kata kunci atau potongan lirik dan memilih mode pencarian (**Lirik**, **Judul**, atau **Artis**), lalu sistem menampilkan **20 hasil paling relevan** yang diurutkan dari skor tertinggi beserta nilai relevansinya (`0.000` sampai `1.000`). Tampilan mendukung **tema gelap (bawaan) dan tema terang** dengan switch di pojok kanan atas/navbar.

---

## Persyaratan

- **Python 3.10** atau lebih baru
- Hanya 2 library eksternal: `flask` dan `nltk` (selebihnya library standar Python)
- Dataset **Spotify Million Song Dataset** (`spotify_millsongdata.csv`) dari Kaggle (`notshrirang/spotify-million-song-dataset`) yang diletakkan di `data/spotify_millsongdata.csv`

---

## Cara Instalasi

1. Pasang library yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
2. Unduh daftar stopword bahasa Inggris dari NLTK (cukup sekali):
   ```bash
   python -c "import nltk; nltk.download('stopwords')"
   ```
3. Pastikan file dataset berada di:
   ```text
   data/spotify_millsongdata.csv
   ```

---

## Cara Menjalankan

1. **Bangun indeks offline** (dijalankan sekali saja, sekitar ~40 detik untuk seluruh dataset):
   ```bash
   python build_index.py
   ```
   Skrip ini akan menghasilkan `data/index.pkl` dan mencetak ringkasan jumlah lagu, jumlah kata unik, jumlah entri indeks, waktu proses, serta ukuran file.

2. **Jalankan server web lokal:**
   ```bash
   python app.py
   ```
   Buka browser desktop (lebar minimum `1024px`) dan kunjungi `http://127.0.0.1:5000`. Font `Figtree` dimuat dari Google Fonts lewat tag `<link>`, dan halaman tetap tampil rapi dengan font cadangan sistem saat tanpa koneksi internet.

3. **Jalankan unit test:**
   ```bash
   python -m unittest discover tests -v
   ```

---

## Alur Sistem

### 1. Tahap Offline (`build_index.py`)
1. Membaca `data/spotify_millsongdata.csv` memakai modul standar `csv` (kolom `artist`, `song`, dan `text`; kolom `link` diabaikan).
2. Membuang baris dengan lirik kosong dan lirik duplikat eksak (menyimpan kemunculan pertama).
3. Membangun **tiga indeks** memakai rumus TF-IDF dan `||d||` yang sama (`build_index.py`):
   - **Lirik:** dokumen = lirik tiap lagu (`remove_stopwords=True`, menyaring kata langka `df < MIN_DF`).
   - **Judul:** dokumen = judul tiap lagu (`remove_stopwords=False`, `min_df=1`).
   - **Artis:** dokumen = nama artis unik + jumlah lagunya (`remove_stopwords=False`, `min_df=1`).
4. Menyimpan ketiga **inverted index** (`kata -> (daftar id, daftar bobot)`) memakai `array('I')` dan `array('f')` beserta metadata ke `data/index.pkl`. Jalankan ulang `python build_index.py` setiap kali dataset atau struktur indeks berubah.

### 2. Tahap Online (`search_engine.py` & `app.py`)
1. Server Flask memuat ketiga indeks dari `data/index.pkl` **satu kali saat start** (`debug=False`, `use_reloader=False`).
2. Pengguna memilih mode (`lirik`, `judul`, atau `artis`) dan mengetik query; mode menentukan indeks yang dipakai serta apakah stopword removal diaktifkan.
3. Sistem menghitung bobot `TF-IDF` query memakai `IDF` dari korpus mode aktif (kata yang tidak dikenal diabaikan).
4. Lewat *inverted index*, sistem mengumpulkan *dot product* **hanya** untuk dokumen yang memuat minimal satu kata query (tidak me-loop seluruh dokumen).
5. Sistem menghitung *cosine similarity* memakai satu fungsi bersama, mengurutkan hasil, mengambil 20 teratas, membuat cuplikan/highlight aman (di-escape sebelum `<mark>`), lalu menampilkannya ke halaman web.

---

## Tahap Preprocessing (`preprocessing.py`)

Fungsi `preprocess(text)` dipakai untuk **lirik lagu maupun query pencarian** dengan urutan tetap:
1. **Case folding:** mengubah semua huruf menjadi huruf kecil (`lower()`).
2. **Cleaning:** mengganti tanda baca, angka, apostrof, dan simbol (`[^a-z]+`) menjadi spasi.
3. **Tokenisasi:** memecah teks menjadi daftar kata berdasarkan spasi (`split()`).
4. **Stopword removal:** membuang kata umum bahasa Inggris (daftar stopword NLTK) dan kata yang panjangnya kurang dari 2 huruf.
5. **Stemming:** mengubah kata ke bentuk dasarnya dengan `PorterStemmer` memakai *cache dictionary* agar tiap kata unik hanya di-stem sekali.

---

## Rumus Information Retrieval

Seluruh rumus mengikuti materi kuliah (*slide* dosen):

| Besaran | Rumus | Penjelasan Singkat |
|---|---|---|
| **TF** | $\text{TF}(t, d) = \frac{f(t, d)}{\text{jumlah seluruh token di } d}$ | Proporsi kemunculan kata $t$ dalam lagu $d$ setelah preprocessing. |
| **IDF** | $\text{IDF}(t) = \log_{10}\left(\frac{1 + N}{1 + \text{df}(t)}\right)$ | Mengukur kelangkaan kata $t$ di seluruh korpus ($N$ = total lagu, $\text{df}(t)$ = jumlah lagu yang memuat kata $t$). |
| **Bobot TF-IDF** | $w(t, d) = \text{TF}(t, d) \times \text{IDF}(t)$ | Bobot pentingnya kata $t$ bagi lagu $d$. |
| **Dot Product** | $q \cdot d = \sum_{t} w(t, q) \times w(t, d)$ | Jumlah hasil kali bobot kata yang sama antara query dan lagu. |
| **Panjang Vektor** | $\|d\| = \sqrt{\sum_{t} w(t, d)^2}$ | Panjang vektor dokumen (dan $\|q\|$ untuk query) sebagai faktor normalisasi. |
| **Cosine Similarity** | $\cos(q, d) = \frac{q \cdot d}{\|q\| \times \|d\|}$ | Skor kemiripan sudut antara query dan lagu (rentang `0` sampai `1`). |

---

## Pengaturan (`config.py`)

Semua path dan angka pengaturan dipusatkan di `config.py`:

| Konstanta | Nilai Default | Keterangan |
|---|---|---|
| `CSV_PATH` | `data/spotify_millsongdata.csv` | Lokasi dataset asli |
| `INDEX_PATH` | `data/index.pkl` | Lokasi file indeks hasil build offline |
| `MAX_DOCS` | `None` | Batas jumlah lagu (`None` = semua lagu) |
| `MIN_DF` | `2` | Minimal jumlah lagu agar kata masuk ke indeks |
| `TOP_K` | `20` | Jumlah hasil pencarian teratas yang ditampilkan |
| `SNIPPET_LENGTH` | `200` | Panjang karakter cuplikan lirik per hasil |
| `MAX_QUERY_LENGTH` | `200` | Batas maksimal panjang karakter query |

---

## Struktur Folder

```text
├── app.py                  # Server Flask (route / dan /search)
├── config.py               # Semua path dan angka pengaturan
├── preprocessing.py        # 5 tahap preprocessing teks (lirik & query)
├── build_index.py          # Build indeks TF-IDF offline -> data/index.pkl
├── search_engine.py        # Pencarian online berbasis Cosine Similarity
├── tests/
│   ├── test_formulas.py    # Unit test rumus slide dosen, preprocessing, & web
│   └── test_modes.py       # Unit test mode cari (lirik, judul, artis)
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── results.html
│   └── error.html
├── static/
│   ├── style.css
│   ├── main.js
│   ├── logo.svg
│   └── logo-terang.svg
├── data/
│   ├── spotify_millsongdata.csv
│   └── index.pkl
├── requirements.txt
├── README.md
└── docs/
    ├── prd.md
    ├── design.md
    └── plan.md
```
