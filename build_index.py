"""Skrip offline untuk membangun indeks pencarian LyricSearch.

Tahap 1: Memuat dataset CSV, membersihkan baris kosong dan duplikat,
serta memeriksa apakah lirik di dataset utuh (tidak terpotong).
"""

import csv
import os

import config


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


def print_dataset_summary(documents, stats, completeness_info, sample_count=3):
    """Mencetak ringkasan pemuatan data dan contoh lagu ke terminal."""
    print("=== Ringkasan Dataset LyricSearch ===")
    print(f"Jumlah baris awal dibaca  : {stats['total_rows']:,}")
    print(f"Dibuang (lirik kosong)    : {stats['empty_count']:,}")
    print(f"Dibuang (lirik duplikat)  : {stats['duplicate_count']:,}")
    print(f"Jumlah lagu bersih        : {stats['clean_count']:,}")
    print()

    ratio_pct = completeness_info["ends_with_ellipsis_ratio"] * 100
    print("=== Pemeriksaan Keutuhan Lirik ===")
    print(
        f"Lirik berakhir '...'      : "
        f"{completeness_info['ends_with_ellipsis_count']:,} lagu ({ratio_pct:.2f}%)"
    )
    print(
        f"Panjang lirik (karakter)  : "
        f"min={completeness_info['min_length']:,}, "
        f"rata-rata={completeness_info['avg_length']:,.1f}, "
        f"maks={completeness_info['max_length']:,}"
    )
    print()

    print(f"=== {min(sample_count, len(documents))} Contoh Lagu ===")
    for idx, doc in enumerate(documents[:sample_count], start=1):
        lyrics = doc["lyrics"]
        # Tampilkan bagian awal dan akhir lirik agar terlihat utuh di terminal
        first_part = " ".join(lyrics[:160].split())
        last_part = " ".join(lyrics[-160:].split()) if len(lyrics) > 160 else ""

        print(f"{idx}. {doc['song']} - {doc['artist']} ({len(lyrics):,} karakter)")
        print(f"   Awal  : {first_part}")
        if last_part:
            print(f"   Akhir : {last_part}")
        print()


def main():
    """Menjalankan pemuatan dan pemeriksaan dataset (Tahap 1)."""
    documents, stats = load_documents()
    completeness_info = check_lyrics_completeness(documents)
    print_dataset_summary(documents, stats, completeness_info)


if __name__ == "__main__":
    main()
