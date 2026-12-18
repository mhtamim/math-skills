---
name: geogebra-img
description: Membuat gambar grafik fungsi dan diagram geometri statis (PNG/JPG/WebP) dari perintah GeoGebra, dirender LOKAL dengan scripts/ggbimg.py tanpa internet atau API taraka.id. Gunakan untuk grafik, diagram sudut/segitiga/lingkaran pada soal, LKS, modul, slide, DOCX/PDF/HTML.
---

# Gambar Grafik & Geometri Statis (GeoGebra lokal)

Skill ini membuat **gambar statis** grafik fungsi dan diagram geometri dari perintah GeoGebra.
Rendernya dikerjakan oleh skrip **`scripts/ggbimg.py`** yang ada di folder skill ini.
**Tidak perlu jaringan**, tidak perlu `geogebra.org`, dan tidak memanggil API `taraka.id`.

Sintaks perintah dan nama parameternya sama dengan endpoint lama `https://taraka.id/ggb/ggbimg.php`.
Jadi URL lama pun bisa langsung diberikan ke skrip.

---

## 1. Cara Menjalankan

Jalur skrip: `<folder skill ini>/scripts/ggbimg.py`. Folder skill disebut "Base directory" saat skill dimuat.

```bash
# Gaya 1: argumen per parameter (paling mudah, tanpa encoding URL)
python3 scripts/ggbimg.py --cmd 'f(x)=x^2-2x-3;A=(1,-4);B=(-1,0);C=(3,0)' \
        --xmin -4 --xmax 6 --w 600 --h 450 -o grafik.png

# Gaya 2: query string / URL lama (aturan encoding pada Bagian 2 berlaku)
python3 scripts/ggbimg.py "cmd=x^2+y^2=9;O=(0,0)&xmin=-5&xmax=5&w=400&h=400" -o lingkaran.png
python3 scripts/ggbimg.py "https://taraka.id/ggb/ggbimg.php?cmd=f(x)=sin(x)&w=700&h=280" -o sin.png
```

- Keluaran: file gambar, ditambah satu baris JSON di stdout:
  `{"output": "...", "errors": [...], "window": [xmin,xmax,ymin,ymax], "size": [lebar_px, tinggi_px]}`.
  **`errors` kosong = semua perintah berhasil.** Ini pengganti header `X-GGB-Errors`.
- Format mengikuti ekstensi `-o` (`.png`, `.jpg`, `.webp`) atau parameter `--format`.
- Dependensi: `numpy`, `matplotlib`, `Pillow`. Jika belum ada:
  `pip install numpy matplotlib pillow --break-system-packages`.
- Gunakan tanda kutip tunggal `'...'` di shell supaya `$`, `!`, `(`, dan `;` tidak diolah oleh shell.

---

## 2. Aturan Menulis Perintah

1. Perintah dipisah dengan titik koma `;` atau baris baru, misalnya `f(x)=x^2;A=(1,1);g:y=2x-1`.
2. Dengan **gaya `--cmd`** tidak perlu encoding apa pun. Tulis `#`, `&`, `"`, `+`, dan spasi apa adanya.
3. Dengan **gaya query string/URL**, encode `#`→`%23`, `&`→`%26`, `"`→`%22`, dan spasi→`%20`.
   Tanda `+` boleh mentah karena tetap dibaca sebagai tambah, sama seperti server lama.
4. Nilai boolean: `1` = ya, `0` = tidak.
5. Perkalian boleh tersirat (`2x`, `3(x+1)`, `x(x-1)`). Bila ragu, tulis eksplisit: `a*x^2`, `x*sin(x)`.
   Nama gabungan seperti `ax` otomatis dibaca `a*x` asalkan `a` sudah didefinisikan.
6. Gunakan `pi`/`π` untuk π, `sqrt(x)`, `abs(x)` atau `|x|`, `ln(x)` (log natural), `lg(x)` (log basis 10), `ld(x)` (log basis 2), `x²`, `x³`.

---

## 3. Daftar Parameter

| Parameter | Arti | Bawaan |
|---|---|---|
| `cmd` | Perintah GeoGebra (wajib) | – |
| `w`, `h` | Ukuran tampilan gambar (px, 50–2000). Alias `width`, `height` | `600`, `400` |
| `scale` | Faktor ketajaman: file berukuran `w×scale` × `h×scale` px | `2` |
| `xmin`, `xmax`, `ymin`, `ymax` | Jendela tampilan. Bila sebagian kosong, dihitung agar skala x = skala y, dan posisi vertikalnya digeser otomatis supaya objek terlihat | `x: -10..10` |
| `grid`, `axes` | Grid dan sumbu (`1`/`0`) | `1`, `1` |
| `color` | `nama:warna,nama:warna`. Nama warna Inggris/Indonesia (`red`, `merah`, `biru`, `hijau`, `jingga`, `ungu`, `abu`, …) atau hex (`#ff0000`) | Palet otomatis |
| `hide` | Sembunyikan objek bantu: `hide=A,B` (objek tetap bisa dipakai perintah lain) | – |
| `labels` | `points` (label titik saja), `all` (juga fungsi/segmen bernama), `none` | `points` |
| `lw`, `ps`, `fs` | Tebal garis, jari-jari titik, ukuran huruf | `2.5`, `4`, `10` |
| `bg` | Warna latar (hex tanpa/dengan `#`, atau nama) | `ffffff` |
| `format` | `png`, `jpg`, `webp` | dari ekstensi `-o` |
| `errors=0` | Jangan cetak pesan error di gambar (tetap ada di JSON) | `1` |
| *nama slider* | Menimpa nilai `Slider`/konstanta, mis. `--a 3` atau `&a=3` | – |

---

## 4. Perintah yang Didukung

| Jenis | Sintaks |
|---|---|
| Fungsi | `f(x)=x^2-1` · `y=2x+1` · `g:y=3-x` · `x^3-x` (tanpa nama) |
| Fungsi berdomain | `f=Function(x^2,0,3)` |
| Turunan | `Derivative(f)` · `Derivative(f,2)` · `f'(x)`, `f''(x)` di dalam ekspresi |
| Konstanta / Slider | `a=2` · `a=Slider(1,5)` (memakai nilai min, atau timpa dengan `--a 3`) |
| Persamaan implisit | `x^2+y^2=9` · `x^2/9+y^2/4=1` · `2x+3y=6` · `x*y=2` · `c: x^2-y^2=1` |
| Garis tegak | `x=3` |
| Titik | `A=(1,2)` · `(1,2)` · `M=Midpoint(A,B)` · `Midpoint(s)` · `P=Point(1,2)` |
| Ruas, garis, sinar, vektor | `Segment(A,B)` · `Line(A,B)` · `Ray(A,B)` · `Vector(A,B)` · `Vector((3,2))` |
| Poligon | `Polygon(A,B,C)` · `Polygon((0,0),(4,0),(0,3))` |
| Lingkaran | `Circle(A,3)` · `Circle(A,B)` (melalui B) · `Circle(A,B,C)` (lingkaran luar) |
| Garis singgung | `Tangent(2,f)` · `Tangent(A,f)` |
| Luas | `Integral(f,0,2)` · `L=Integral(f,0,2)` (menampilkan nilai) · `IntegralBetween(f,g,0,1)` |
| Teks | `Text("Puncak",(1,-4))` · `Text("40°",A)` · mendukung `$\alpha$` (mathtext) |
| Warna | `SetColor(f,"red")` · `SetColor(A,"#2e7d32")` |
| **Sudut** *(ekstensi lokal)* | `Angle(A,B,C)`: busur sudut di **B**, dari BA ke BC berlawanan arah jarum jam, berlabel besarnya (mis. `65°`). Sudut 90° digambar sebagai tanda siku. `Angle(A,B,C,"x")` memakai label sendiri; `Angle(A,B,C,"")` tanpa label |

**Fungsi matematika:** `sin cos tan cot sec csc asin acos atan sinh cosh tanh sqrt cbrt abs ln log lg ld exp floor ceil round sign min max nroot`.

**Tidak didukung:** `Intersect`, `Sequence`, `Reflect`, `Rotate`, `Translate`, `Locus`, daftar `{...}`, pertidaksamaan, objek 3D, `If`, dan fungsi statistik.
Untuk titik potong, titik puncak, atau hasil transformasi, **hitung koordinatnya sendiri** (Python boleh dipakai), lalu gambar sebagai titik, segmen, dan teks biasa.

---

## 5. Contoh Siap Pakai

```bash
S=scripts/ggbimg.py
# Parabola lengkap: puncak dan akar
python3 $S --cmd 'f(x)=x^2-2x-3;P=(1,-4);A=(-1,0);B=(3,0)' --xmin -4 --xmax 6 --w 600 --h 450 --color f:blue,P:red -o kuadrat.png
# Sinus dan kosinus berlabel
python3 $S --cmd 'f(x)=sin(x);g(x)=cos(x)' --xmin -7 --xmax 7 --ymin -2 --ymax 2 --w 700 --h 280 --labels all -o trig.png
# Luas di bawah kurva
python3 $S --cmd 'f(x)=x^2;L=Integral(f,0,2)' --xmin -1 --xmax 3 --ymin -1 --ymax 5 --w 500 --h 400 -o luas.png
# Garis singgung
python3 $S --cmd 'f(x)=x^3-3x;Tangent(2,f);A=(2,2)' --color f:blue,A:red --xmin -4 --xmax 4 --w 500 --h 500 -o singgung.png
# Diagram geometri bersih untuk soal (tanpa grid & sumbu) + busur sudut
python3 $S --cmd 'A=(-4,0);O=(0,0);B=(4,0);C=(-2,3.46);D=(2.57,3.06);Segment(A,B);Ray(O,C);Ray(O,D);Angle(B,O,D,"(x+25)°");Angle(D,O,C,"(3x−5)°");Angle(C,O,A,"(2x+10)°")' \
  --grid 0 --axes 0 --xmin -5 --xmax 5 --w 560 --h 260 -o sudut.png
# Segitiga dengan tanda siku
python3 $S --cmd 'A=(0,0);B=(4,0);C=(0,3);Polygon(A,B,C);Angle(B,A,C);Text("5",(2.2,1.7))' --grid 0 --axes 0 --xmin -1 --xmax 5 --w 400 --h 340 -o siku.png
```

**Templat cepat**
- Grafik kuadrat: `--cmd 'f(x)=<EKSPRESI>;P=(<xp>,<yp>);A=(<x1>,0);B=(<x2>,0)' --xmin .. --xmax .. --color f:blue,P:red`
- Diagram ujian bersih: `--cmd '<PERINTAH>' --grid 0 --axes 0 --w 400 --h 300`.
  Tambahkan `--labels none` bila nama titik tidak perlu ditampilkan.

---

## 6. Alur Kerja

1. **Pahami permintaan:** tentukan fungsi/objek dan rentang koordinatnya.
2. **Hitung titik penting** (puncak, akar, titik potong, koordinat sudut) agar bisa digambar eksplisit.
   Untuk diagram sudut, hitung koordinat dengan trigonometri, mis. `(r·cos θ, r·sin θ)`, supaya gambarnya sesuai skala.
3. **Atur jendela** agar semua objek muat dengan sedikit ruang tepi.
   Untuk geometri murni, pakai `--grid 0 --axes 0` dan isi `xmin`/`xmax` saja agar lingkaran tidak lonjong.
4. **Jalankan skrip**, lalu baca JSON-nya. Bila `errors` tidak kosong, perbaiki perintahnya dan jalankan ulang.
5. **Periksa hasilnya secara visual** dengan membuka PNG memakai alat baca gambar. Pastikan tidak ada label yang bertumpuk atau terpotong.
   Bila ada, geser koordinat `Text(...)` atau lebarkan jendela.
6. **Pakai gambarnya:**
   - PDF/LaTeX: `\includegraphics[width=0.45\linewidth]{grafik.png}`
   - DOCX: sisipkan file PNG (mis. `python-docx` → `add_picture`)
   - HTML/artifact: sematkan sebagai data URI base64 (`<img src="data:image/png;base64,...">`) agar tetap tampil tanpa server
   - Chat: kirim file PNG ke pengguna. Jangan menautkan URL taraka.id.
   - Selalu sertakan teks alternatif yang menjelaskan isi gambar, mis. `alt="Grafik y = x² − 2x − 3"`.
7. Untuk banyak gambar sekaligus (mis. satu set soal), buat skrip Python kecil yang memanggil `ggbimg.render(params, out)` secara langsung:
   ```python
   import sys; sys.path.insert(0, "<folder skill>/scripts")
   from ggbimg import render
   res = render({"cmd": "f(x)=x^2", "w": 400, "h": 300, "grid": 0}, "out/fig01.png")
   assert not res["errors"], res["errors"]
   ```

---

## 7. Pemecahan Masalah

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `nama 'ax' belum didefinisikan` | `a` belum dibuat | Definisikan `a=2` dulu, atau tulis `a*x` |
| `tanda kurung tidak seimbang` / perintah gagal | Jumlah `(` dan `)` tidak sama | Hitung ulang kurungnya |
| Objek tidak terlihat | Di luar jendela tampilan | Atur `xmin`, `xmax`, `ymin`, `ymax` |
| Lingkaran tampak lonjong | Rentang x dan y tidak sebanding dengan `w:h` | Isi `xmin`/`xmax` saja; `ymin`/`ymax` dihitung otomatis |
| `perintah X belum didukung` | Di luar subset di Bagian 4 | Hitung koordinat secara manual, lalu gambar dengan titik/segmen |
| Parameter sesudah `#` hilang (gaya URL) | `#` tidak di-encode | Tulis `%23ff0000` atau pakai gaya `--color A:#ff0000` |
| Label bertumpuk | Posisi teks terlalu dekat | Geser `Text(...)`, pakai `hide=`, atau `--labels none` |
| `ModuleNotFoundError` | Pustaka belum terpasang | `pip install numpy matplotlib pillow --break-system-packages` |

*Opsional:* jika jaringan ke `https://taraka.id/ggb/ggbimg.php` tersedia dan pengguna meminta URL gambar langsung (bukan file), URL dengan parameter yang sama tetap bisa dipakai.
Fitur ekstensi lokal seperti `Angle`, `scale`, dan pemusatan otomatis tidak tersedia di server.
