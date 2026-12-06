"""Unit test untuk rumus IR dan preprocessing LyricSearch.

Menggunakan library standar unittest sesuai aturan di AGENTS.md.
Bagian pengujian diisi bertahap mengikuti docs/plan.md:
- Tahap 2: Tes 3 (Preprocessing)
- Tahap 3: Tes 1 (TF-IDF dari slide dosen)
- Tahap 4: Tes 2 (Cosine Similarity dari slide dosen)
"""

import math
import unittest

from app import create_app, create_snippet, highlight_snippet
from build_index import (
    build_inverted_index,
    compute_idf,
    compute_tf,
    compute_tfidf,
    compute_vector_norm,
)
import config
from preprocessing import (
    case_fold,
    clean_text,
    preprocess,
    preprocess_steps,
    remove_stopwords,
    stem_tokens,
    tokenize,
)
from search_engine import (
    SearchEngine,
    compute_cosine_between_vectors,
    compute_cosine_similarity,
    compute_dot_product,
    rank_documents,
)


class TestTFIDF(unittest.TestCase):
    """Tes 1 (PRD bagian 9): Angka TF-IDF dari slide 'Latihan TF-IDF' (N = 3)."""

    def setUp(self):
        # Token diberikan langsung tanpa preprocessing sesuai catatan PRD bagian 9
        self.docs = [
            ["kancil", "menipu", "buaya", "di", "sungai"],  # D1 (5 kata)
            ["anak", "anak", "melihat", "buaya", "sedang", "berjemur", "di", "sungai"],  # D2 (8 kata)
            ["kancil", "menggunakan", "cerdik", "mengalahkan", "buaya"],  # D3 (5 kata)
        ]
        self.num_docs = len(self.docs)
        # min_df=1 agar tidak ada kata yang disaring saat menguji rumus langsung
        self.result = build_inverted_index(
            self.docs,
            num_docs=self.num_docs,
            min_df=1,
        )

    def _get_weight(self, term, doc_id):
        """Mengambil bobot TF-IDF suatu kata pada doc_id dari inverted index."""
        doc_ids, weights = self.result["inverted_index"][term]
        for idx, d_id in enumerate(doc_ids):
            if d_id == doc_id:
                return weights[idx]
        return 0.0

    def test_df_and_idf_values(self):
        # Toleransi 0.002 karena slide dosen membulatkan angka ke 3 desimal
        expected_df_idf = {
            "kancil": (2, 0.124),
            "buaya": (3, 0.0),
            "sungai": (2, 0.124),
            "anak": (1, 0.301),
            "cerdik": (1, 0.301),
        }
        for term, (expected_df, expected_idf) in expected_df_idf.items():
            doc_ids, _ = self.result["inverted_index"][term]
            self.assertEqual(len(doc_ids), expected_df, f"df salah untuk '{term}'")
            self.assertAlmostEqual(
                compute_idf(self.num_docs, expected_df),
                expected_idf,
                delta=0.002,
                msg=f"IDF fungsi salah untuk '{term}'",
            )
            self.assertAlmostEqual(
                self.result["idf"][term],
                expected_idf,
                delta=0.002,
                msg=f"IDF di index salah untuk '{term}'",
            )

    def test_tf_values(self):
        # Nilai TF persis sesuai tabel di PRD bagian 9
        self.assertAlmostEqual(compute_tf(1, 5), 0.2)     # kancil D1
        self.assertAlmostEqual(compute_tf(0, 8), 0.0)     # kancil D2
        self.assertAlmostEqual(compute_tf(1, 5), 0.2)     # kancil D3
        self.assertAlmostEqual(compute_tf(1, 8), 0.125)   # buaya/sungai D2
        self.assertAlmostEqual(compute_tf(2, 8), 0.25)    # anak D2
        self.assertAlmostEqual(compute_tf(1, 5), 0.2)     # cerdik D3

    def test_tfidf_weights_from_slide(self):
        # Contoh TF-IDF di PRD bagian 9 (toleransi 0.002):
        # kancil d1 = 0.024, sungai d2 = 0.015, anak d2 = 0.075, cerdik d3 = 0.06
        self.assertAlmostEqual(self._get_weight("kancil", 0), 0.024, delta=0.002)
        self.assertAlmostEqual(self._get_weight("sungai", 1), 0.015, delta=0.002)
        self.assertAlmostEqual(self._get_weight("anak", 1), 0.075, delta=0.002)
        self.assertAlmostEqual(self._get_weight("cerdik", 2), 0.060, delta=0.002)

        # Kata yang muncul di semua dokumen ('buaya', df == N) memiliki IDF 0 -> bobot 0
        for doc_id in range(self.num_docs):
            self.assertAlmostEqual(self._get_weight("buaya", doc_id), 0.0, delta=1e-6)

        # Pastikan fungsi langsung compute_tfidf konsisten dengan bobot di inverted index
        idf_kancil = compute_idf(3, 2)
        self.assertAlmostEqual(
            compute_tfidf(compute_tf(1, 5), idf_kancil),
            self._get_weight("kancil", 0),
            delta=1e-6,
        )

    def test_vector_norms(self):
        # Panjang vektor ||d|| = akar(jumlah bobot^2) untuk setiap dokumen
        for doc_id in range(self.num_docs):
            weights = [
                self._get_weight(term, doc_id)
                for term in self.result["inverted_index"]
            ]
            expected_norm = compute_vector_norm(weights)
            self.assertAlmostEqual(
                self.result["doc_norms"][doc_id],
                expected_norm,
                delta=1e-5,
            )

    def test_min_df_filtering_preserves_n_and_tf(self):
        # Dengan min_df=2, kata ber-df=1 (anak, cerdik) dibuang dari index,
        # tetapi N tetap 3 dan TF kancil/sungai tetap memakai jumlah token awal.
        filtered = build_inverted_index(self.docs, num_docs=3, min_df=2)
        self.assertNotIn("anak", filtered["inverted_index"])
        self.assertNotIn("cerdik", filtered["inverted_index"])
        self.assertIn("kancil", filtered["inverted_index"])
        self.assertIn("sungai", filtered["inverted_index"])
        self.assertEqual(filtered["num_docs"], 3)

        # Bobot kancil di D1 harus tetap sama persis dengan versi min_df=1
        doc_ids, weights = filtered["inverted_index"]["kancil"]
        self.assertEqual(list(doc_ids), [0, 2])
        expected_kancil_d1 = compute_tfidf(1 / 5, math.log10((1 + 3) / (1 + 2)))
        self.assertAlmostEqual(weights[0], expected_kancil_d1, delta=1e-6)

    def test_empty_document_has_zero_norm(self):
        # Lagu dengan 0 token setelah preprocessing tidak boleh menyebabkan pembagian nol
        res = build_inverted_index([[], ["love", "song"], ["love"]], num_docs=3, min_df=1)
        self.assertEqual(res["doc_norms"][0], 0.0)
        self.assertGreater(res["doc_norms"][1], 0.0)
        self.assertEqual(compute_tf(0, 0), 0.0)


class TestCosine(unittest.TestCase):
    """Tes 2 (PRD bagian 9): Angka Cosine dari slide 'Latihan Cosine' & urutan peringkat."""

    def test_slide_cosine_values_and_ranking(self):
        # Vektor (cerita, kancil, buaya), Q = (2, 1, 2), ||Q|| = 3
        query_vec = (2, 1, 2)
        self.assertAlmostEqual(compute_vector_norm(query_vec), 3.0, delta=1e-6)

        # Dokumen dari tabel Tes 2 di PRD bagian 9:
        # (doc_id, vektor, ||D||, Q.D, cosine)
        # Catatan: D3 adalah 11/15 = 0.733 (memperbaiki salah ketik 0.773 di slide)
        slide_cases = [
            (0, (1, 2, 2), 3.0, 8.0, 0.889),   # D1
            (1, (4, 2, 4), 6.0, 18.0, 1.000),  # D2
            (2, (0, 3, 4), 5.0, 11.0, 0.733),  # D3
            (3, (6, 0, 0), 6.0, 12.0, 0.667),  # D4
        ]

        scored_docs = []
        for doc_id, vec, expected_norm, expected_dot, expected_cos in slide_cases:
            self.assertAlmostEqual(compute_vector_norm(vec), expected_norm, delta=1e-6)
            self.assertAlmostEqual(compute_dot_product(query_vec, vec), expected_dot, delta=1e-6)

            cos_score = compute_cosine_between_vectors(query_vec, vec)
            self.assertAlmostEqual(cos_score, expected_cos, delta=0.001)
            scored_docs.append((doc_id, cos_score))

        # Urutan peringkat yang benar: D2 (1), D1 (0), D3 (2), D4 (3)
        ranked = rank_documents(scored_docs, top_k=4)
        ranked_ids = [doc_id for doc_id, _ in ranked]
        self.assertEqual(ranked_ids, [1, 0, 2, 3])

    def test_ranking_tie_breaker_by_doc_id_ascending(self):
        # Jika skor sama persis, id lagu yang lebih kecil harus berada di atas
        scores = [(5, 0.5), (2, 0.9), (1, 0.5), (8, 0.5), (3, 0.9)]
        ranked = rank_documents(scores, top_k=5)
        self.assertEqual(ranked, [(2, 0.9), (3, 0.9), (1, 0.5), (5, 0.5), (8, 0.5)])

    def test_zero_norm_returns_zero_without_error(self):
        self.assertEqual(compute_cosine_similarity(10.0, 0.0, 5.0), 0.0)
        self.assertEqual(compute_cosine_similarity(10.0, 5.0, 0.0), 0.0)
        self.assertEqual(compute_cosine_between_vectors((0, 0, 0), (1, 2, 3)), 0.0)

    def test_search_engine_end_to_end_and_edge_cases(self):
        # Bangun indeks mini di memori untuk menguji alur online SearchEngine
        mini_docs = [
            {"artist": "Artist A", "song": "Broken Song", "lyrics": "My broken heart is crying tonight"},
            {"artist": "Artist B", "song": "Love Forever", "lyrics": "Love love sweet love forever"},
            {"artist": "Artist C", "song": "Heart Beat", "lyrics": "Broken wings broken heart broken dreams"},
            {"artist": "Artist D", "song": "Only Stopwords", "lyrics": "the and is of to"},
        ]
        tokenized = [preprocess(doc["lyrics"]) for doc in mini_docs]
        built = build_inverted_index(tokenized, num_docs=len(mini_docs), min_df=1)
        index_payload = {
            "inverted_index": built["inverted_index"],
            "idf": built["idf"],
            "doc_norms": built["doc_norms"],
            "num_docs": built["num_docs"],
            "artists": [d["artist"] for d in mini_docs],
            "songs": [d["song"] for d in mini_docs],
            "lyrics": [d["lyrics"] for d in mini_docs],
        }
        engine = SearchEngine(index_payload)

        # 1. Query normal: harus mengembalikan lagu yang cocok dengan skor menurun
        res = engine.search("broken heart", top_k=10)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["total_matches"], 2)
        self.assertEqual(len(res["results"]), 2)
        self.assertGreaterEqual(res["results"][0]["score"], res["results"][1]["score"])
        returned_ids = {item["id"] for item in res["results"]}
        self.assertEqual(returned_ids, {0, 2})
        self.assertIn("title", res["results"][0])
        self.assertIn("artist", res["results"][0])
        self.assertIn("lyrics", res["results"][0])
        self.assertGreaterEqual(res["elapsed_time"], 0.0)

        # 2. Query kosong / hanya spasi
        empty_res = engine.search("    ")
        self.assertEqual(empty_res["status"], "empty_query")
        self.assertEqual(empty_res["results"], [])
        self.assertEqual(empty_res["total_matches"], 0)

        # 3. Query semua stopword
        sw_res = engine.search("the and is of")
        self.assertEqual(sw_res["status"], "stopwords_only")
        self.assertEqual(sw_res["results"], [])
        self.assertEqual(sw_res["total_matches"], 0)

        # 4. Query dengan kata yang tidak ada di index
        unknown_res = engine.search("xylophone supernova")
        self.assertEqual(unknown_res["status"], "no_results")
        self.assertEqual(unknown_res["results"], [])
        self.assertEqual(unknown_res["total_matches"], 0)

        # 5. Query lebih panjang dari MAX_QUERY_LENGTH dipotong
        long_query = "love " * 100
        long_res = engine.search(long_query)
        self.assertEqual(len(long_res["query"]), config.MAX_QUERY_LENGTH)
        self.assertEqual(long_res["status"], "ok")


class TestPreprocessing(unittest.TestCase):
    """Tes 3 (PRD bagian 9): Memastikan 5 tahap preprocessing bekerja dengan benar."""

    def test_individual_stages(self):
        raw = "I don't love you, running! 2026"

        step1 = case_fold(raw)
        self.assertEqual(step1, "i don't love you, running! 2026")

        step2 = clean_text(step1)
        self.assertEqual(step2, "i don t love you running ")

        step3 = tokenize(step2)
        self.assertEqual(step3, ["i", "don", "t", "love", "you", "running"])

        step4 = remove_stopwords(step3)
        self.assertEqual(step4, ["love", "running"])

        step5 = stem_tokens(step4)
        self.assertEqual(step5, ["love", "run"])

    def test_prd_example_sentence(self):
        result = preprocess("I don't love you, running!")
        self.assertEqual(result, ["love", "run"])

    def test_preprocess_steps_matches_preprocess(self):
        text = "She's singing & dancing happily, 100 times!"
        steps = preprocess_steps(text)
        self.assertEqual(steps["stemming"], preprocess(text))
        self.assertEqual(steps["stemming"], ["sing", "danc", "happili", "time"])

    def test_short_tokens_removed(self):
        # Token panjang < 2 huruf (misalnya 'x', 'z') harus dibuang
        self.assertEqual(remove_stopwords(["a", "x", "z", "music"]), ["music"])

    def test_empty_and_non_alpha_inputs(self):
        self.assertEqual(preprocess(""), [])
        self.assertEqual(preprocess("   "), [])
        self.assertEqual(preprocess("12345 !@#$% ..."), [])

    def test_stopwords_only_input(self):
        self.assertEqual(preprocess("the and is of to in it"), [])

    def test_stemming_cache_consistency(self):
        # Memastikan pemanggilan berulang (dari cache) memberi hasil sama persis
        first = stem_tokens(["running", "happiness", "loved", "running"])
        second = stem_tokens(["running", "happiness", "loved", "running"])
        self.assertEqual(first, second)
        self.assertEqual(first, ["run", "happi", "love", "run"])


class TestWebApp(unittest.TestCase):
    """Menguji route Flask, semua state halaman, cuplikan, dan keamanan highlight."""

    def setUp(self):
        mini_docs = [
            {
                "artist": "Artist A",
                "song": "Broken Song",
                "lyrics": "Intro line one two three. My broken heart is crying tonight in the rain.",
            },
            {
                "artist": "Artist B",
                "song": "XSS Safety Test",
                "lyrics": "Love <script>alert(1)</script> forever and loving you",
            },
        ]
        tokenized = [preprocess(doc["lyrics"]) for doc in mini_docs]
        built = build_inverted_index(tokenized, num_docs=len(mini_docs), min_df=1)
        self.engine = SearchEngine(
            {
                "inverted_index": built["inverted_index"],
                "idf": built["idf"],
                "doc_norms": built["doc_norms"],
                "num_docs": built["num_docs"],
                "artists": [d["artist"] for d in mini_docs],
                "songs": [d["song"] for d in mini_docs],
                "lyrics": [d["lyrics"] for d in mini_docs],
            }
        )
        self.app = create_app(engine=self.engine)
        self.client = self.app.test_client()

    def test_home_page(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("LyricSearch", html)
        self.assertIn("2 lagu", html)
        self.assertIn('method="get"', html)

    def test_empty_query_redirects_to_home(self):
        resp = self.client.get("/search?q=+++")
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(resp.headers["Location"].endswith("/"))

    def test_normal_search_and_highlight(self):
        resp = self.client.get("/search?q=broken+heart")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("Broken Song", html)
        self.assertIn("Artist A", html)
        self.assertIn("Sekitar 1 hasil", html)
        self.assertIn("Relevansi", html)
        self.assertIn("<mark>broken</mark>", html)
        self.assertIn("<mark>heart</mark>", html)

    def test_stopwords_only_state(self):
        resp = self.client.get("/search?q=the+and+is")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("Kata yang kamu masukkan terlalu umum", html)

    def test_no_results_and_xss_escape_in_query(self):
        resp = self.client.get("/search?q=%3Cscript%3Ealert(1)%3C/script%3E")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        # Tag script mentah dari query tidak boleh muncul sebagai HTML aktif
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

    def test_highlight_escapes_html_before_mark(self):
        # Memastikan highlight aman terhadap XSS pada teks lirik
        snippet = create_snippet("Love <script>alert(1)</script> loving", ["love", "script"])
        highlighted = str(highlight_snippet(snippet, ["love", "script"]))
        self.assertNotIn("<script>", highlighted)
        self.assertIn("&lt;<mark>script</mark>&gt;", highlighted)
        self.assertIn("<mark>Love</mark>", highlighted)
        self.assertIn("<mark>loving</mark>", highlighted)

    def test_missing_index_shows_error_page(self):
        missing_app = create_app(index_path="data/file_yang_tidak_ada.pkl")
        client = missing_app.test_client()
        for path in ("/", "/search?q=love"):
            resp = client.get(path)
            self.assertEqual(resp.status_code, 503)
            html = resp.get_data(as_text=True)
            self.assertIn("Indeks belum dibuat", html)
            self.assertIn("python build_index.py", html)


if __name__ == "__main__":
    unittest.main()
