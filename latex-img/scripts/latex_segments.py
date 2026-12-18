#!/usr/bin/env python3
"""
latex_segments.py — HANYA rumus yang dijadikan gambar; teks lain tetap teks asli.

Menerima teks bercampur rumus ($...$, \\(...\\), $$...$$, \\[...\\], \\begin{align*}...),
merender setiap rumus dengan latex_img.py (lokal, tanpa internet), lalu menyusun dokumen
yang teksnya tetap bisa diedit dan rumus sebarisnya sejajar garis dasar dengan teks.

Keluaran (--to):
  docx  Word: teks = run biasa (font & ukuran dapat diatur), rumus = gambar sebaris yang
        diturunkan sesuai kedalamannya; rumus display = paragraf tersendiri rata tengah.
  html  Satu file HTML mandiri: gambar base64, tinggi dalam em, vertical-align sesuai kedalaman.
  md    Markdown + folder gambar (tanpa penyejajaran garis dasar).
  json  Daftar segmen (teks / file gambar + ukuran + baseline) untuk dipakai alat lain (PPTX, Canva, dll.).

Contoh:
  python3 latex_segments.py --tex-file soal.txt --to docx -o soal.docx --font "Times New Roman" --font-size 12
  python3 latex_segments.py --tex 'Akar dari $x^2-5x+6=0$ adalah $x=2$.' --to html -o soal.html
  python3 latex_segments.py --tex-file soal.txt --to md -o soal.md --img-dir soal_img

Markah teks yang dipahami (di luar rumus):
  baris kosong = paragraf baru; baris baru atau \\\\ = pindah baris;
  \\textbf{..} tebal, \\textit{..}/\\emph{..} miring, \\underline{..} garis bawah;
  \\$ \\% \\& \\# \\_ \\{ \\} = karakter literal; ~ = spasi tak terputus; -- = tanda pisah (–).
"""
import sys, os, re, json, base64, hashlib, html

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from latex_img import split_math, env_to_inner, run as render_tex  # noqa: E402


# --------------------------------------------------------------------------- teks alternatif
ALT_MAP = [
    (r"\\left|\\right|\\displaystyle|\\,|\\;|\\:|\\!|\\quad|\\qquad", " "),
    (r"\\cdot", "·"), (r"\\times", "×"), (r"\\div", "÷"), (r"\\pm", "±"), (r"\\mp", "∓"),
    (r"\\le(q)?\b", "≤"), (r"\\ge(q)?\b", "≥"), (r"\\neq?\b", "≠"), (r"\\approx", "≈"),
    (r"\\infty", "∞"), (r"\\to\b", "→"), (r"\\Rightarrow", "⇒"), (r"\\iff", "⇔"),
    (r"\\int", "∫"), (r"\\sum", "Σ"), (r"\\prod", "Π"), (r"\\degree", "°"), (r"\\circ", "°"),
    (r"\\angle", "∠"), (r"\\perp", "⊥"), (r"\\parallel", "∥"), (r"\\in\b", "∈"),
    (r"\\alpha", "α"), (r"\\beta", "β"), (r"\\gamma", "γ"), (r"\\delta", "δ"), (r"\\Delta", "Δ"),
    (r"\\theta", "θ"), (r"\\lambda", "λ"), (r"\\mu", "μ"), (r"\\pi", "π"), (r"\\sigma", "σ"),
    (r"\\phi|\\varphi", "φ"), (r"\\omega", "ω"), (r"\\Omega", "Ω"), (r"\\varepsilon|\\epsilon", "ε"),
]
SUP = str.maketrans("0123456789+-n()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ⁽⁾")


def alt_text(tex):
    s = tex
    for _ in range(4):
        s = re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
        s = re.sub(r"\\sqrt\[([^\]]*)\]\{([^{}]*)\}", r"\1√(\2)", s)
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)
        s = re.sub(r"\\(?:text|mathrm|mathbf|operatorname|textbf|mathit)\{([^{}]*)\}", r"\1", s)
    for pat, rep in ALT_MAP:
        s = re.sub(pat, rep, s)
    s = re.sub(r"\^\{([0-9+\-n()]+)\}", lambda m: m.group(1).translate(SUP), s)
    s = re.sub(r"\^([0-9n])", lambda m: m.group(1).translate(SUP), s)
    s = re.sub(r"\\begin\{\w+\*?\}|\\end\{\w+\*?\}", " ", s)
    s = s.replace("\\\\", "; ").replace("&", " ")
    s = re.sub(r"\\([A-Za-z]+)", r"\1", s)
    s = s.replace("{", "").replace("}", "").replace("_", "")
    s = re.sub(r"\(([A-Za-z0-9]+)\)/\(([A-Za-z0-9]+)\)", r"\1/\2", s)
    s = re.sub(r"\s+", " ", s).replace("-", "−").strip()
    return s


# --------------------------------------------------------------------------- teks -> run bergaya
LITERALS = {"\\$": "$", "\\%": "%", "\\&": "&", "\\#": "#", "\\_": "_", "\\{": "{", "\\}": "}"}


def parse_text_runs(s, style=None):
    """Ubah teks bermarkah ringan menjadi daftar (teks, gaya) dan 'BR' untuk pindah baris."""
    style = dict(style or {})
    out, i, buf = [], 0, ""

    def flush():
        nonlocal buf
        if buf:
            out.append((buf, dict(style))); buf = ""

    while i < len(s):
        m = re.match(r"\\(textbf|textit|emph|underline|textsf|texttt)\{", s[i:])
        if m:
            depth, j = 1, i + m.end()
            while j < len(s) and depth:
                if s[j] == "{" and s[j - 1] != "\\": depth += 1
                elif s[j] == "}" and s[j - 1] != "\\": depth -= 1
                j += 1
            inner = s[i + m.end(): j - 1]
            flush()
            st = dict(style)
            st[{"textbf": "b", "textit": "i", "emph": "i", "underline": "u", "textsf": "sf", "texttt": "tt"}[m.group(1)]] = True
            out += parse_text_runs(inner, st)
            i = j; continue
        two = s[i:i + 2]
        if two in LITERALS:
            buf += LITERALS[two]; i += 2; continue
        if two == "\\\\" or s[i] == "\n":
            flush(); out.append("BR"); i += 2 if two == "\\\\" else 1; continue
        if two == "--":
            buf += "–"; i += 2; continue
        if s[i] == "~":
            buf += "\u00a0"; i += 1; continue
        buf += s[i]; i += 1
    flush()
    return out


# --------------------------------------------------------------------------- parse dokumen
def parse_document(text):
    """Paragraf = dipisah baris kosong. Setiap paragraf -> daftar segmen
    ('text', runs) | ('inline', tex) | ('display', tex)."""
    text = text.replace("\r\n", "\n").strip("\n")
    # lindungi baris kosong di dalam $$..$$ / lingkungan agar tidak memecah paragraf
    paras, cur = [], []
    for block in re.split(r"\n[ \t]*\n+", text):
        paras.append(block)
    doc = []
    for p in paras:
        segs = []
        for kind, s in split_math(p):
            if kind == "text":
                runs = parse_text_runs(s)
                if runs: segs.append(("text", runs))
            elif kind == "inline":
                segs.append(("inline", s.strip()))
            elif kind == "display":
                segs.append(("display", s.strip()))
            else:
                segs.append(("display", env_to_inner(s).strip()))
        # baris baru tepat sebelum/sesudah rumus display tidak perlu jadi pindah baris
        for k, (kind, val) in enumerate(segs):
            if kind != "text":
                continue
            if k + 1 < len(segs) and segs[k + 1][0] == "display":
                while val and (val[-1] == "BR" or (val[-1] != "BR" and not val[-1][0].strip())):
                    val.pop()
                if val and val[-1] != "BR":
                    val[-1] = (val[-1][0].rstrip(), val[-1][1])
            if k > 0 and segs[k - 1][0] == "display":
                while val and (val[0] == "BR" or (val[0] != "BR" and not val[0][0].strip())):
                    val.pop(0)
                if val and val[0] != "BR":
                    val[0] = (val[0][0].lstrip(), val[0][1])
        segs = [sg for sg in segs if not (sg[0] == "text" and not sg[1])]
        doc.append(segs)
    return doc


# --------------------------------------------------------------------------- render rumus
class EqRenderer:
    def __init__(self, img_dir, font_pt, dpi, color, bg):
        self.img_dir, self.font_pt, self.dpi = img_dir, font_pt, dpi
        self.color, self.bg = color, bg
        self.em_px = font_pt / 72.0 * dpi          # 1 em = ukuran huruf teks
        self.cache, self.errors = {}, []
        os.makedirs(img_dir, exist_ok=True)

    def get(self, tex, display):
        key = (tex, display)
        if key in self.cache:
            return self.cache[key]
        h = hashlib.sha1(f"{display}|{tex}|{self.font_pt}|{self.dpi}|{self.color}".encode()).hexdigest()[:10]
        path = os.path.join(self.img_dir, f"eq_{h}.png")
        p = {"tex": tex, "mode": "math", "display": "1" if display else "0", "size": f"{self.em_px:.3f}",
             "pad": "1" if not display else "2", "format": "png"}
        if self.color: p["color"] = self.color
        if self.bg: p["bg"] = self.bg
        r = render_tex(p, path)
        if r["errors"]:
            self.errors.append({"tex": tex, "errors": r["errors"]})
        w, hgt = r["size"]
        depth = r["depth"] if r["depth"] is not None else hgt * 0.25
        info = dict(file=path, tex=tex, display=display, alt=alt_text(tex),
                    w_px=w, h_px=hgt, depth_px=depth,
                    w_pt=w / self.dpi * 72, h_pt=hgt / self.dpi * 72, depth_pt=depth / self.dpi * 72,
                    h_em=hgt / self.em_px, w_em=w / self.em_px, depth_em=depth / self.em_px)
        self.cache[key] = info
        return info


# --------------------------------------------------------------------------- penulis DOCX
def write_docx(doc, eq, out, font, font_pt, align):
    from docx import Document
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    d = Document()
    st = d.styles["Normal"]
    st.font.name = font; st.font.size = Pt(font_pt)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts"); rpr.append(rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), font)
    st.paragraph_format.space_after = Pt(font_pt * 0.5)
    al = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
          "right": WD_ALIGN_PARAGRAPH.RIGHT, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]

    def lower_run(run, depth_pt):
        rPr = run._r.get_or_add_rPr()
        pos = OxmlElement("w:position")
        pos.set(qn("w:val"), str(-int(round(depth_pt * 2))))   # setengah-poin; negatif = turun
        rPr.append(pos)

    def new_par(center=False):
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else al
        return p

    for segs in doc:
        p = None
        for kind, val in segs:
            if kind == "display":
                info = eq.get(val, True)
                dp = new_par(center=True)
                dp.paragraph_format.space_before = Pt(font_pt * 0.3)
                dp.add_run().add_picture(info["file"], width=Pt(info["w_pt"]), height=Pt(info["h_pt"]))
                _set_alt(dp, info["alt"])
                p = None
                continue
            if p is None:
                p = new_par()
            if kind == "text":
                for r in val:
                    if r == "BR":
                        p.add_run().add_break(); continue
                    t, sty = r
                    run = p.add_run(t)
                    run.bold = sty.get("b") or None; run.italic = sty.get("i") or None
                    run.underline = sty.get("u") or None
                    if sty.get("tt"): run.font.name = "Consolas"
            else:
                info = eq.get(val, False)
                run = p.add_run()
                run.add_picture(info["file"], width=Pt(info["w_pt"]), height=Pt(info["h_pt"]))
                lower_run(run, info["depth_pt"])
                _set_alt(p, info["alt"])
    d.save(out)


def _set_alt(par, alt):
    """Isi teks alternatif (descr) pada gambar terakhir di paragraf, dan nolkan jarak tepi
    gambar sebaris (tanpa distT/B/L/R, LibreOffice memberi celah ±9 pt di kiri-kanan rumus)."""
    from docx.oxml.ns import qn
    inl = par._p.findall(".//" + qn("wp:inline"))
    if inl:
        for a in ("distT", "distB", "distL", "distR"):
            inl[-1].set(a, "0")
    docprs = par._p.findall(".//" + qn("wp:docPr"))
    if docprs:
        docprs[-1].set("descr", alt)
        docprs[-1].set("title", alt)


# --------------------------------------------------------------------------- penulis HTML
def write_html(doc, eq, out, font, font_pt, align, embed=True, title="Dokumen"):
    def src(info):
        if embed:
            return "data:image/png;base64," + base64.b64encode(open(info["file"], "rb").read()).decode()
        return os.path.relpath(info["file"], os.path.dirname(os.path.abspath(out)))

    parts = []
    for segs in doc:
        buf = []

        def flush():
            if buf:
                parts.append(f'<p>{"".join(buf)}</p>'); buf.clear()

        for kind, val in segs:
            if kind == "display":
                flush()
                info = eq.get(val, True)
                parts.append(f'<div class="eq"><img src="{src(info)}" alt="{html.escape(info["alt"])}" '
                             f'style="height:{info["h_em"]:.3f}em"></div>')
            elif kind == "text":
                for r in val:
                    if r == "BR":
                        buf.append("<br>"); continue
                    t, sty = r
                    t = html.escape(t)
                    if sty.get("tt"): t = f"<code>{t}</code>"
                    if sty.get("u"): t = f"<u>{t}</u>"
                    if sty.get("i"): t = f"<em>{t}</em>"
                    if sty.get("b"): t = f"<strong>{t}</strong>"
                    buf.append(t)
            else:
                info = eq.get(val, False)
                buf.append(f'<img class="m" src="{src(info)}" alt="{html.escape(info["alt"])}" '
                           f'style="height:{info["h_em"]:.3f}em;vertical-align:-{info["depth_em"]:.3f}em">')
        flush()
    css = (f"body{{font-family:{font},serif;font-size:{font_pt}pt;line-height:1.6;max-width:44em;"
           f"margin:2em auto;padding:0 1em;text-align:{align};color:#111;background:#fff}}"
           ".eq{text-align:center;margin:.6em 0}img.m{display:inline-block}")
    doc_html = (f'<!DOCTYPE html>\n<html lang="id"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1">'
                f"<title>{html.escape(title)}</title><style>{css}</style></head><body>\n"
                + "\n".join(parts) + "\n</body></html>\n")
    open(out, "w", encoding="utf-8").write(doc_html)


# --------------------------------------------------------------------------- penulis MD / JSON
def write_md(doc, eq, out):
    base = os.path.dirname(os.path.abspath(out))
    paras = []
    for segs in doc:
        line = []
        for kind, val in segs:
            if kind == "text":
                for r in val:
                    if r == "BR":
                        line.append("  \n"); continue
                    t, sty = r
                    t = t.replace("*", "\\*")
                    if sty.get("i"): t = f"*{t}*"
                    if sty.get("b"): t = f"**{t}**"
                    line.append(t)
            else:
                info = eq.get(val, kind == "display")
                rel = os.path.relpath(info["file"], base)
                img = f'![{info["alt"]}]({rel})'
                line.append(f"\n\n{img}\n\n" if kind == "display" else img)
        paras.append("".join(line).strip())
    open(out, "w", encoding="utf-8").write("\n\n".join(paras) + "\n")


def to_json(doc, eq):
    res = []
    for segs in doc:
        par = []
        for kind, val in segs:
            if kind == "text":
                par.append({"type": "text", "runs": [r if r == "BR" else {"text": r[0], **r[1]} for r in val]})
            else:
                info = eq.get(val, kind == "display")
                par.append({"type": kind, **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in info.items()}})
        res.append(par)
    return res


# --------------------------------------------------------------------------- CLI
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    o = {"to": None, "out": None, "font": "Times New Roman", "font-size": "12", "dpi": "300",
         "align": "left", "color": None, "bg": None, "img-dir": None, "embed": "1", "title": "Dokumen"}
    tex, i = None, 0
    while i < len(argv):
        a = argv[i]
        if a in ("-o", "--output"):
            o["out"] = argv[i + 1]; i += 2
        elif a == "--tex":
            tex = argv[i + 1]; i += 2
        elif a == "--tex-file":
            tex = open(argv[i + 1], encoding="utf-8").read(); i += 2
        elif a.startswith("--"):
            k = a[2:]
            if "=" in k: k, v = k.split("=", 1); i += 1
            else: v = argv[i + 1]; i += 2
            o[k] = v
        else:
            i += 1
    if tex is None or not o["out"]:
        print("galat: --tex/--tex-file dan -o wajib diisi", file=sys.stderr); return 2
    to = o["to"] or os.path.splitext(o["out"])[1].lstrip(".").lower()
    if to not in ("docx", "html", "md", "json"):
        print("galat: --to harus docx, html, md, atau json", file=sys.stderr); return 2
    font_pt = float(o["font-size"]); dpi = float(o["dpi"])
    img_dir = o["img-dir"] or os.path.splitext(o["out"])[0] + "_rumus"
    eq = EqRenderer(img_dir, font_pt, dpi, o["color"], o["bg"])
    doc = parse_document(tex)
    if to == "docx":
        write_docx(doc, eq, o["out"], o["font"], font_pt, o["align"])
    elif to == "html":
        write_html(doc, eq, o["out"], o["font"], font_pt, o["align"], embed=o["embed"] != "0", title=o["title"])
    elif to == "md":
        write_md(doc, eq, o["out"])
    else:
        json.dump(to_json(doc, eq), open(o["out"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_inline = sum(1 for k, v in eq.cache if not v)
    print(json.dumps({"output": o["out"], "to": to, "paragraphs": len(doc), "formulas": len(eq.cache),
                      "inline": n_inline, "display": len(eq.cache) - n_inline, "img_dir": img_dir,
                      "errors": eq.errors}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
