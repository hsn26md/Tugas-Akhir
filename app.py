"""Server web lokal Flask untuk LyricSearch.

Route yang tersedia (sesuai PRD bagian 7):
- GET /          : Halaman beranda (logo, kotak cari, jumlah lagu diindeks)
- GET /search    : Halaman hasil pencarian dengan skor relevansi cosine similarity

Indeks dimuat SATU KALI saat aplikasi dijalankan. Server dijalankan dengan
debug=False dan use_reloader=False agar indeks tidak dimuat dua kali.
"""

import re

from flask import Flask, redirect, render_template, request, url_for
from markupsafe import Markup, escape

import config
from preprocessing import preprocess
from search_engine import SearchEngine

# Pola untuk memisahkan teks menjadi kata alfabet [A-Za-z]+ dan pemisah non-huruf
_WORD_OR_NONWORD_PATTERN = re.compile(r"[A-Za-z]+|[^A-Za-z]+")
_WORD_PATTERN = re.compile(r"[A-Za-z]+")


def format_integer_id(number):
    """Memformat bilangan bulat dengan pemisah ribuan titik ala Indonesia (1.234)."""
    return f"{int(number):,}".replace(",", ".")


def format_seconds_id(seconds):
    """Memformat waktu pencarian dalam detik dengan koma desimal ala Indonesia (0,03)."""
    return f"{seconds:.2f}".replace(".", ",")


def create_snippet(lyrics, query_tokens, snippet_length=None):
    """Mengambil cuplikan lirik di sekitar kata query pertama yang cocok.

    Aturan (PRD bagian 8):
    - Spasi dan baris baru dirapikan menjadi satu spasi.
    - Panjang sekitar SNIPPET_LENGTH karakter, diambil di sekitar kata cocok pertama.
    - Jika tidak ada kata yang cocok, ambil dari awal lirik.
    """
    if snippet_length is None:
        snippet_length = config.SNIPPET_LENGTH

    clean_lyrics = " ".join((lyrics or "").split())
    if not clean_lyrics:
        return ""

    if len(clean_lyrics) <= snippet_length:
        return clean_lyrics

    query_token_set = set(query_tokens or [])
    match_pos = None

    if query_token_set:
        # Cari kata pertama di lirik yang hasil preprocessing-nya cocok dengan query
        for match in _WORD_PATTERN.finditer(clean_lyrics):
            stemmed = preprocess(match.group(0))
            if stemmed and stemmed[0] in query_token_set:
                match_pos = match.start()
                break

    if match_pos is None:
        start = 0
    else:
        # Tempatkan kata yang cocok di sekitar sepertiga awal cuplikan agar konteks terlihat
        lead_context = snippet_length // 3
        start = max(0, match_pos - lead_context)
        # Geser ke batas spasi berikutnya jika memotong di tengah kata
        if start > 0:
            next_space = clean_lyrics.find(" ", start)
            if next_space != -1 and next_space < match_pos:
                start = next_space + 1

    end = min(len(clean_lyrics), start + snippet_length)
    # Jika belum di akhir teks, mundur ke spasi terakhir agar kata terakhir tidak terpotong
    if end < len(clean_lyrics):
        last_space = clean_lyrics.rfind(" ", start, end)
        if last_space > start:
            end = last_space

    snippet = clean_lyrics[start:end].strip()
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(clean_lyrics) else ""
    return f"{prefix}{snippet}{suffix}"


def highlight_snippet(snippet, query_tokens):
    """Menandai kata kunci yang cocok pada cuplikan lirik dengan tag <mark>.

    Keamanan (AGENTS.md):
    Seluruh potongan teks DI-ESCAPE dulu dengan markupsafe.escape() sebelum
    membungkus kata yang cocok dengan <mark>, agar aman dari injeksi HTML/XSS.
    """
    if not snippet:
        return Markup("")

    query_token_set = set(query_tokens or [])
    if not query_token_set:
        return Markup(escape(snippet))

    parts = []
    for chunk in _WORD_OR_NONWORD_PATTERN.findall(snippet):
        # Escape teks terlebih dahulu sebelum membentuk HTML
        safe_chunk = escape(chunk)
        if chunk[0].isalpha():
            stemmed = preprocess(chunk)
            if stemmed and stemmed[0] in query_token_set:
                parts.append(Markup("<mark>") + safe_chunk + Markup("</mark>"))
                continue
        parts.append(safe_chunk)

    return Markup("").join(parts)


def create_app(engine=None, index_path=None):
    """Membuat instance aplikasi Flask dan memuat indeks satu kali saat start."""
    app = Flask(__name__)

    loaded_engine = engine
    load_error = None

    if loaded_engine is None:
        try:
            loaded_engine = SearchEngine.from_file(index_path=index_path)
        except FileNotFoundError as exc:
            load_error = str(exc)

    app.config["SEARCH_ENGINE"] = loaded_engine
    app.config["INDEX_LOAD_ERROR"] = load_error

    @app.route("/", methods=["GET"])
    def home():
        current_engine = app.config["SEARCH_ENGINE"]
        if current_engine is None:
            return render_template("error.html"), 503

        return render_template(
            "home.html",
            total_docs_formatted=format_integer_id(current_engine.num_docs),
            max_query_length=config.MAX_QUERY_LENGTH,
        )

    @app.route("/search", methods=["GET"])
    def search_page():
        current_engine = app.config["SEARCH_ENGINE"]
        if current_engine is None:
            return render_template("error.html"), 503

        raw_query = request.args.get("q", "")
        trimmed_query = raw_query.strip()

        # PRD bagian 8: query kosong atau hanya spasi kembali ke beranda, tidak mencari
        if not trimmed_query:
            return redirect(url_for("home"))

        search_response = current_engine.search(trimmed_query, top_k=config.TOP_K)
        query_tokens = search_response["query_tokens"]

        formatted_results = []
        for item in search_response["results"]:
            snippet_text = create_snippet(
                item["lyrics"],
                query_tokens=query_tokens,
                snippet_length=config.SNIPPET_LENGTH,
            )
            highlighted_snippet = highlight_snippet(snippet_text, query_tokens)
            score_val = item["score"]
            # Lebar bar = skor x 100%, minimal 2% agar tetap terlihat (design.md)
            bar_width_pct = max(2.0, min(100.0, score_val * 100.0))

            formatted_results.append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "artist": item["artist"],
                    "snippet_html": highlighted_snippet,
                    "score_text": f"{score_val:.3f}",
                    "bar_width_pct": f"{bar_width_pct:.2f}",
                }
            )

        return render_template(
            "results.html",
            query=search_response["query"],
            status=search_response["status"],
            results=formatted_results,
            total_matches_formatted=format_integer_id(search_response["total_matches"]),
            elapsed_formatted=format_seconds_id(search_response["elapsed_time"]),
            max_query_length=config.MAX_QUERY_LENGTH,
        )

    return app


if __name__ == "__main__":
    flask_app = create_app()
    # Wajib debug=False dan use_reloader=False agar index tidak dimuat dua kali
    flask_app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
