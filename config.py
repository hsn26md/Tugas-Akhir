"""Konfigurasi terpusat untuk proyek LyricSearch.

Semua path file dan angka pengaturan diletakkan di satu tempat ini
agar mudah diubah tanpa harus mengedit file kode lain.
"""

import os

# Folder root proyek (folder tempat file config.py ini berada)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Lokasi dataset asli (CSV) dan file indeks hasil build offline
CSV_PATH = os.path.join(BASE_DIR, "data", "spotify_millsongdata.csv")
INDEX_PATH = os.path.join(BASE_DIR, "data", "index.pkl")

# Batas jumlah lagu yang diindeks (None = gunakan seluruh lagu di dataset)
MAX_DOCS = None

# Jumlah minimal dokumen (df) agar suatu kata masuk ke inverted index.
# Nilai 2 membuang kata langka yang hanya muncul di 1 lagu untuk menghemat memori.
MIN_DF = 2

# Jumlah hasil pencarian teratas yang ditampilkan ke pengguna
TOP_K = 20

# Panjang maksimal cuplikan (snippet) lirik yang ditampilkan di setiap kartu hasil
SNIPPET_LENGTH = 200

# Panjang maksimal teks query pencarian dari pengguna (karakter)
MAX_QUERY_LENGTH = 200

