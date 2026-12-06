"""Skrip offline untuk membangun indeks pencarian LyricSearch.

Alur offline (sesuai PRD bagian 5):
1. Baca CSV, buang baris dengan lirik kosong dan lirik duplikat eksak.
2. Preprocessing setiap lirik memakai preprocessing.preprocess().
3. Hitung TF setiap kata di setiap lagu, serta df setiap kata di korpus.
4. Hitung IDF = log10((1 + N) / (1 + df(t))) dan bobot TF-IDF = TF * IDF.
5. Hitung panjang vektor ||d|| = akar(jumlah bobot^2) setiap lagu.
6. Bangun inverted index hemat memori memakai array('I') dan array('f').
7. Simpan seluruh indeks dan metadata ke data/index.pkl.
"""

from array import array
from collections import Counter
import csv
import math
import os
import pickle
import time

import config
from preprocessing import preprocess

_UNSET = object()


def load_documents(csv_path=None, max_docs=_UNSET):
    """Membaca dataset CSV lagu dan membersihkan data sebelum diindeks.

    Aturan pembersihan (sesuai PRD bagian 2):
    - Hanya memakai kolom artist, song, dan text (kolom link diabaikan).
    - Membuang baris yang liriknya kosong.
    - Membuang baris dengan lirik yang sama persis (menyimpan kemunculan pertama).
    - Menghormati batas MAX_DOCS (None berarti memuat semua lagu).

    Mengembalikan tuple (documents, stats):
    - documents: list of dict berisi keys 'artist', 'song', dan 'lyrics'
    - stats: dict ringkasan jumlah baris awal, kosong, duplikat, dan bersih
    """
    if csv_path is None:
        csv_path = config.CSV_PATH
    if max_docs is _UNSET:
        max_docs = config.MAX_DOCS

    if not os.path.isfile(csv_path):
        raise FileNotFoundError(
            f"File dataset tidak ditemukan di: {csv_path}"
        )

    documents = []
    # Menyimpan lirik yang sudah pernah muncul untuk mendeteksi duplikat eksak.
    # Karena referensi string sama dengan yang disimpan di documents, memori tetap hemat.
    seen_lyrics = set()

    total_rows = 0
    empty_count = 0
    duplicate_count = 0

    with open(csv_path, mode="r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            total_rows += 1

            artist = (row.get("artist") or "").strip()
            song = (row.get("song") or "").strip()
            lyrics = (row.get("text") or "").strip()

            # Buang baris dengan lirik kosong
            if not lyrics:
                empty_count += 1
                continue

            # Buang baris dengan lirik yang sama persis (simpan yang pertama)
            if lyrics in seen_lyrics:
                duplicate_count += 1
                continue

            seen_lyrics.add(lyrics)
            documents.append(
                {
                    "artist": artist,
                    "song": song,
                    "lyrics": lyrics,
                }
            )

            # Berhenti lebih awal jika batas MAX_DOCS sudah tercapai
            if max_docs is not None and len(documents) >= max_docs:
                break

    stats = {
        "total_rows": total_rows,
        "empty_count": empty_count,
        "duplicate_count": duplicate_count,
        "clean_count": len(documents),
    }
    return documents, stats


def check_lyrics_completeness(documents):
    """Memeriksa indikasi apakah lirik di dataset utuh atau terpotong '...'.

    Mengembalikan dict berisi jumlah & persentase lirik yang berakhir '...',
    serta panjang karakter minimum, rata-rata, dan maksimum.
    """
    if not documents:
        return {
            "ends_with_ellipsis_count": 0,
            "ends_with_ellipsis_ratio": 0.0,
            "min_length": 0,
            "avg_length": 0.0,
            "max_length": 0,
        }

    ends_with_ellipsis_count = 0
    total_length = 0
    min_length = None
    max_length = 0

    for doc in documents:
        lyrics = doc["lyrics"]
        length = len(lyrics)
        total_length += length

        if min_length is None or length < min_length:
            min_length = length
        if length > max_length:
            max_length = length

        if lyrics.endswith("...") or lyrics.endswith("…"):
            ends_with_ellipsis_count += 1

    doc_count = len(documents)
    return {
        "ends_with_ellipsis_count": ends_with_ellipsis_count,
        "ends_with_ellipsis_ratio": ends_with_ellipsis_count / doc_count,
        "min_length": min_length,
        "avg_length": total_length / doc_count,
        "max_length": max_length,
    }


def compute_tf(term_freq, total_tokens):
    """Menghitung Term Frequency (TF) suatu kata dalam satu dokumen.

    Rumus (slide dosen, PRD bagian 6):
        TF(t, d) = f(t, d) / jumlah seluruh token di dokumen d
    """
    if total_tokens <= 0:
        return 0.0
    return term_freq / total_tokens


def compute_idf(num_docs, doc_freq):
    """Menghitung Inverse Document Frequency (IDF) suatu kata di korpus.

    Rumus (slide dosen, PRD bagian 6):
        IDF(t) = log10((1 + N) / (1 + df(t)))
    Catatan: jika kata muncul di semua dokumen (df == N), IDF = log10(1) = 0.0.
    """
    return math.log10((1 + num_docs) / (1 + doc_freq))


def compute_tfidf(tf, idf):
    """Menghitung bobot TF-IDF suatu kata dalam dokumen.

    Rumus (slide dosen, PRD bagian 6):
        TFIDF(t, d) = TF(t, d) * IDF(t)
    """
    return tf * idf


def compute_vector_norm(weights):
    """Menghitung panjang vektor (Euclidean norm) suatu dokumen atau query.

    Rumus (slide dosen, PRD bagian 6):
        ||d|| = akar(jumlah bobot^2)
    """
    return math.sqrt(sum(weight * weight for weight in weights))


def build_inverted_index(tokenized_docs, num_docs, min_df=None):
    """Membangun inverted index, nilai IDF, dan panjang vektor ||d||.

    Parameter:
    - tokenized_docs: iterable yang menghasilkan daftar token (list[str]) per dokumen
    - num_docs: jumlah seluruh dokumen N (sebelum penyaringan MIN_DF)
    - min_df: minimal jumlah dokumen agar kata masuk index (default: config.MIN_DF)

    Struktur hemat memori:
    - inverted_index[term] = (array('I', doc_ids), array('f', weights))
      Memakai 4 byte int + 4 byte float per entri (jauh lebih kecil dari list of tuple).
    - doc_norms = array('d') berisi ||d|| untuk setiap doc_id 0..N-1.

    Mengembalikan dict berisi:
    - inverted_index, idf, doc_norms, num_docs, total_postings, filtered_terms
    """
    if min_df is None:
        min_df = config.MIN_DF

    # Pass 1: kumpulkan pasangan (doc_id, tf) sementara per kata.
    # Jumlah entri pada temp_ids[term] otomatis sama dengan df(term).
    temp_ids = {}
    temp_tfs = {}

    for doc_id, tokens in enumerate(tokenized_docs):
        total_tokens = len(tokens)
        # Lagu dengan 0 token setelah preprocessing dilewati (||d|| tetap 0.0)
        if total_tokens == 0:
            continue

        term_counts = Counter(tokens)
        for term, freq in term_counts.items():
            # TF selalu dibagi total_tokens sebelum penyaringan MIN_DF (PRD bagian 6)
            tf_val = compute_tf(freq, total_tokens)
            ids_arr = temp_ids.get(term)
            if ids_arr is None:
                ids_arr = array("I")
                tfs_arr = array("f")
                temp_ids[term] = ids_arr
                temp_tfs[term] = tfs_arr
            else:
                tfs_arr = temp_tfs[term]

            ids_arr.append(doc_id)
            tfs_arr.append(tf_val)

    # Pass 2: saring kata langka (df < min_df), hitung IDF & bobot TF-IDF,
    # lalu akumulasikan jumlah kuadrat bobot untuk menghitung ||d|| tiap lagu.
    doc_norm_sq = array("d", [0.0]) * num_docs
    inverted_index = {}
    idf_map = {}
    total_postings = 0
    filtered_terms = 0

    for term in list(temp_ids.keys()):
        doc_ids = temp_ids.pop(term)
        values = temp_tfs.pop(term)
        df_val = len(doc_ids)

        # Penyaringan kata langka sesuai MIN_DF (prinsip Luhn di PRD bagian 6)
        if df_val < min_df:
            filtered_terms += 1
            continue

        idf_val = compute_idf(num_docs, df_val)
        idf_map[term] = idf_val

        # Ubah array TF menjadi array bobot TF-IDF di tempat agar hemat memori
        for i in range(df_val):
            weight = compute_tfidf(values[i], idf_val)
            values[i] = weight
            doc_norm_sq[doc_ids[i]] += weight * weight

        inverted_index[term] = (doc_ids, values)
        total_postings += df_val

    # Panjang vektor ||d|| = akar(jumlah bobot^2) untuk setiap dokumen
    doc_norms = array("d", (math.sqrt(sq) for sq in doc_norm_sq))

    return {
        "inverted_index": inverted_index,
        "idf": idf_map,
        "doc_norms": doc_norms,
        "num_docs": num_docs,
        "total_postings": total_postings,
        "filtered_terms": filtered_terms,
    }


def save_index(index_payload, index_path=None):
    """Menyimpan seluruh data indeks dan metadata ke file pickle (data/index.pkl)."""
    if index_path is None:
        index_path = config.INDEX_PATH

    parent_dir = os.path.dirname(index_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    with open(index_path, mode="wb") as out_file:
        pickle.dump(index_payload, out_file, protocol=pickle.HIGHEST_PROTOCOL)

    return os.path.getsize(index_path)


def format_file_size(size_bytes):
    """Memformat ukuran file dalam byte menjadi teks yang mudah dibaca (KB/MB)."""
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    if size_bytes >= 1024:
        return f"{size_bytes / 1024:.2f} KB"
    return f"{size_bytes} B"


def print_build_summary(
    stats,
    index_result,
    file_size_bytes,
    load_elapsed,
    index_elapsed,
    save_elapsed,
    total_elapsed,
):
    """Mencetak ringkasan lengkap hasil pembangunan indeks ke terminal."""
    print("=== Ringkasan Pembangunan Indeks LyricSearch ===")
    print(f"Baris CSV awal            : {stats['total_rows']:,}")
    print(f"Dibuang (kosong/duplikat) : {stats['empty_count']:,} / {stats['duplicate_count']:,}")
    print(f"Jumlah lagu diindeks (N)  : {index_result['num_docs']:,}")
    print(f"Pengaturan MIN_DF         : {config.MIN_DF}")
    print(f"Kata langka disaring      : {index_result['filtered_terms']:,}")
    print(f"Jumlah kata unik di index : {len(index_result['inverted_index']):,}")
    print(f"Jumlah entri (postings)   : {index_result['total_postings']:,}")
    print(
        f"Waktu proses              : {total_elapsed:.2f} detik "
        f"(muat CSV: {load_elapsed:.2f}d, preprocess+index: {index_elapsed:.2f}d, "
        f"simpan: {save_elapsed:.2f}d)"
    )
    print(f"Lokasi file indeks        : {config.INDEX_PATH}")
    print(f"Ukuran file indeks        : {format_file_size(file_size_bytes)}")


def main():
    """Menjalankan seluruh pipeline offline untuk membangun data/index.pkl."""
    total_start = time.perf_counter()

    # 1. Muat dan bersihkan dataset CSV
    load_start = time.perf_counter()
    documents, stats = load_documents()
    load_elapsed = time.perf_counter() - load_start

    # 2. Preprocessing (streaming lewat generator) + hitung TF-IDF + bangun inverted index
    index_start = time.perf_counter()
    tokenized_stream = (preprocess(doc["lyrics"]) for doc in documents)
    index_result = build_inverted_index(
        tokenized_docs=tokenized_stream,
        num_docs=len(documents),
        min_df=config.MIN_DF,
    )
    index_elapsed = time.perf_counter() - index_start

    # 3. Susun payload akhir untuk disimpan ke data/index.pkl
    artists = [doc["artist"] for doc in documents]
    songs = [doc["song"] for doc in documents]
    lyrics = [doc["lyrics"] for doc in documents]

    index_payload = {
        "inverted_index": index_result["inverted_index"],
        "idf": index_result["idf"],
        "doc_norms": index_result["doc_norms"],
        "num_docs": index_result["num_docs"],
        "artists": artists,
        "songs": songs,
        "lyrics": lyrics,
        "min_df": config.MIN_DF,
    }

    # 4. Simpan ke disk
    save_start = time.perf_counter()
    file_size_bytes = save_index(index_payload)
    save_elapsed = time.perf_counter() - save_start

    total_elapsed = time.perf_counter() - total_start

    print_build_summary(
        stats=stats,
        index_result=index_result,
        file_size_bytes=file_size_bytes,
        load_elapsed=load_elapsed,
        index_elapsed=index_elapsed,
        save_elapsed=save_elapsed,
        total_elapsed=total_elapsed,
    )


if __name__ == "__main__":
    main()
