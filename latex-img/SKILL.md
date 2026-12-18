---
name: latex-img
description: Merender rumus LaTeX menjadi gambar (PNG/JPG/WebP/GIF) secara LOKAL tanpa API taraka.id. Bisa merender teks utuh, atau HANYA rumusnya (latex_segments.py) sehingga teks tetap teks asli di DOCX/HTML/Markdown dengan rumus sebaris sejajar garis dasar. Untuk soal, LKS, modul, slide, chat.
---

# Merender Teks & Rumus Matematika (LaTeX lokal)

Skill ini mengubah rumus LaTeX, atau teks berisi rumus, menjadi file gambar.
Rendernya dikerjakan oleh skrip **`scripts/latex_img.py`** di folder skill ini, memakai LaTeX yang terpasang (`pdflatex`/`xelatex` + `pdftocairo`).
**Tidak perlu jaringan** dan tidak memanggil API `taraka.id`.
Bila LaTeX tidak tersedia, skrip otomatis memakai **matplotlib mathtext** dengan fitur terbatas.

Parameter, penanda rumus, dan perilakunya sama dengan endpoint lama `https://taraka.id/ggb/latex.php`. URL lama pun bisa langsung diberikan ke skrip.

**Dua cara pakai:**
1. **Seluruh teks jadi satu gambar** → `scripts/latex_img.py` (Bagian 1–5).
2. **Hanya rumus yang jadi gambar, teks tetap teks asli** → `scripts/latex_segments.py` (Bagian 6).
   **Pilih cara ini untuk dokumen yang masih akan diedit** (DOCX, HTML, Markdown, Moodle, LMS), supaya teksnya bisa diketik ulang, dicari, dan diterjemahkan.

> **Kapan tidak perlu gambar:** bila keluarannya sendiri dibuat dengan LaTeX (PDF lewat pdflatex) atau berupa HTML yang bisa memuat KaTeX/MathJax, tulis rumusnya langsung di sana.
> Skill ini untuk tempat yang butuh **file gambar**: DOCX, PPTX, kanvas, email, chat, atau gambar soal.

---

## 1. Cara Menjalankan

Jalur skrip: `<folder skill ini>/scripts/latex_img.py`.

```bash
# Gaya 1: argumen langsung (tanpa encoding URL; pakai kutip tunggal agar $ dan \ aman di shell)
python3 scripts/latex_img.py --tex 'Akar dari $x^2-5x+6=0$ adalah $x=2$ dan $x=3$.' --bg white -o kalimat.png
python3 scripts/latex_img.py --tex '\frac{-b\pm\sqrt{b^2-4ac}}{2a}' --size 48 --bg white -o rumus.png

# Gaya 2: teks panjang dari file (setara POST pada server lama; maksimal 20.000 karakter)
python3 scripts/latex_img.py --tex-file soal.txt --wrap 600 --bg white -o soal.png

# Gaya 3: query string / URL lama (aturan encoding pada Bagian 3 berlaku)
python3 scripts/latex_img.py "tex=Sistem:%0A\begin{align*}2x%2By%26=5\\x-y%26=1\end{align*}&bg=white" -o sistem.png
```

- Keluaran: file gambar, ditambah satu baris JSON di stdout:
  `{"output", "mode", "engine", "errors", "notes", "size", "em_px", "baseline", "depth"}`.
  **`errors` kosong = sukses** (pengganti header `X-Latex-Errors`). `mode` berisi `text`/`math` (pengganti `X-Latex-Mode`). `engine` berisi `pdflatex`, `xelatex`, atau `mathtext`.
  Pada mode `math`, `baseline` (jarak garis dasar dari tepi atas, px) dan `depth` (bagian rumus di bawah garis dasar, px) dipakai untuk menyejajarkan rumus sebaris dengan teks. Ini pengganti header `X-Latex-Baseline`.
  Di HTML: `style="vertical-align:-{depth}px"`. Di Word: turunkan run sebesar `depth`.
- Format mengikuti ekstensi `-o` (`.png`, `.jpg`, `.webp`, `.gif`) atau `--format`.
- Kebutuhan: `Pillow`, ditambah `pdflatex` (paket `amsmath`, `mathtools`, `gensymb`, `xcolor`, `standalone`, `varwidth`, `lmodern`) dan `pdftocairo` (poppler) untuk kualitas penuh.
  Cek dengan `which pdflatex pdftocairo`. Bila tidak ada, cadangan mathtext butuh `matplotlib`.

---

## 2. Mode & Penanda Rumus

Mode `auto` (bawaan) bekerja seperti server lama:
- **Teks (`text`)** bila ada minimal satu penanda: `$...$` yang tidak di-escape, `\(...\)`, `\[...\]`, atau `\begin{equation|align|gather|multline}`.
- **Rumus (`math`)** bila tidak ada penanda sama sekali. Seluruh masukan dianggap satu rumus.
- Paksa dengan `--mode text`, misalnya untuk teks biasa tanpa rumus, atau `--mode math`.

| Penanda | Hasil |
|---|---|
| `$...$` atau `\(...\)` | Rumus sebaris, tidak dipotong saat bungkus baris |
| `$$...$$` atau `\[...\]` | Rumus terpisah: baris sendiri, rata tengah |
| `\begin{equation}`…, `equation*` | Rumus terpisah |
| `\begin{align*}`… (`align`, `gather`, `multline`) | Multibaris, diratakan pada `&` |
| `\$` | Simbol dolar biasa (mis. `\$5`) |
| tanpa penanda | Satu rumus utuh |

---

## 3. Parameter

| Parameter | Fungsi | Bawaan |
|---|---|---|
| `tex` | Isi teks/rumus (alias `latex`, `q`, `eq`, `text`; atau `--tex-file`). Maks. 20.000 karakter | wajib |
| `mode` | `auto`, `text`, `math` | `auto` |
| `size` | Ukuran huruf dalam piksel per em (8–300) | `28` teks, `40` rumus |
| `wrap` | Lebar baris maksimum (px, mode teks); kata turun baris otomatis | tanpa batas |
| `align` | `left`, `center`, `right` (rumus display tetap di tengah) | `left` |
| `display` | Mode rumus: `1` gaya display, `0` gaya sebaris (pecahan/Σ kecil) | `1` |
| `color` | Warna huruf: nama (`navy`, `red`, …) atau hex (`#1f4e9c`) | hitam |
| `bg` | Latar: nama/hex; kosong = transparan (putih untuk JPG). **Isi `white`** agar aman di tema gelap | transparan |
| `pad` | Jarak tepi (px) | `0,25 × size` |
| `w`, `h` | Kanvas tetap (px). Di mode teks, `w` jadi batas bungkus (`w − 2·pad`). Konten di tengah dan diperkecil bila tidak muat | menyesuaikan |
| `fit` | `1` bersama `w`/`h`: konten diperbesar sampai memenuhi kanvas | `0` |
| `format` | `png`, `jpg`, `webp`, `gif` | dari ekstensi `-o` |
| `errors` | `0` = jangan cetak pesan error di gambar (tetap ada di JSON) | `1` |

**Encoding** hanya diperlukan pada gaya query string/URL: `+`→`%2B`, `&`→`%26`, `#`→`%23`, spasi→`%20`, baris baru→`%0A`.
Pada gaya `--tex`/`--tex-file` tulis apa adanya. Baris baru yang sungguhan berarti pindah baris, dan baris kosong berarti paragraf baru.

---

## 4. Sintaks yang Didukung

Mesin LaTeX sungguhan, jadi semua yang ada di daftar server lama didukung, ditambah perintah standar `amsmath`/`amssymb`/`mathtools` lainnya.

**Mode teks**
- Pindah baris: baris baru, `\\`, `\newline`. Paragraf: baris kosong atau `\par`.
- Gaya: `\textbf`, `\textit`, `\emph`, `\texttt`, `\textsf`, `\underline`, `\textcolor{red}{..}`.
- Karakter khusus: `\%`, `\&`, `\#`, `\_`, `\{`, `\}`, `~`, `--`, huruf beraksen (é, ü).
- Daftar bernomor: tulis sebagai baris biasa, `1. Langkah satu` (baris baru) `2. Langkah dua`.

**Mode matematika**
- `\frac \dfrac \tfrac \cfrac \binom \sqrt{x} \sqrt[n]{x}`, pangkat/indeks, `f'(x)`
- `\sum \prod \int \iint \iiint \oint \bigcup \bigcap` (`\limits`/`\nolimits`), `\lim \max \min \sup \inf \det \gcd \operatorname{..}`
- `\left( \right)`, `\left. \right|`, `\middle|`, `\big`…`\Bigg`
- `matrix pmatrix bmatrix Bmatrix vmatrix Vmatrix smallmatrix cases dcases aligned gathered array{c|c}` (`&`, `\\`, `\hline`)
- Aksen: `\hat \bar \vec \dot \ddot \tilde \overline \underline \widehat \overrightarrow \overbrace{..}^{..} \underbrace{..}_{..}`
- Simbol: huruf Yunani, `\le \ge \ne \approx \equiv \in \subset \cup \cap \to \Rightarrow \iff \infty \partial \nabla \pm \times \div \cdot \angle \degree \perp \parallel \therefore`
- Font: `\mathbb \mathbf \mathrm \mathcal \mathfrak \mathscr \mathsf \mathtt \boldsymbol \bm`
- `\text{..}`, `\color{red}`, `\boxed{..}`, `\overset`, `\underset`, `\stackrel`, `\phantom`, spasi `\, \; \quad \qquad`, `\pmod{n}`
- **Unicode** (α β γ θ π ≤ ≥ ≠ ± × ° ∠ ⊥ ∞ …) otomatis diubah ke perintah LaTeX yang setara, jadi `Sudut α = 40°` langsung bisa dipakai.

**Tidak didukung:** TikZ, chemfig, siunitx, `\newcommand`/`\def`, `\section`, `itemize`/`enumerate`, `tabular`, `\includegraphics`, `\cite`/`\ref`.
Untuk diagram, pakai skill **geogebra-img**.
Perintah yang tidak dikenal tetap menghasilkan gambar, sedangkan pesan errornya dicetak merah di bawah gambar dan tercatat di `errors`.

Cadangan **mathtext** (hanya bila LaTeX tidak ada) tidak mendukung `align`, `cases`, matriks, `\text`, `\textbf`, dan `\left...\right` multibaris.
Bila `engine` = `mathtext`, sederhanakan rumusnya atau pecah menjadi beberapa gambar.

---

## 5. Contoh Siap Pakai

```bash
L=scripts/latex_img.py
python3 $L --tex 'Akar dari $x^2-5x+6=0$ adalah $x=2$ dan $x=3$.' --bg white -o 1.png
python3 $L --tex 'Rumus kuadrat:
$$x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}$$
dengan $a\neq 0$.' --bg white -o 2.png
python3 $L --tex "Diketahui \$f(x)=3x^2+2x\$, maka \$f'(x)=6x+2\$ dan \$\\int_0^1 f(x)\\,dx=2\$." --wrap 420 --bg white -o 3.png
python3 $L --tex '\textbf{Teorema Pythagoras.} Pada segitiga siku-siku berlaku \[a^2+b^2=c^2.\]' --bg white -o 4.png
python3 $L --tex 'Sistem:
\begin{align*}2x+y&=5\\x-y&=1\end{align*}
Jadi $x=2$, $y=1$.' --bg white -o 5.png
python3 $L --tex '\frac{-b\pm\sqrt{b^2-4ac}}{2a}' --size 48 --bg white -o 6.png
python3 $L --tex 'f(x)=\begin{cases}x^2 & x\ge0\\-x & x<0\end{cases}' --bg white -o 7.png
python3 $L --tex '\angle ABC = 40\degree' --display 0 --size 22 --bg white -o sebaris.png   # untuk disisip di tengah teks
```

Catatan shell: di dalam kutip tunggal, `'` tidak bisa ditulis. Untuk `f'(x)` pakai kutip ganda dengan `\$` dan `\\` seperti contoh 3, atau simpan teksnya ke file lalu pakai `--tex-file`.

---

## 6. Hanya Rumus yang Dijadikan Gambar (`latex_segments.py`)

Skrip ini menerima teks bercampur rumus, merender **setiap rumus saja** menjadi PNG lewat `latex_img.py`, lalu menyusun dokumen yang **teksnya tetap teks asli**:

| `--to` | Hasil |
|---|---|
| `docx` | Teks berupa run Word biasa (font dan ukuran bisa diatur). Rumus sebaris jadi gambar kecil yang **diturunkan sesuai kedalamannya** agar sejajar garis dasar. Rumus display jadi paragraf tersendiri rata tengah. Setiap gambar diberi teks alternatif. |
| `html` | Satu file HTML mandiri dengan gambar base64. Tinggi rumus dalam `em` (ikut membesar bersama teks), `vertical-align` sesuai kedalaman. Pakai `--embed 0` untuk menyimpan gambar sebagai file terpisah. |
| `md` | Markdown dengan `![alt](file.png)` dan folder gambar. Tidak ada penyejajaran garis dasar. |
| `json` | Daftar segmen (teks, atau file gambar beserta ukuran pt/px/em, `depth`, dan alt) untuk alat lain, misalnya `python-pptx` atau Canva. |

```bash
python3 scripts/latex_segments.py --tex-file soal.txt --to docx -o soal.docx --font "Times New Roman" --font-size 12
python3 scripts/latex_segments.py --tex-file soal.txt --to html -o soal.html
python3 scripts/latex_segments.py --tex 'Akar dari $x^2-5x+6=0$ adalah $x=2$.' --to md -o soal.md --img-dir soal_img
```

**Format masukan** (berkas teks biasa, mis. `soal.txt`):
```text
\textbf{Soal 1.} Tentukan akar-akar persamaan $x^2-5x+6=0$. Untuk $ax^2+bx+c=0$ berlaku
$$x_{1,2}=\frac{-b\pm\sqrt{b^2-4ac}}{2a}$$
sehingga diperoleh $x=2$ atau $x=3$.

\textbf{Soal 2.} Selesaikan sistem
\begin{align*}2x+y&=5\\x-y&=1\end{align*}
lalu tentukan $\angle ABC = 40\degree$. Harga \$5 naik 10\% -- \emph{perhatikan satuan}.
```
- Baris kosong = paragraf baru; baris baru atau `\\` = pindah baris.
  Baris baru tepat sebelum/sesudah rumus display diabaikan.
- Rumus: `$...$` / `\(...\)` → sebaris (`display=0`); `$$...$$` / `\[...\]` / `align*` / `gather*` / `equation` → display.
- Markah teks: `\textbf{}` tebal, `\textit{}`/`\emph{}` miring, `\underline{}`, `\texttt{}`; `\$ \% \& \# \_` literal; `~` spasi tak terputus; `--` tanda pisah.

**Opsi:**

| Opsi | Arti | Bawaan |
|---|---|---|
| `--to` | `docx`, `html`, `md`, `json` (atau dari ekstensi `-o`) | dari `-o` |
| `--font`, `--font-size` | Huruf teks dan ukurannya (pt). Rumus diskalakan agar 1 em rumus = ukuran huruf ini | `Times New Roman`, `12` |
| `--dpi` | Ketajaman gambar rumus | `300` |
| `--align` | Perataan paragraf teks: `left`, `center`, `right`, `justify` | `left` |
| `--color`, `--bg` | Warna rumus; latar gambar rumus (kosong = transparan) | hitam, transparan |
| `--img-dir` | Folder PNG rumus. Rumus yang sama hanya dirender sekali | `<nama-output>_rumus` |
| `--embed` | HTML: `1` = gambar base64 di dalam file, `0` = berkas terpisah | `1` |

Keluaran JSON di stdout: `{"output", "paragraphs", "formulas", "inline", "display", "img_dir", "errors"}`.
`errors` berisi rumus yang gagal beserta pesannya.

**Memakai dari Python** (mis. menyisipkan ke DOCX buatan sendiri):
```python
import sys; sys.path.insert(0, "<folder skill>/scripts")
from latex_segments import parse_document, EqRenderer
eq = EqRenderer("rumus", font_pt=12, dpi=300, color=None, bg=None)
info = eq.get(r"\frac{1}{2}", display=False)   # file, w_pt, h_pt, depth_pt, h_em, depth_em, alt
```

**Catatan:**
- Rumus tetap berupa gambar, jadi tidak bisa diedit di Word.
  Bila pengguna perlu rumus yang bisa diedit, sarankan persamaan asli Word (OMML, misalnya lewat pandoc), atau KaTeX/MathJax di HTML.
- Periksa hasil DOCX secara visual, misalnya `soffice --headless --convert-to pdf soal.docx` lalu lihat halamannya.

---

## 7. Alur Kerja

1. **Tentukan konten:** teks + rumus (bungkus rumus dengan `$...$` / `$$...$$`) atau rumus tunggal (tanpa `$`).
2. **Atur keterbacaan:**
   - Tambahkan `--bg white`, kecuali pengguna meminta latar transparan.
   - Teks panjang (soal/penjelasan): **selalu `--wrap 600`** atau selebar tampilan tujuan.
   - Rumus yang disisipkan di tengah baris teks: `--display 0 --size 20` sampai `24`.
3. **Jalankan skrip**, lalu baca JSON-nya. Bila `errors` tidak kosong, perbaiki sumber LaTeX dan jalankan ulang.
4. **Periksa hasil secara visual** dengan membuka PNG-nya, terutama untuk teks panjang dan `align`.
5. **Pakai gambarnya:**
   - DOCX/HTML berisi teks + rumus: **pakai `latex_segments.py` (Bagian 6)**, bukan satu gambar besar.
   - Satu rumus ke DOCX: `python-docx` → `add_picture`. Lebar cetak ≈ lebar px ÷ dpi.
   - Satu rumus ke HTML/artifact: data URI base64 `<img src="data:image/png;base64,..." alt="..." style="vertical-align:-{depth}px">`
   - Chat: kirim file PNG-nya.
   - Selalu beri `alt` yang mudah dibaca manusia, tanpa kode LaTeX mentah, mis. `alt="Akar dari x² − 5x + 6 = 0 adalah x = 2 dan x = 3"`.
6. Untuk banyak gambar sekaligus, panggil dari Python:
   ```python
   import sys; sys.path.insert(0, "<folder skill>/scripts")
   from latex_img import run
   res = run({"tex": r"Jika $x=2$, maka $x^2=4$.", "bg": "white", "wrap": "600", "format": "png"}, "out/r1.png")
   assert not res["errors"], res["errors"]
   ```

---

## 8. Pemecahan Masalah

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Seluruh kalimat miring dan spasi hilang | Tidak ada penanda `$`, jadi terbaca sebagai `math` | Bungkus rumus dengan `$...$` atau tambahkan `--mode text` |
| `penutup $ tidak ditemukan` | Jumlah `$` ganjil | Pasangkan setiap `$`; tulis `\$` untuk tanda dolar |
| `Undefined control sequence` | Perintah salah ketik atau tidak tersedia | Periksa ejaan; hindari makro kustom |
| `+` hilang / rumus setelah `&` terpotong (gaya URL) | Tidak di-encode | `+`→`%2B`, `&`→`%26`, atau pakai gaya `--tex` |
| Gambar terlalu lebar | Teks panjang tanpa batas | Tambahkan `--wrap 600` atau `--w` |
| Tidak terbaca di tema gelap | Latar transparan | `--bg white` |
| Rumus sebaris di DOCX/HTML naik-turun dari baris teks | Gambar disisipkan tanpa koreksi garis dasar | Pakai `latex_segments.py`, atau turunkan sebesar `depth` dari JSON |
| Rumus di DOCX tampak terlalu besar/kecil dibanding teks | Ukuran render tidak cocok dengan huruf dokumen | `latex_segments.py --font-size` sama dengan ukuran huruf dokumen |
| `engine: mathtext` dan rumus rusak | LaTeX tidak terpasang | Sederhanakan rumus, atau pasang TeX Live (`texlive-latex-extra`, `poppler-utils`) bila lingkungan mengizinkan |

*Opsional:* jika jaringan ke `https://taraka.id/ggb/latex.php` tersedia dan pengguna meminta URL gambar langsung (bukan file), URL dengan parameter yang sama tetap bisa dipakai.
