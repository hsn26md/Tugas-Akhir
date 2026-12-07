# AGENTS.md: Aturan Main untuk AI

Kamu membantu membangun **LyricSearch**: mesin pencari lirik lagu yang berjalan lokal, dengan skor relevansi di setiap hasil. Ini tugas mata kuliah Information Retrieval.
Sebelum mengerjakan apa pun, baca `docs/prd.md`, `docs/design.md`, dan `docs/plan.md`.

## Cara Kerja
- Kerjakan **satu tahap** dari `docs/plan.md` per permintaan. Jangan loncat ke tahap berikutnya.
- Kalau instruksi kurang jelas atau ada dua tafsiran, **tanya dulu**, jangan menebak.
- **Jangan menambah fitur** di luar PRD, sebagus apa pun idenya. Ini tugas kuliah yang sengaja dibuat sederhana. Boleh mengusulkan, tapi tanya dulu dan jangan langsung dikerjakan.
- Sebelum mengubah banyak file, jelaskan singkat apa yang akan diubah.
- Setelah selesai: jalankan tes, centang tugas di `docs/plan.md`, lalu jelaskan cara user mengetesnya sendiri.
- Penjelasan ke user pakai bahasa Indonesia yang sederhana. User masih belajar. Kalau memakai istilah IR (TF, IDF, cosine, inverted index), jelaskan artinya singkat.

## Stack
- **Bahasa:** Python 3.10 atau lebih baru.
- **Library yang boleh dipakai hanya dua:** `flask` (halaman web lokal) dan `nltk` (hanya daftar stopword bahasa Inggris dan `PorterStemmer`).
- Selain itu pakai **library standar Python** saja (`csv`, `re`, `math`, `pickle`, `array`, `collections`, `heapq`, `time`, `unittest`, dll).
- **Tidak boleh:** pandas, numpy, scikit-learn, dan library lain. Kalau merasa butuh, **tanya user dulu**.
- Frontend: HTML (template Jinja milik Flask), CSS manual, JavaScript biasa seminimal mungkin. Yang diizinkan: switch tema (menyimpan pilihan di `localStorage`) dan perilaku kecil serupa. Gerak jarum piringan memakai CSS, bukan JavaScript. Tanpa React/Vue/Tailwind/Bootstrap. Satu-satunya sumber dari internet yang diizinkan adalah Google Fonts (Figtree) lewat tag `<link>` di `base.html`. Tidak ada script atau library dari internet. Halaman tetap harus tampil rapi tanpa internet (font cadangan sistem). Animasi memakai CSS, bukan library.
- Lokal saja, tidak ada hosting.

## Struktur Folder
```
lyricsearch/
├── app.py                  # Flask: route / dan /search
├── config.py               # semua angka pengaturan (satu-satunya tempat)
├── preprocessing.py        # case folding, cleaning, tokenisasi, stopword, stemming
├── build_index.py          # dijalankan SEKALI: baca CSV, preprocessing, index, simpan
├── search_engine.py        # muat index, hitung skor cosine, kembalikan hasil
├── tests/
│   ├── test_formulas.py    # tes angka dari slide dosen
│   └── test_modes.py       # tes mode cari (lirik, judul, artis)
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── results.html
│   └── error.html
├── static/
│   ├── style.css
│   ├── main.js             # opsional, kecil
│   ├── logo.svg
│   └── logo-terang.svg
├── data/
│   ├── spotify_millsongdata.csv   # dataset asli, JANGAN diubah
│   └── index.pkl                  # dibuat otomatis oleh build_index.py
├── requirements.txt
├── README.md
└── docs/
    ├── prd.md
    ├── design.md
    └── plan.md
```
File atau folder baru harus mengikuti struktur ini. Kalau perlu menambah, tanya dulu.

## Aturan Rumus (WAJIB, ikuti slide dosen, jangan diganti)
Detail lengkap ada di `docs/prd.md` bagian 6. Ringkasnya:
- `TF(t,d) = f(t,d) / jumlah seluruh token di d`
- `IDF(t) = log10((1 + N) / (1 + df(t)))`
- `bobot(t,d) = TF(t,d) x IDF(t)`
- `cosine(q,d) = (q . d) / (||q|| x ||d||)`

Dilarang: `TfidfVectorizer` atau `cosine_similarity` dari scikit-learn, IDF versi lain (`ln`, `+1`, smoothing lain), BM25 (kecuali Tahap 7 diminta user), mengganti rumus karena merasa "lebih bagus". Kalau hasil tes tidak cocok dengan angka di PRD, **perbaiki kode, jangan ubah angka tes**.

## Aturan Preprocessing (WAJIB, urutan tetap)
1. Case folding (`lower()`)
2. Cleaning: `re.sub(r"[^a-z]+", " ", teks)` (tanda baca, angka, dan apostrof menjadi spasi)
3. Tokenisasi: `split()`
4. Stopword removal (stopword bahasa Inggris NLTK) dan buang token yang panjangnya kurang dari 2 huruf
5. Stemming dengan `PorterStemmer`, pakai cache dictionary (stemmer lambat, tiap kata unik cukup di-stem sekali)

**Fungsi yang sama dipakai untuk lirik dan untuk query.** Jangan membuat dua versi.
Khusus mode Judul dan Artis, tahap 4 (stopword removal) **dilewati**. Fungsi `preprocess` menerima parameter `remove_stopwords` (bawaan `True`). Tetap satu fungsi untuk semua mode.

## Aturan Kode
- Index dibuat **offline** oleh `build_index.py`, disimpan ke `data/index.pkl`. Server Flask memuat index **satu kali saat start**. Dilarang menghitung ulang index atau melakukan preprocessing seluruh dataset di dalam request.
- Ada tiga index (lirik, judul, artis), semuanya dimuat satu kali saat server start. Mode dipilih lewat parameter `mode`; jangan menggandakan fungsi pencarian per mode, pakai logika cosine yang sama.
- Jalankan Flask dengan `use_reloader=False` dan `debug=False`. Kalau tidak, index terbaca dua kali dan memori boros.
- Hitung skor hanya untuk lagu yang memuat minimal satu kata query (lewat inverted index). Dilarang melakukan loop ke seluruh 57 ribu lagu untuk setiap query.
- Simpan index dengan struktur hemat memori (misalnya `array` dari library standar untuk daftar id dan bobot). Perhatikan ukuran, dataset ini sekitar 57 ribu lagu.
- Semua angka pengaturan (`MAX_DOCS`, `MIN_DF`, `TOP_K`, dll) ada di `config.py`. Jangan menulis angka itu di file lain.
- Output ke HTML harus aman: pakai autoescape Jinja. Kalau membuat highlight, **escape teks dulu**, baru bungkus kata yang cocok dengan `<mark>`.
- Form pencarian memakai method `GET`. Batasi panjang query sesuai `MAX_QUERY_LENGTH`.
- Nama variabel dan fungsi dalam bahasa Inggris, `snake_case`. Teks yang tampil ke user dalam bahasa Indonesia.
- Beri komentar singkat di bagian yang tidak jelas, terutama di tiap rumus. User sedang belajar dan harus bisa menjelaskan kodenya ke dosen.
- Semua tes pakai `unittest` bawaan. Tahap tidak boleh dicentang kalau tes belum lulus.

## Yang TIDAK Boleh Diubah Tanpa Izin
- File dataset `data/spotify_millsongdata.csv`
- Rumus dan angka tes di `docs/prd.md`
- Isi `docs/design.md` dan `docs/prd.md`
- Nama folder dan file pada struktur di atas

## Dilarang
- Fitur di luar PRD: akun/login, database (SQLite/MySQL), riwayat pencarian, autocomplete, "maksud kamu...?", filter tahun, halaman detail artis, daftar lagu per artis, pagination, operator Boolean (AND/OR/NOT), evaluasi precision/recall, embedding, machine learning, LLM/RAG, crawler, Docker, deploy.
- BM25, kecuali user meminta di Tahap 7 (opsional). Kalaupun dikerjakan, cosine TF-IDF tetap menjadi metode utama.
- Mengubah desain di luar `docs/design.md` (warna, font, radius, efek).
- Menghapus file atau data tanpa konfirmasi.
- Mengunduh sesuatu dari internet saat aplikasi berjalan.
- Tombol play, pemutar, sidebar, bar bawah, atau elemen palsu lain yang tampak berfungsi tapi tidak. Tampilan HP/responsif (hanya desktop, lebar minimum 1024px).
- Menggambar ulang, mengubah, atau mengganti logo di `static/logo.svg` dan `static/logo-terang.svg`.

## Cara Menjalankan (lokal)
```
pip install flask nltk
python -c "import nltk; nltk.download('stopwords')"
python build_index.py        # sekali saja, bisa beberapa menit
python app.py                # buka http://localhost:5000
python -m unittest discover tests
```
