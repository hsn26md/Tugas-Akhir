"""Mesin pencari online LyricSearch berbasis Vector Space Model & Cosine Similarity.

Alur online (sesuai PRD bagian 5):
1. Potong query sesuai MAX_QUERY_LENGTH dan proses dengan preprocessing.preprocess().
2. Hitung vektor bobot TF-IDF query (TF dari query, IDF dari korpus).
3. Untuk setiap kata query yang ada di inverted index, kumpulkan dot product (q . d)
   hanya pada lagu-lagu yang memuat minimal satu kata query.
4. Hitung cosine(q, d) = (q . d) / (||q|| * ||d||).
5. Urutkan hasil (skor menurun, jika sama maka id lagu menaik) dan ambil top_k teratas.
"""

import heapq
import os
import pickle
import time

from build_index import compute_tf, compute_tfidf, compute_vector_norm
import config
from preprocessing import preprocess

# Cache instance engine agar pemanggilan fungsi modul search() hanya memuat index sekali
_DEFAULT_ENGINE = None


def compute_dot_product(query_vector, doc_vector):
    """Menghitung dot product (q . d) antara dua vektor bobot.

    Rumus (slide dosen, PRD bagian 6):
        q . d = jumlah dari (bobot q(t) * bobot d(t)) untuk setiap kata t

    Mendukung dua bentuk input:
    - dict {term: weight}
    - urutan angka (list/tuple) dengan panjang yang sama
    """
    if isinstance(query_vector, dict) and isinstance(doc_vector, dict):
        # Iterasi pada dict yang lebih kecil agar lebih cepat
        if len(query_vector) <= len(doc_vector):
            return sum(
                q_w * doc_vector.get(term, 0.0)
                for term, q_w in query_vector.items()
            )
        return sum(
            query_vector.get(term, 0.0) * d_w
            for term, d_w in doc_vector.items()
        )

    if len(query_vector) != len(doc_vector):
        raise ValueError("Panjang vektor query dan dokumen harus sama.")

    return sum(q_w * d_w for q_w, d_w in zip(query_vector, doc_vector))


def compute_cosine_similarity(dot_product, query_norm, doc_norm):
    """Menghitung cosine similarity dari dot product dan panjang kedua vektor.

    Rumus (slide dosen, PRD bagian 6):
        cos(q, d) = (q . d) / (||q|| * ||d||)

    Jika ||q|| == 0 atau ||d|| == 0, mengembalikan 0.0 (hindari pembagian dengan nol).
    """
    if query_norm <= 0.0 or doc_norm <= 0.0:
        return 0.0

    score = dot_product / (query_norm * doc_norm)
    # Jaga rentang [0.0, 1.0] dari selisih kecil pembulatan floating-point 32-bit
    return min(1.0, max(0.0, score))


def compute_cosine_between_vectors(query_vector, doc_vector):
    """Menghitung cosine similarity langsung dari dua vektor bobot (dict atau list/tuple)."""
    q_weights = query_vector.values() if isinstance(query_vector, dict) else query_vector
    d_weights = doc_vector.values() if isinstance(doc_vector, dict) else doc_vector

    q_norm = compute_vector_norm(q_weights)
    d_norm = compute_vector_norm(d_weights)
    dot = compute_dot_product(query_vector, doc_vector)
    return compute_cosine_similarity(dot, q_norm, d_norm)


def rank_documents(doc_scores, top_k=None):
    """Mengurutkan daftar (doc_id, score) dan mengambil top_k teratas.

    Aturan urutan (PRD bagian 6):
    - Skor menurun (tertinggi di atas)
    - Jika skor sama persis, id lagu menaik (id lebih kecil di atas)
    """
    if top_k is None:
        top_k = config.TOP_K

    if top_k <= 0 or not doc_scores:
        return []

    # heapq.nsmallest bekerja dalam O(M log K) dengan kunci (-score, doc_id)
    return heapq.nsmallest(
        top_k,
        doc_scores,
        key=lambda item: (-item[1], item[0]),
    )


class SearchEngine:
    """Mesin pencari yang menyimpan indeks di memori dan melayani query online."""

    def __init__(self, index_data):
        self.inverted_index = index_data["inverted_index"]
        self.idf = index_data["idf"]
        self.doc_norms = index_data["doc_norms"]
        self.num_docs = index_data["num_docs"]
        self.artists = index_data["artists"]
        self.songs = index_data["songs"]
        self.lyrics = index_data["lyrics"]

    @classmethod
    def from_file(cls, index_path=None):
        """Memuat file indeks pickle (data/index.pkl) satu kali dari disk."""
        if index_path is None:
            index_path = config.INDEX_PATH

        if not os.path.isfile(index_path):
            raise FileNotFoundError(
                f"Indeks belum dibuat ({index_path}). "
                f"Jalankan 'python build_index.py' dulu."
            )

        with open(index_path, mode="rb") as index_file:
            index_data = pickle.load(index_file)

        return cls(index_data)

    def build_query_vector(self, query_tokens):
        """Menghitung vektor bobot TF-IDF query dan panjang vektornya ||q||.

        Aturan (PRD bagian 6):
        - TF(t, q) = f(t, q) / jumlah seluruh token di query (setelah preprocessing).
        - IDF(t) diambil dari korpus.
        - Kata query yang tidak ada di index diabaikan.
        """
        total_tokens = len(query_tokens)
        if total_tokens == 0:
            return {}, 0.0

        term_counts = {}
        for token in query_tokens:
            term_counts[token] = term_counts.get(token, 0) + 1

        query_weights = {}
        for term, freq in term_counts.items():
            # Abaikan kata yang tidak ada di inverted index korpus
            idf_val = self.idf.get(term)
            if idf_val is None:
                continue
            tf_val = compute_tf(freq, total_tokens)
            query_weights[term] = compute_tfidf(tf_val, idf_val)

        query_norm = compute_vector_norm(query_weights.values())
        return query_weights, query_norm

    def search(self, query, top_k=None):
        """Mencari lagu yang paling relevan terhadap teks query.

        Mengembalikan dict:
        - query: teks query yang sudah dirapikan & dibatasi MAX_QUERY_LENGTH
        - query_tokens: daftar token hasil preprocessing
        - results: list of dict {'id', 'title', 'artist', 'lyrics', 'score'}
        - total_matches: jumlah seluruh lagu yang cocok (skor > 0)
        - elapsed_time: lama pencarian dalam detik
        - status: 'ok', 'empty_query', 'stopwords_only', atau 'no_results'
        """
        start_time = time.perf_counter()

        if top_k is None:
            top_k = config.TOP_K

        # Batasi panjang query sesuai MAX_QUERY_LENGTH (PRD bagian 8)
        raw_query = (query or "").strip()[: config.MAX_QUERY_LENGTH]
        if not raw_query:
            return {
                "query": "",
                "query_tokens": [],
                "results": [],
                "total_matches": 0,
                "elapsed_time": time.perf_counter() - start_time,
                "status": "empty_query",
            }

        # Tahap 2 (online): preprocessing query dengan fungsi yang sama seperti lirik
        query_tokens = preprocess(raw_query)
        if not query_tokens:
            return {
                "query": raw_query,
                "query_tokens": [],
                "results": [],
                "total_matches": 0,
                "elapsed_time": time.perf_counter() - start_time,
                "status": "stopwords_only",
            }

        # Tahap 3 (online): hitung vektor bobot TF-IDF query dan ||q||
        query_weights, query_norm = self.build_query_vector(query_tokens)
        if not query_weights or query_norm <= 0.0:
            return {
                "query": raw_query,
                "query_tokens": query_tokens,
                "results": [],
                "total_matches": 0,
                "elapsed_time": time.perf_counter() - start_time,
                "status": "no_results",
            }

        # Tahap 4 (online): kumpulkan dot product HANYA untuk lagu di inverted index
        dot_products = {}
        inverted_index = self.inverted_index

        for term, q_weight in query_weights.items():
            if q_weight == 0.0:
                continue
            postings = inverted_index.get(term)
            if postings is None:
                continue
            doc_ids, doc_weights = postings
            for doc_id, d_weight in zip(doc_ids, doc_weights):
                dot_products[doc_id] = dot_products.get(doc_id, 0.0) + (q_weight * d_weight)

        # Tahap 5 (online): hitung cosine similarity untuk kandidat dokumen
        doc_norms = self.doc_norms
        scored_docs = []
        for doc_id, dot_val in dot_products.items():
            d_norm = doc_norms[doc_id]
            score = compute_cosine_similarity(dot_val, query_norm, d_norm)
            if score > 0.0:
                scored_docs.append((doc_id, score))

        total_matches = len(scored_docs)
        top_docs = rank_documents(scored_docs, top_k=top_k)

        results = [
            {
                "id": doc_id,
                "title": self.songs[doc_id],
                "artist": self.artists[doc_id],
                "lyrics": self.lyrics[doc_id],
                "score": score,
            }
            for doc_id, score in top_docs
        ]

        elapsed_time = time.perf_counter() - start_time
        return {
            "query": raw_query,
            "query_tokens": query_tokens,
            "results": results,
            "total_matches": total_matches,
            "elapsed_time": elapsed_time,
            "status": "ok" if results else "no_results",
        }


def get_engine(index_path=None):
    """Mengambil instance SearchEngine global (memuat index satu kali saja)."""
    global _DEFAULT_ENGINE
    if _DEFAULT_ENGINE is None:
        _DEFAULT_ENGINE = SearchEngine.from_file(index_path=index_path)
    return _DEFAULT_ENGINE


def search(query, top_k=None):
    """Fungsi praktis untuk mencari lagu memakai engine yang dimuat sekali."""
    engine = get_engine()
    return engine.search(query, top_k=top_k)


def _print_query_demo(engine, query, top_k=5):
    """Mencetak hasil uji pencarian satu query ke terminal."""
    response = engine.search(query, top_k=top_k)
    print(f"=== Query: {query!r} ===")
    print(
        f"Status: {response['status']} | Token: {response['query_tokens']} | "
        f"Cocok: {response['total_matches']:,} lagu | "
        f"Waktu: {response['elapsed_time'] * 1000:.2f} ms"
    )

    scores = [item["score"] for item in response["results"]]
    if scores:
        is_descending = all(
            scores[i] >= scores[i + 1] for i in range(len(scores) - 1)
        )
        print(f"Skor terurut menurun: {'YA' if is_descending else 'TIDAK'}")

    for rank, item in enumerate(response["results"], start=1):
        snippet = " ".join(item["lyrics"][:110].split())
        print(
            f"  {rank}. [{item['score']:.3f}] {item['title']} - {item['artist']} "
            f"(id={item['id']})"
        )
        print(f"     {snippet}...")
    print()


if __name__ == "__main__":
    load_start = time.perf_counter()
    engine = get_engine()
    load_elapsed = time.perf_counter() - load_start
    print(
        f"Indeks dimuat: {engine.num_docs:,} lagu, "
        f"{len(engine.inverted_index):,} kata unik "
        f"dalam {load_elapsed:.2f} detik.\n"
    )

    sample_queries = [
        "love",
        "broken heart",
        "bohemian",
        "",
        "the and is of to",
        "xyzqwertyunknownword",
    ]
    for q in sample_queries:
        _print_query_demo(engine, q, top_k=5)
