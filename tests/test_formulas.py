"""Unit test untuk rumus IR dan preprocessing LyricSearch.

Menggunakan library standar unittest sesuai aturan di AGENTS.md.
Bagian pengujian diisi bertahap mengikuti docs/plan.md:
- Tahap 2: Tes 3 (Preprocessing)
- Tahap 3: Tes 1 (TF-IDF dari slide dosen)
- Tahap 4: Tes 2 (Cosine Similarity dari slide dosen)
"""

import unittest

from preprocessing import (
    case_fold,
    clean_text,
    preprocess,
    preprocess_steps,
    remove_stopwords,
    stem_tokens,
    tokenize,
)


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
