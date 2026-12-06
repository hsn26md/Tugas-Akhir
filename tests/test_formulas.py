"""Unit test untuk rumus IR dan preprocessing LyricSearch.

Menggunakan library standar unittest sesuai aturan di AGENTS.md.
Bagian pengujian diisi bertahap mengikuti docs/plan.md:
- Tahap 2: Tes 3 (Preprocessing)
- Tahap 3: Tes 1 (TF-IDF dari slide dosen)
- Tahap 4: Tes 2 (Cosine Similarity dari slide dosen)
"""

import math
import unittest

from build_index import (
    build_inverted_index,
    compute_idf,
    compute_tf,
    compute_tfidf,
    compute_vector_norm,
)
from preprocessing import (
    case_fold,
    clean_text,
    preprocess,
    preprocess_steps,
    remove_stopwords,
    stem_tokens,
    tokenize,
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


if __name__ == "__main__":
    unittest.main()
