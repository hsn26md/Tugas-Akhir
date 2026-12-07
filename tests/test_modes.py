"""Unit test untuk Perubahan v4: Mode Cari (Lirik, Judul, Artis).

Memverifikasi Tes 4, Tes 5, dan Tes 6 dari docs/prd.md bagian 9 serta
perilaku route Flask dan keamanan XSS di ketiga mode.
Tes lama di tests/test_formulas.py tidak diubah.
"""

import unittest

from app import create_app
from build_index import build_all_indexes
from preprocessing import preprocess
from search_engine import SearchEngine


class TestPreprocessWithoutStopwords(unittest.TestCase):
    """Tes 4 (PRD bagian 9): preprocess dengan remove_stopwords=False vs True."""

    def test_keep_stopwords_when_disabled(self):
        # Mode Judul/Artis mempertahankan kata seperti 'it', 'be', 'the'
        self.assertEqual(
            preprocess("Let It Be", remove_stopwords=False),
            ["let", "it", "be"],
        )
        self.assertEqual(
            preprocess("The Who", remove_stopwords=False),
            ["the", "who"],
        )

    def test_default_still_removes_stopwords(self):
        # Bawaan (remove_stopwords=True) tetap membuang 'it', 'be', 'the'
        self.assertEqual(preprocess("Let It Be"), ["let"])
        self.assertEqual(preprocess("The Who"), [])

    def test_short_tokens_still_removed_and_stemming_applied(self):
        # Token < 2 huruf tetap dibuang dan stemming tetap aktif walau remove_stopwords=False
        self.assertEqual(
            preprocess("A Running It Be X!", remove_stopwords=False),
            ["run", "it", "be"],
        )


class TestModesSearchEngine(unittest.TestCase):
    """Tes 5 (Mode Judul) dan Tes 6 (Mode Artis) dari PRD bagian 9."""

    def setUp(self):
        self.docs = [
            {
                "artist": "The Beatles",
                "song": "Let It Be",
                "lyrics": "When I find myself in times of trouble Mother Mary comes to me",
            },
            {
                "artist": "The Beatles",
                "song": "Let Me Be",
                "lyrics": "Hold my hand tonight and stay close to me forever",
            },
            {
                "artist": "The Who",
                "song": "Midnight Rain",
                "lyrics": "Rain falls softly on the silent midnight street",
            },
            {
                "artist": "Silver",
                "song": "Midnight Rain",
                "lyrics": "Different artist with identical song title under silver moon",
            },
            {
                "artist": "Silver Orchard",
                "song": "Golden Dawn",
                "lyrics": "Morning light breaks across the quiet valley",
            },
            {
                "artist": "Silver",
                "song": "Starlight",
                "lyrics": "Shining bright above the dark ocean tonight",
            },
        ]
        payload, _ = build_all_indexes(self.docs, lyrics_min_df=1)
        self.engine = SearchEngine(payload)

    def test_title_mode_exact_match_scores_one_and_ranks_correctly(self):
        # Tes 5: query yang sama persis dengan satu judul menghasilkan skor 1.000
        # untuk judul itu di peringkat pertama, dan urutan peringkat benar.
        res = self.engine.search("Let It Be", mode="judul", top_k=10)
        self.assertEqual(res["mode"], "judul")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["results"][0]["title"], "Let It Be")
        self.assertAlmostEqual(res["results"][0]["score"], 1.0, places=3)
        # 'Let Me Be' cocok 2 kata ('let', 'be') sehingga berada di peringkat 2 (< 1.0)
        self.assertEqual(res["results"][1]["title"], "Let Me Be")
        self.assertLess(res["results"][1]["score"], res["results"][0]["score"])

    def test_title_mode_keeps_same_title_different_artists_separate(self):
        # Lagu berjudul sama ('Midnight Rain') dari artis berbeda tetap 2 dokumen terpisah
        res = self.engine.search("Midnight Rain", mode="judul", top_k=10)
        self.assertEqual(res["total_matches"], 2)
        artists = {item["artist"] for item in res["results"]}
        self.assertEqual(artists, {"The Who", "Silver"})
        self.assertAlmostEqual(res["results"][0]["score"], 1.0, places=3)
        self.assertAlmostEqual(res["results"][1]["score"], 1.0, places=3)

    def test_artist_mode_unique_artists_and_song_counts(self):
        # Tes 6: mode Artis mengembalikan artis unik dengan jumlah lagu yang benar
        self.assertEqual(self.engine.indexes["artis"]["num_docs"], 4)

        res = self.engine.search("Silver", mode="artis", top_k=10)
        self.assertEqual(res["mode"], "artis")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["total_matches"], 2)

        # 'Silver' cocok persis (skor 1.000) dengan 2 lagu; 'Silver Orchard' peringkat 2 (1 lagu)
        self.assertEqual(res["results"][0]["artist"], "Silver")
        self.assertEqual(res["results"][0]["song_count"], 2)
        self.assertAlmostEqual(res["results"][0]["score"], 1.0, places=3)

        self.assertEqual(res["results"][1]["artist"], "Silver Orchard")
        self.assertEqual(res["results"][1]["song_count"], 1)
        self.assertLess(res["results"][1]["score"], res["results"][0]["score"])

    def test_artist_mode_keeps_stopwords_like_the_and_breaks_ties_alphabetically(self):
        # 'The Beatles' (2 lagu) dan 'The Who' (1 lagu) keduanya cocok query 'the'
        res = self.engine.search("the", mode="artis", top_k=10)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["total_matches"], 2)
        names = [item["artist"] for item in res["results"]]
        self.assertEqual(names, ["The Beatles", "The Who"])
        self.assertEqual(res["results"][0]["song_count"], 2)
        self.assertEqual(res["results"][1]["song_count"], 1)

    def test_unknown_mode_falls_back_to_lirik(self):
        res_unknown = self.engine.search("trouble", mode="tidak_dikenal")
        res_lirik = self.engine.search("trouble", mode="lirik")
        self.assertEqual(res_unknown["mode"], "lirik")
        self.assertEqual(res_unknown["results"], res_lirik["results"])


class TestModesWebApp(unittest.TestCase):
    """Menguji tampilan mode, kontrol segmen, highlight, dan XSS di ketiga mode."""

    def setUp(self):
        docs = [
            {
                "artist": "The Beatles",
                "song": "Let It Be",
                "lyrics": "When I find myself in times of trouble Mother Mary comes to me",
            },
            {
                "artist": "Silver",
                "song": "Midnight Rain",
                "lyrics": "Shining silver moonlight on the rain",
            },
            {
                "artist": "Silver",
                "song": "Golden Sun",
                "lyrics": "Warm golden sun rises over the hills",
            },
        ]
        payload, _ = build_all_indexes(docs, lyrics_min_df=1)
        self.app = create_app(engine=SearchEngine(payload))
        self.client = self.app.test_client()

    def test_home_mode_switching_updates_placeholder_and_hidden_mode(self):
        for mode_key, expected_ph in (
            ("lirik", "Ketik kata dari liriknya..."),
            ("judul", "Ketik judul lagunya..."),
            ("artis", "Ketik nama artisnya..."),
        ):
            resp = self.client.get(f"/?mode={mode_key}")
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)
            self.assertIn(expected_ph, html)
            self.assertIn(f'name="mode" value="{mode_key}"', html)

    def test_judul_mode_page_highlights_title_and_shows_awal_lirik(self):
        resp = self.client.get("/search?q=Let+It+Be&mode=judul")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("HASIL PENCARIAN &middot; JUDUL", html)
        self.assertIn("Awal lirik", html)
        self.assertIn("<mark>Let</mark> <mark>It</mark> <mark>Be</mark>", html)
        self.assertIn("1.000", html)

    def test_artis_mode_page_shows_artist_table_and_song_count(self):
        resp = self.client.get("/search?q=Silver&mode=artis")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("HASIL PENCARIAN &middot; ARTIS", html)
        self.assertIn("results-table-artis", html)
        self.assertIn("1 artis cocok", html)
        self.assertIn("<mark>Silver</mark>", html)
        self.assertIn("2 lagu", html)

    def test_artis_empty_state_and_xss_safety_across_all_modes(self):
        empty_artis = self.client.get("/search?q=tidakada&mode=artis").get_data(as_text=True)
        self.assertIn("Tidak ada artis yang cocok dengan 'tidakada'.", empty_artis)

        xss = "<script>alert(1)</script>"
        for mode_key in ("lirik", "judul", "artis"):
            resp = self.client.get(f"/search?q=%3Cscript%3Ealert(1)%3C/script%3E&mode={mode_key}")
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)
            self.assertNotIn(xss, html)
            self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)


if __name__ == "__main__":
    unittest.main()
