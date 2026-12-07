# Design Guide v3: LyricSearch (gaya streaming + glass, tema gelap/terang)

Menggantikan seluruh isi `design.md` sebelumnya. Gambar acuan ada di `docs/references/` (lihat daftar di bagian akhir). `docs/references/referensi.html` hanya contoh dengan data karangan untuk dilihat, **jangan disalin mentah-mentah**.

## Gaya Umum
**Aplikasi streaming musik dengan permukaan kaca dan cahaya hijau, tersedia dalam tema gelap (bawaan) dan terang.** Fungsinya tetap mesin pencari: satu kotak cari, satu daftar hasil, skor relevansi di tiap hasil. Terinspirasi gaya streaming (latar berlapis, aksen hijau, judul tebal dan besar, daftar bernomor dengan sampul), ditambah glassmorphism dan "aurora" hijau-teal di belakang.

**Hanya desktop** (`body { min-width: 1024px }`). Tidak ada tampilan HP.

**Tidak boleh ada elemen palsu:** tidak ada tombol play, pemutar, sidebar, bar bawah, atau menu yang tampak bisa diklik tapi tidak berfungsi. Jarum piringan dan not melayang hanya hiasan yang bereaksi, bukan tombol.

## Warna dan Tema
Jangan pakai warna di luar tabel. Semua warna didefinisikan sebagai CSS variables. Tema gelap ada di `:root`, tema terang menimpanya di `html[data-theme="light"]`.

| Variabel | Gelap (bawaan) | Terang | Dipakai untuk |
|---|---|---|---|
| `--bg` | `#0b0b0d` | `#f4f5f2` | Latar halaman |
| `--text` | `#ffffff` | `#121212` | Judul, teks utama |
| `--text2` | `#b3b3b3` | `#55565c` | Artis, cuplikan, keterangan |
| `--text3` | `#7d7d85` | `#8a8b92` | Header kolom, nomor urut, footer |
| `--green` | `#1ed760` | `#16b04c` | Aksen utama: tombol, kata "Temukan lagunya.", knob switch |
| `--on-green` | `#04130a` | `#ffffff` | Teks/ikon di atas warna hijau |
| `--bar-from` | `#1db954` | `#14a84a` | Awal gradasi bar skor |
| `--bar-to` | `#7ef5a8` | `#5fe08d` | Akhir gradasi bar skor |
| `--bar-track` | `rgba(255,255,255,0.14)` | `rgba(0,0,0,0.10)` | Latar bar skor |
| `--glass` | `rgba(255,255,255,0.07)` | `rgba(255,255,255,0.62)` | Latar kaca |
| `--glass2` | `rgba(255,255,255,0.12)` | `rgba(255,255,255,0.90)` | Hover dan fokus |
| `--line` | `rgba(255,255,255,0.12)` | `rgba(0,0,0,0.10)` | Border dan garis pemisah |
| `--nav-bg` | `rgba(11,11,13,0.55)` | `rgba(244,245,242,0.72)` | Latar navbar |
| `--mark-bg` | `rgba(30,215,96,0.22)` | `rgba(30,215,96,0.28)` | Latar kata yang di-highlight |
| `--mark-text` | `#b9f7cf` | `#0b5d2a` | Teks kata yang di-highlight |
| `--error` | `#fca5a5` | `#b42318` | Pesan kesalahan |

Tidak berubah antar tema: piringan hitam (selalu gelap), sampul lagu buatan, dan warna jarum. Selebihnya hanya dari sampul buatan dan aurora.

### Latar dan aurora
`body { background: var(--bg); }`. Satu elemen `.aurora` (`position: fixed; inset: 0; pointer-events: none; z-index: 0`) berisi `radial-gradient` statis, tanpa `filter: blur` dan tanpa animasi. Konten berada di atasnya (`position: relative; z-index: 1`).

**Gelap:**
```
radial-gradient(620px 460px at 12% -4%,  rgba(30,215,96,.32),  transparent 70%),
radial-gradient(560px 460px at 92% 8%,   rgba(20,184,166,.24), transparent 70%),
radial-gradient(700px 520px at 78% 108%, rgba(124,92,255,.22), transparent 70%),
radial-gradient(520px 420px at 0% 100%,  rgba(30,215,96,.12),  transparent 70%)
```
**Terang:** sama, dengan tiga lapisan pertama `rgba(30,215,96,.30)`, `rgba(20,184,166,.20)`, `rgba(124,92,255,.14)` (tanpa lapisan keempat).

### Mekanisme tema
- Atribut `data-theme="light"` pada `<html>` menandakan tema terang. Tidak ada atribut = gelap.
- Pilihan disimpan di `localStorage` dengan kunci `lyricsearch-theme` (`"light"` atau `"dark"`), dibungkus `try/catch`.
- Skrip kecil di `<head>` (inline, sebelum CSS dimuat) membaca pilihan dan memasang atribut **sebelum halaman digambar**, supaya tidak berkedip. Bawaan: gelap.

## Efek Kaca (aturan performa)
Permukaan kaca = `background: var(--glass)` + `border: 1px solid var(--line)` + bayangan (`0 8px 32px rgba(0,0,0,.35)` di gelap, `0 8px 28px rgba(0,0,0,.08)` di terang).
`backdrop-filter: blur(16px) saturate(140%)` (sertakan `-webkit-backdrop-filter`) **hanya** untuk **navbar**, **kotak cari**, dan **switch tema**. Baris hasil memakai latar kaca **tanpa** blur. Kaca tidak boleh bertumpuk. Cadangan bila blur tidak didukung: `@supports not (backdrop-filter: blur(1px))` memakai latar solid (`rgba(24,24,28,.92)` gelap, `rgba(255,255,255,.95)` terang).

## Tipografi
**Font: Figtree** dari Google Fonts (bobot 400, 600, 700, 800, 900), dimuat dengan tag `<link>` di `base.html` (`display=swap`, dengan `preconnect`). Cadangan: `Figtree, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`. Halaman harus tetap rapi bila font gagal dimuat.

| Elemen | Ukuran | Berat | Letter-spacing | Catatan |
|---|---|---|---|---|
| Judul beranda | 84px, line-height 0.98 | 900 | -0.045em | Baris 1 `--text`, baris 2 `--green` |
| Judul hasil (kata yang dicari) | 48px, line-height 1.05 | 900 | -0.04em | Dalam tanda kutip melengkung |
| Wordmark navbar | 22px | 800 | -0.03em | |
| Wordmark beranda | 20px | 800 | -0.03em | |
| Judul lagu / nama artis (baris) | 16px | 700 | 0 | |
| Artis / jumlah lagu | 13px | 400 | 0 | `--text2` |
| Cuplikan lirik | 13px, line-height 1.5 | 400 | 0 | `--text2`, maksimal 2 baris |
| Input pencarian | 16px (beranda 17px) | 400 | 0 | |
| Label kecil ("HASIL PENCARIAN", header kolom) | 12px | 700 | 0.14em (header kolom 0.1em) | huruf besar |
| Subjudul | 18px beranda, 14px hasil | 400 | 0 | `--text2` |
| Angka skor | 14px | 700 | 0 | `font-variant-numeric: tabular-nums` |

## Spacing dan Bentuk
Kelipatan 4/8: `4, 8, 12, 16, 24, 32, 40, 56`.

| Elemen | Radius |
|---|---|
| Kotak cari, tombol "Cari", switch tema, kontrol mode | 999px (pil) |
| Baris hasil | 12px |
| Sampul lagu | 8px |
| Bar skor | 999px |
| Piringan hitam | 50% |

## Komponen

**Logo:** logo buatan pengguna (tanda not bergaya pita), berkas `static/logo.svg` (hijau `#1ed760`, untuk tema gelap) dan `static/logo-terang.svg` (hijau `#16b04c`, untuk tema terang). **Dilarang digambar ulang, diubah bentuknya, atau diberi efek.** Dipasang dengan dua tag `<img>` (satu per tema) yang ditampilkan atau disembunyikan lewat CSS menurut `data-theme`. Tinggi 34px di navbar dan 32px di beranda, lebar otomatis, di sebelah kiri wordmark "LyricSearch" dengan jarak 10px. Di beranda, wordmark diikuti ikon equalizer (4 batang `--green`, lebar 3px, tinggi 6/14/9/16px). Logo di halaman hasil bisa diklik kembali ke beranda. Berkas yang sama (`logo.svg`) dipakai sebagai favicon.

**Navbar (halaman hasil):** `position: sticky; top: 0`, tinggi 68px, padding samping 32px, jarak antar isi 28px, latar `--nav-bg` + blur, garis bawah `--line`. Urutan dari kiri: logo + wordmark, kotak cari (560px), [kontrol mode, hanya setelah paket v4], lalu **switch tema di paling kanan** (`margin-left: auto`).

**Switch tema:** tombol berbentuk pil 64x34px, berlatar kaca dengan border `--line`. Di dalamnya ikon matahari (kiri) dan bulan (kanan), masing-masing 15px, warna `--text2`. Satu knob lingkaran 26px berwarna `--green` bergeser antara kiri (tema terang, di bawah matahari) dan kanan (tema gelap, di bawah bulan) dengan `transform: translateX(30px)`, transisi 200ms. Ikon di bawah knob berwarna `--on-green`. Elemen `<button type="button">` dengan `aria-label="Ganti tema"`. Di beranda (tanpa navbar), switch yang sama tampil mengambang di pojok kanan atas (`position: fixed; top: 22px; right: 30px`).

**Kotak cari:** pil kaca. Beranda: lebar 560px, tinggi 60px. Navbar: lebar 560px, tinggi 48px. Isi: ikon kaca pembesar (SVG inline, warna `--text` dengan opacity .7), input transparan tanpa border, tombol **"Cari"**. Saat fokus: latar `--glass2` dan ring 2px `--green`.

**Tombol "Cari":** pil, latar `--green`, teks `--on-green`, berat 700, tinggi 36px di navbar dan 44px di beranda, padding horizontal 20px / 26px. Hover: `filter: brightness(1.08)`. Loading: teks "Mencari…", nonaktif, opacity 0.6.

**Beranda:** tanpa navbar. Latar tambahan `linear-gradient(180deg, rgba(30,215,96,.22), transparent 55%)`. Dua kolom di tengah vertikal (maksimal 1100px, jarak 80px). **Kiri (rata kiri):** logo + wordmark + equalizer, judul besar dua baris ("Cari lirik." dan "Temukan lagunya." berwarna `--green`), subjudul "Ketik potongan lirik, kami urutkan lagu dari yang paling relevan.", kotak cari 560px, [kontrol mode di bawahnya, setelah paket v4]. **Kanan:** piringan hitam dengan jarum (lihat di bawah). Footer di bawah tengah (13px, `--text3`): "Dataset: Spotify Million Song Dataset · {jumlah lagu} lagu".

**Piringan dan jarum (beranda):**
- Piringan: lingkaran 380px dari CSS murni: `repeating-radial-gradient(circle, #1b1b20 0 3px, #111115 3px 6px)`, ditutup lingkaran tengah hitam, cincin `--green`, dan lubang hitam, bayangan hijau `0 20px 60px rgba(30,215,96,.25)`. **Berputar terus** (`transform: rotate`, 24 detik, linear, berulang).
- Jarum (tonearm): SVG inline 160x340px, diletakkan di pojok kanan atas piringan (`position: absolute; left: 290px; top: -30px` relatif terhadap kotak piringan 380px, `overflow: visible`). Isinya: pemberat abu `#8a8b92` di atas, lengan abu terang `#d7dadf` (garis tebal 7px, membelok sekali), kepala jarum kotak gelap `#2a2a30` berbingkai `#d7dadf`, ujung hijau, dan dudukan pivot bulat gelap `#1c1c21` bercincin `--green`. Titik pivot ada di (120, 40) dalam SVG, jadi `transform-origin: 120px 40px`. Ukuran dan posisi mengikuti `docs/references/beranda-jarum-turun.png`.
- **Status diam:** `transform: rotate(-25deg)`, jarum terangkat di luar piringan (lihat `beranda.png`).
- **Status aktif:** `transform: rotate(0deg)`, jarum menyentuh alur piringan, dan dua not hijau kecil (26px dan 16px, di kiri atas piringan) tampil dan melayang pelan.
- **Pemicu:** jarum turun saat kotak cari **fokus** (`body:has(.search:focus-within) .tonearm`) dan naik lagi saat fokus hilang. Transisi `transform` 700ms `cubic-bezier(.4,0,.2,1)`. Not: `opacity 0` saat diam, saat aktif tampil dengan animasi `translateY(0 → -10px)` 3 detik `ease-in-out` bergantian, berulang.
- Hanya hiasan visual. **Tidak ada suara dan tidak ada audio.**
- **Ikon not:** kedua not melayang memakai warna `var(--green)` lewat CSS `color` (ukuran `30px` dan `20px`) dengan markup SVG persis berikut (batang `path` memakai `fill="none"` dan `stroke`, hanya dua lingkaran yang terisi): `<svg width="UKURAN" height="UKURAN" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3" fill="currentColor"/><circle cx="18" cy="16" r="3" fill="currentColor"/></svg>`.

**Header hasil:** di bawah navbar, latar `linear-gradient(180deg, rgba(30,215,96,.30), rgba(30,215,96,.04) 80%, transparent)`, padding 28px 40px 20px. Isi berurutan: label "HASIL PENCARIAN" (setelah v4 ditambah " · LIRIK/JUDUL/ARTIS"), judul `“kata yang dicari”` 48px, lalu ringkasan 14px: "Sekitar 1.234 lagu cocok · 0,03 detik · diurutkan dari relevansi tertinggi".

**Daftar hasil:** lebar konten maksimal 1180px, di tengah, padding samping 40px. **Menampilkan 20 hasil teratas.** Berbentuk tabel `display: grid`:
`grid-template-columns: 36px 56px 1.1fr 1.7fr 170px; gap: 16px; padding: 0 16px;`

| Kolom | Isi |
|---|---|
| 1 (36px) | Nomor urut, rata kanan, 16px, `--text3` |
| 2 (56px) | Sampul lagu 48x48 |
| 3 | Judul lagu (16px, 700) di atas artis (13px, `--text2`) |
| 4 | Cuplikan lirik, `--text2`, maksimal 2 baris |
| 5 (170px) | Bar skor + angka skor |

Baris header kolom: tinggi 36px, 12px huruf besar `--text3`, garis bawah `--line`, jarak 8px ke baris pertama. Baris hasil: tinggi 76px, radius 12px, rapat. Hover baris: latar `--glass` (terang: `--glass2`). **Baris peringkat 1** selalu berlatar `--glass`.

**Keterangan akhir daftar:** setelah baris terakhir, teks tengah 13px `--text3`, padding atas 28px dan bawah 48px: "Menampilkan 20 hasil teratas dari 1.234 lagu yang cocok". Hanya tampil jika jumlah cocok melebihi yang ditampilkan.

**Sampul lagu (buatan, tanpa gambar dari luar):** kotak 48x48, radius 8px, gradasi `linear-gradient(135deg, hsl(H1 75% 52%), hsl(H2 70% 30%))` dengan ikon not putih (SVG inline, 40% dari ukuran kotak, opacity .9) di tengah. Warna dibangkitkan dari hash teks `"{judul}|{artis}"` (untuk mode artis: nama artis): `H1 = hash % 360`, `H2 = (H1 + 40 + (hash // 360) % 80) % 360`. Fungsi hash buatan sendiri di `app.py` (bukan `hash()` bawaan Python, nilainya berubah tiap proses).

**Ikon not:** not di sampul berwarna putih (`opacity: .9`) lewat CSS `color` berukuran 40% dari kotak (`19px` untuk sampul `48px`), memakai markup SVG persis berikut (batang `path` harus `fill="none"` dengan `stroke`, hanya dua lingkaran yang terisi): `<svg width="UKURAN" height="UKURAN" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3" fill="currentColor"/><circle cx="18" cy="16" r="3" fill="currentColor"/></svg>`.

**Skor relevansi:** bar setinggi 6px, latar `--bar-track`, isi gradasi `--bar-from` ke `--bar-to`, lebar = skor x 100% (minimal 2%, tidak diskalakan). Angka skor 3 desimal (`0.482`), lebar 48px, rata kanan.

**Highlight:** `<mark>` dengan latar `--mark-bg`, teks `--mark-text`, radius 4px, padding horizontal 3px. Teks di-escape dulu, baru dibungkus `<mark>`.

### Kontrol mode cari (aktif setelah paket v4)
Kontrol segmen berbentuk pil berisi tiga pilihan: **Lirik | Judul | Artis** (bawaan Lirik). Latar `--glass`, border `--line`, padding 3px. Tiap pilihan padding 6px 16px, 13px, berat 700, warna `--text2`. Pilihan aktif berlatar `--green` dengan teks `--on-green`. Pilihan adalah tautan biasa (`<a>`, tanpa JavaScript) ke `/search?q=...&mode=...`, dan mode tetap terbawa saat mencari lagi.
- **Beranda:** di bawah kotak cari, jarak 16px, rata kiri. **Navbar:** di kanan kotak cari.
- Placeholder kotak cari: Lirik "Ketik kata dari liriknya...", Judul "Ketik judul lagunya...", Artis "Ketik nama artisnya...".
- **Mode Judul:** tabel sama, kolom 4 berjudul "AWAL LIRIK" berisi awal lirik (tanpa highlight), kata cocok di-highlight pada **judul**.
- **Mode Artis:** grid `36px 56px 1fr 170px` (tanpa kolom cuplikan). Baris: nomor, sampul (dari nama artis), nama artis (16px, 700, kata cocok di-highlight) dengan "N lagu" di bawahnya (13px, `--text2`), lalu bar skor. Ringkasan: "12 artis cocok · 0,03 detik · ...". Tidak ada halaman detail artis.

## Animasi (ringan, wajib)
Hanya `transform` dan `opacity`. Tidak ada animasi `filter`, `blur`, `box-shadow`, atau `width` yang berulang.

| Animasi | Spesifikasi |
|---|---|
| Piringan beranda berputar | `rotate`, 24 detik, linear, berulang |
| Jarum turun dan naik | `rotate(-25deg ↔ 0)`, 700ms, saat kotak cari fokus |
| Not melayang | hanya saat jarum turun, 3 detik bergantian |
| Equalizer logo beranda | 4 batang `scaleY` bergantian, 1 detik, berulang, `transform-origin: bottom` |
| Baris hasil muncul | `opacity 0→1` dan `translateY(12px→0)`, 400ms, tertunda 40ms per baris, **sekali** saat halaman dibuka. **Penundaan maksimal 400ms** (baris ke-11 sampai 20 memakai penundaan yang sama dengan baris ke-10) |
| Bar skor terisi | `scaleX(0→1)`, `transform-origin: left`, 700ms, mengikuti penundaan barisnya |
| Switch tema | knob `translateX`, 200ms |
| Hover baris dan tombol | transisi `background` dan `filter` 150ms |
| Loading "Mencari…" | equalizer kecil di samping teks |

Aurora tetap statis. Hormati `@media (prefers-reduced-motion: reduce)`: matikan semua animasi dan transisi (jarum langsung berpindah tanpa gerak).

## State yang Wajib Ada
- **Beranda:** logo, judul, subjudul, kotak cari, piringan dengan jarum, footer, switch tema.
- **Loading:** tombol "Mencari…" nonaktif.
- **Hasil kosong:** kotak berlatar `--glass` radius 12px: "Tidak ada lagu yang cocok dengan '...'." dan "Coba kata kunci lain, atau gunakan kata yang lebih umum." (mode Artis: "Tidak ada artis yang cocok dengan '...'.")
- **Query hanya stopword (mode Lirik):** "Kata yang kamu masukkan terlalu umum. Coba tambahkan kata lain."
- **Index belum dibuat:** teks warna `--error`: "Indeks belum dibuat. Jalankan `python build_index.py` dulu."
- **Hover dan fokus:** semua elemen interaktif punya hover dan fokus yang terlihat (outline 2px `--green`, jarak 2px).

## Prinsip
1. Satu kotak cari, satu daftar hasil. Skor relevansi selalu mudah ditemukan mata.
2. Gelap berlapis atau terang bersih, satu aksen hijau, kaca hanya di tiga tempat.
3. Setiap elemen yang terlihat harus berfungsi, kecuali hiasan yang jelas hiasan (piringan, jarum, not).
4. Animasi hanya yang ringan, dan boleh dimatikan.
5. Hanya palet di atas. Warna lain hanya dari sampul buatan dan aurora.

## Daftar Gambar Acuan (`docs/references/`)
Paket v3 (tanpa kontrol mode): `beranda.png` (jarum terangkat), `beranda-jarum-turun.png` (jarum turun, kotak cari fokus), `beranda-terang.png`, `hasil.png` (20 baris, gelap), `hasil-terang.png`.
Paket v4 (dengan kontrol mode): `mode-beranda.png`, `mode-judul.png`, `mode-artis.png`.
