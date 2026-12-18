# math-skills

Kumpulan *skill* Claude untuk membuat gambar matematika (grafik, diagram geometri, dan rumus LaTeX) **secara lokal**, tanpa memanggil API eksternal.
Cocok untuk menyusun soal, LKS, modul ajar, slide, serta dokumen DOCX/PDF/HTML.

| Skill | Fungsi | Skrip |
|---|---|---|
| [`geogebra-img`](geogebra-img/SKILL.md) | Grafik fungsi & diagram geometri dari perintah GeoGebra (subset) | `geogebra-img/scripts/ggbimg.py` |
| [`latex-img`](latex-img/SKILL.md) | Rumus LaTeX atau teks bercampur rumus menjadi PNG/JPG/WebP/GIF | `latex-img/scripts/latex_img.py` |

<p>
  <img src="examples/grafik-kuadrat.png" width="300" alt="Grafik y = x² − 2x − 3 dengan titik puncak dan akar">
  <img src="examples/diagram-sudut.png" width="360" alt="Diagram tiga sudut pada garis lurus dengan busur berlabel">
  <img src="examples/rumus-kuadrat.png" width="220" alt="Rumus kuadrat x = (−b ± √(b² − 4ac)) / 2a">
</p>

## Memasang di Claude

1. Unduh berkas di folder [`dist/`](dist): `geogebra-img.skill` dan `latex-img.skill`.
2. Di Claude, buka **Settings → Capabilities → Skills**, lalu unggah berkas `.skill` tersebut (bila organisasi Anda mengizinkan).
3. Panggil di percakapan, misalnya: `/geogebra-img buat grafik y = x^2 - 4` atau `/latex-img rumus luas lingkaran`.

Untuk Claude Code, salin folder skill ke `~/.claude/skills/`:

```bash
git clone https://github.com/rohmita/math-skills.git
cp -r math-skills/geogebra-img math-skills/latex-img ~/.claude/skills/
```

## Memakai skrip langsung

```bash
# Grafik / geometri
python3 geogebra-img/scripts/ggbimg.py --cmd 'f(x)=x^2-2x-3;P=(1,-4)' --xmin -4 --xmax 6 --w 600 --h 450 -o grafik.png
python3 geogebra-img/scripts/ggbimg.py --cmd 'A=(0,0);B=(4,0);C=(0,3);Polygon(A,B,C);Angle(B,A,C)' --grid 0 --axes 0 -o segitiga.png

# Rumus & teks
python3 latex-img/scripts/latex_img.py --tex '\frac{-b\pm\sqrt{b^2-4ac}}{2a}' --size 48 --bg white -o rumus.png
python3 latex-img/scripts/latex_img.py --tex-file soal.txt --wrap 600 --bg white -o soal.png
```

Setiap skrip mencetak ringkasan JSON. Kolom `errors` yang kosong berarti semua perintah berhasil.
Parameternya kompatibel dengan endpoint lama `taraka.id/ggb/ggbimg.php` dan `taraka.id/ggb/latex.php`, sehingga URL lama juga bisa diberikan langsung ke skrip.

## Kebutuhan

- Python 3.9+ dengan `numpy`, `matplotlib`, dan `Pillow` (`pip install numpy matplotlib pillow`)
- Untuk `latex-img` kualitas penuh: TeX Live (`pdflatex`, paket `amsmath`, `mathtools`, `gensymb`, `standalone`, `varwidth`, `lmodern`) dan `pdftocairo` (poppler-utils).
  Tanpa LaTeX, skrip otomatis memakai matplotlib mathtext dengan fitur terbatas.

## Lisensi

MIT. Lihat [LICENSE](LICENSE).
