# Design Guide: LyricSearch

## Gaya Umum
**Tata letak ala Google, gaya glassmorphism yang ringan.** Halaman sangat sederhana: satu kotak cari dan satu daftar hasil. Kesan visualnya modern dan tenang: latar gradasi gelap (ungu ke biru) dengan permukaan kaca buram transparan. Efek kaca hanya dipakai di elemen penting supaya tetap lancar di laptop biasa.

## Warna
Jangan pakai warna di luar tabel ini.

| Nama | Nilai | Dipakai untuk |
|---|---|---|
| Latar awal | `#1B1340` | Gradasi latar (kiri atas) |
| Latar tengah | `#2A2A72` | Gradasi latar |
| Latar akhir | `#0F4C81` | Gradasi latar (kanan bawah) |
| Kaca | `rgba(255,255,255,0.10)` | Latar kartu, kotak cari, navbar |
| Kaca terang | `rgba(255,255,255,0.16)` | Hover kartu, kotak cari saat fokus |
| Garis kaca | `rgba(255,255,255,0.22)` | Border semua permukaan kaca |
| Teks utama | `#F5F3FF` | Judul, isi |
| Teks sekunder | `rgba(245,243,255,0.72)` | Artis, cuplikan, keterangan |
| Teks redup | `rgba(245,243,255,0.50)` | Catatan kecil, footer |
| Aksen | `#A78BFA` | Fokus, highlight, awal gradasi tombol |
| Aksen kedua | `#38BDF8` | Akhir gradasi tombol dan bar skor |
| Teks di atas tombol | `#140F33` | Tulisan "Cari" |
| Pesan error | `#FCA5A5` | Pesan kesalahan |
| Cadangan kaca | `rgba(30,26,80,0.88)` | Pengganti kaca jika browser tidak mendukung blur |

**Latar:** gradasi `linear-gradient(135deg, #1B1340, #2A2A72, #0F4C81)`, `background-attachment: fixed`. Di atasnya dua cahaya statis dengan `radial-gradient` (tanpa `filter: blur` dan tanpa animasi): satu ungu `rgba(167,139,250,0.45)` di kiri atas, satu biru `rgba(56,189,248,0.35)` di kanan bawah. Cahaya ini yang membuat efek kaca terlihat.

## Efek Kaca (aturan performa)
Permukaan kaca = `background` kaca + `backdrop-filter: blur(16px) saturate(140%)` + border 1px garis kaca + bayangan `0 8px 32px rgba(0,0,0,0.25)`. Sertakan `-webkit-backdrop-filter`.

- `backdrop-filter` **hanya** di: navbar hasil, kotak cari, dan kartu hasil. Tidak di tempat lain.
- Blur maksimal 16px. Kaca **tidak boleh bertumpuk** di dalam kaca.
- Maksimal 10 kartu hasil per halaman, jadi beban tetap ringan.
- Cadangan: `@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px)))` memakai warna solid "Cadangan kaca".
- Hormati `prefers-reduced-motion`: matikan transisi.

## Tipografi
Tanpa font dari internet. Pakai `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`.

| Elemen | Ukuran | Berat | Letter-spacing |
|---|---|---|---|
| Logo beranda | 64px | 700 | -0.03em |
| Logo navbar | 22px | 700 | -0.02em |
| Judul lagu (hasil) | 20px | 600 | -0.01em |
| Artis | 14px | 500 | 0 |
| Cuplikan lirik | 15px, line-height 1.6 | 400 | 0 |
| Input pencarian | 17px | 400 | 0 |
| Isi umum | 16px, line-height 1.6 | 400 | 0 |
| Keterangan kecil | 13px | 400 | 0 |

Di HP: logo beranda 44px. Logo bergradasi teks `linear-gradient(135deg, #A78BFA, #38BDF8)` (hanya logo yang boleh begini).

## Spacing
Kelipatan 4/8: `4, 8, 12, 16, 24, 32, 48, 64`.
- Lebar konten hasil maksimal 720px, di tengah. Padding samping 24px (16px di HP).
- Jarak antar kartu: 16px. Padding dalam kartu: 24px (20px di HP).

## Bentuk
| Elemen | Radius |
|---|---|
| Kotak cari, tombol | 999px (pil) |
| Kartu hasil, kotak pesan | 20px |
| Bar skor | 999px |

## Komponen

**Logo:** teks "LyricSearch", bergradasi, rata tengah di beranda, di kiri atas pada navbar. Bisa diklik kembali ke beranda.

**Kotak cari:** pil kaca, tinggi 56px di beranda dan 48px di navbar. Ikon kaca pembesar (SVG inline) di kiri, input transparan tanpa border di tengah, tombol **"Cari"** di kanan. Lebar maksimal 640px. Saat fokus: latar jadi kaca terang dan ring 2px aksen.

**Tombol "Cari":** pil, gradasi `135deg` dari aksen ke aksen kedua, teks `#140F33` berat 600, tinggi 40px (44px area sentuh), padding horizontal 20px. Hover: sedikit lebih terang (`filter: brightness(1.08)`). Loading: teks "Mencari…", nonaktif, opacity 0.6 (diatur dengan JavaScript kecil saat form disubmit).

**Navbar (halaman hasil):** menempel di atas, tinggi 64px, kaca, border bawah garis kaca. Kiri logo, kanan kotak cari (memenuhi sisa lebar sampai 640px).

**Kartu hasil:** permukaan kaca radius 20px, seluruh kartu satu blok. Isi dari atas:
1. Judul lagu (teks utama, 20px)
2. Artis (teks sekunder, 14px)
3. Cuplikan lirik (teks sekunder, 15px, maksimal 3 baris, `...` di ujung jika terpotong)
4. Baris skor: label "Relevansi" (13px, redup), angka skor 3 desimal (13px, teks utama, berat 600), lalu bar tipis setinggi 4px. Latar bar `rgba(255,255,255,0.15)`, isi bar gradasi aksen ke aksen kedua dengan lebar = skor x 100% (minimal 2% agar terlihat). Bar menunjukkan skor apa adanya, tidak diskalakan.

Hover kartu: naik 2px, latar kaca terang. Seluruh kartu tidak perlu bisa diklik (tidak ada halaman detail).

**Highlight (bonus):** `<mark>` dengan latar `rgba(167,139,250,0.35)`, teks `#F5F3FF`, radius 4px, padding horizontal 2px.

**Keterangan hasil:** di atas daftar, teks 13px redup: "Sekitar 1.234 hasil (0,03 detik)".

**Footer beranda:** teks 13px redup di tengah bawah: "Dataset: Spotify Million Song Dataset (Kaggle) · 57.xxx lagu".

## State yang Wajib Ada
- **Beranda:** logo, kotak cari, footer. Tidak ada elemen lain.
- **Loading:** tombol "Mencari…" dan nonaktif.
- **Hasil kosong:** kotak kaca radius 20px, teks ramah di tengah: "Tidak ada lagu yang cocok dengan '...'." dan saran "Coba kata kunci lain, atau gunakan kata yang lebih umum."
- **Query hanya stopword:** pesan: "Kata yang kamu masukkan terlalu umum. Coba tambahkan kata lain."
- **Index belum dibuat:** halaman error dengan kotak kaca dan teks warna error: "Indeks belum dibuat. Jalankan `python build_index.py` dulu."
- **Hover dan fokus:** semua elemen interaktif punya hover dan fokus yang terlihat (outline 2px aksen, jarak 2px).

## Responsif
- Breakpoint: HP < 640px, selain itu desktop.
- Satu kolom di semua ukuran (daftar hasil Google-like).
- HP: navbar menampilkan logo kecil (20px) dan kotak cari memenuhi sisa lebar. Beranda: kotak cari lebar penuh dikurangi padding.
- Mobile-first, area sentuh minimal 44x44px.

## Prinsip
1. Satu kotak cari, satu daftar hasil. Lebih baik kosong daripada penuh.
2. Kaca hanya di tiga tempat (navbar, kotak cari, kartu). Cantik tapi ringan.
3. Teks selalu terbaca jelas di atas latar gelap.
4. Hanya palet di atas. Tidak ada warna lain.
5. Satu aksi utama per layar: mencari.
