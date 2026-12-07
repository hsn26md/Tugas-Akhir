"""Modul preprocessing teks untuk LyricSearch.

Tahap preprocessing dijalankan dengan urutan tetap (sesuai PRD dan AGENTS.md):
1. Case folding (ubah ke huruf kecil)
2. Cleaning (hapus selain huruf a-z, ganti dengan spasi)
3. Tokenisasi (pecah menjadi daftar kata berdasarkan spasi)
4. Stopword removal (buang stopword bahasa Inggris NLTK dan token < 2 huruf)
   - Khusus mode Judul dan Artis, stopword removal dilewati (remove_stopwords=False),
     tetapi token < 2 huruf tetap dibuang.
5. Stemming (ubah ke kata dasar dengan PorterStemmer memakai cache)

Satu fungsi preprocess(text, remove_stopwords=True) yang sama dipakai untuk
dokumen (lirik/judul/artis) maupun query pencarian.
"""

import re
import time

from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

# Pola regex untuk mengganti semua karakter selain huruf kecil a-z (tanda baca,
# angka, apostrof, baris baru) menjadi spasi.
_NON_ALPHA_PATTERN = re.compile(r"[^a-z]+")

# Daftar stopword bahasa Inggris dari NLTK disimpan sebagai frozenset agar
# pencarian keanggotaan cepat (O(1)).
ENGLISH_STOPWORDS = frozenset(stopwords.words("english"))

# Stemmer Porter dan cache dictionary: stemmer relatif lambat, sehingga setiap
# kata unik cukup di-stem satu kali lalu hasilnya disimpan di _STEM_CACHE.
_STEMMER = PorterStemmer()
_STEM_CACHE = {}


def case_fold(text):
    """Tahap 1: Mengubah seluruh huruf menjadi huruf kecil (lowercase)."""
    return text.lower()


def clean_text(text):
    """Tahap 2: Mengganti tanda baca, angka, apostrof, dan simbol menjadi spasi."""
    return _NON_ALPHA_PATTERN.sub(" ", text)


def tokenize(text):
    """Tahap 3: Memecah teks menjadi daftar token (kata) berdasarkan spasi."""
    return text.split()


def _filter_tokens(tokens, filter_stopwords=True):
    """Menyaring token panjang < 2 huruf, serta stopword bila filter_stopwords=True."""
    if filter_stopwords:
        return [
            token
            for token in tokens
            if len(token) >= 2 and token not in ENGLISH_STOPWORDS
        ]
    return [token for token in tokens if len(token) >= 2]


def remove_stopwords(tokens):
    """Tahap 4: Membuang stopword bahasa Inggris dan token dengan panjang < 2 huruf."""
    return _filter_tokens(tokens, filter_stopwords=True)


def stem_tokens(tokens):
    """Tahap 5: Mengubah tiap token menjadi kata dasar dengan PorterStemmer + cache."""
    stemmed = []
    cache = _STEM_CACHE
    stem_fn = _STEMMER.stem

    for token in tokens:
        root = cache.get(token)
        if root is None:
            root = stem_fn(token)
            cache[token] = root
        stemmed.append(root)

    return stemmed


def preprocess(text, remove_stopwords=True):
    """Menjalankan seluruh tahap preprocessing secara berurutan.

    Parameter:
    - text: teks input (lirik, judul, nama artis, atau query pencarian)
    - remove_stopwords: bawaan True (mode Lirik). Set False untuk mode Judul
      dan Artis agar kata pendek penting seperti 'the', 'it', 'be' tidak dibuang
      (token panjang < 2 huruf tetap dibuang dan stemming tetap dijalankan).
    """
    if not text:
        return []

    folded = case_fold(text)
    cleaned = clean_text(folded)
    tokens = tokenize(cleaned)
    filtered = _filter_tokens(tokens, filter_stopwords=remove_stopwords)
    return stem_tokens(filtered)


def preprocess_steps(text, remove_stopwords=True):
    """Menjalankan seluruh tahap preprocessing dan mengembalikan hasil tiap tahap.

    Berguna untuk menampilkan perubahan teks di setiap langkah secara transparan.
    """
    folded = case_fold(text)
    cleaned = clean_text(folded)
    tokens = tokenize(cleaned)
    filtered = _filter_tokens(tokens, filter_stopwords=remove_stopwords)
    stemmed = stem_tokens(filtered)

    return {
        "original": text,
        "case_folding": folded,
        "cleaning": cleaned,
        "tokenization": tokens,
        "stopword_removal": filtered,
        "stemming": stemmed,
    }


def _print_step_demo(title, text, max_preview_chars=220, max_preview_tokens=20):
    """Mencetak hasil perubahan teks pada setiap tahap preprocessing."""
    steps = preprocess_steps(text)
    print(f"=== {title} ===")

    orig_preview = " ".join(steps["original"].split())
    if len(orig_preview) > max_preview_chars:
        orig_preview = orig_preview[:max_preview_chars] + "..."
    print(f"0. Asli             : {orig_preview}")

    fold_preview = " ".join(steps["case_folding"].split())
    if len(fold_preview) > max_preview_chars:
        fold_preview = fold_preview[:max_preview_chars] + "..."
    print(f"1. Case folding     : {fold_preview}")

    clean_preview = " ".join(steps["cleaning"].split())
    if len(clean_preview) > max_preview_chars:
        clean_preview = clean_preview[:max_preview_chars] + "..."
    print(f"2. Cleaning         : {clean_preview}")

    toks = steps["tokenization"]
    print(
        f"3. Tokenisasi       : ({len(toks)} token) "
        f"{toks[:max_preview_tokens]}"
        f"{' ...' if len(toks) > max_preview_tokens else ''}"
    )

    filt = steps["stopword_removal"]
    print(
        f"4. Stopword removal : ({len(filt)} token) "
        f"{filt[:max_preview_tokens]}"
        f"{' ...' if len(filt) > max_preview_tokens else ''}"
    )

    stem = steps["stemming"]
    print(
        f"5. Stemming         : ({len(stem)} token) "
        f"{stem[:max_preview_tokens]}"
        f"{' ...' if len(stem) > max_preview_tokens else ''}"
    )
    print()


def run_benchmark(sample_size=1000):
    """Mengukur waktu preprocessing pada sample_size lagu dan memperkirakan total waktu."""
    from build_index import load_documents

    # Baca seluruh dataset untuk mengetahui jumlah lagu bersih sebenarnya (N)
    all_docs, stats = load_documents(max_docs=None)
    total_clean_docs = stats["clean_count"]
    sample_docs = all_docs[:sample_size]

    # Tampilkan demo per tahap pada 1 lirik asli dari dataset
    if sample_docs:
        first_song = sample_docs[0]
        _print_step_demo(
            f"Demo 1 Lirik Dataset: {first_song['song']} - {first_song['artist']}",
            first_song["lyrics"],
        )

    # Kosongkan cache stemmer sebelum benchmark agar pengukuran adil dari kondisi awal
    _STEM_CACHE.clear()

    start_time = time.perf_counter()
    total_tokens = 0
    for doc in sample_docs:
        tokens = preprocess(doc["lyrics"])
        total_tokens += len(tokens)
    elapsed = time.perf_counter() - start_time

    actual_sample = len(sample_docs)
    estimated_total = (elapsed / actual_sample) * total_clean_docs if actual_sample else 0.0

    print(f"=== Benchmark Preprocessing ({actual_sample:,} Lagu) ===")
    print(f"Jumlah lagu diuji            : {actual_sample:,}")
    print(f"Total token hasil preprocess : {total_tokens:,}")
    print(f"Kata unik di cache stemmer   : {len(_STEM_CACHE):,}")
    print(f"Waktu untuk {actual_sample:,} lagu       : {elapsed:.3f} detik")
    print(f"Total lagu bersih di dataset : {total_clean_docs:,}")
    print(
        f"Perkiraan total waktu (batas atas linier): "
        f"{estimated_total:.1f} detik (~{estimated_total / 60:.2f} menit)"
    )
    print(
        "Catatan: Waktu aktual biasanya lebih cepat dari perkiraan linier "
        "karena cache stemmer makin penuh seiring bertambahnya lagu."
    )


if __name__ == "__main__":
    _print_step_demo(
        "Demo Contoh Kalimat PRD",
        "I don't love you, running!",
    )
    run_benchmark(sample_size=1000)
