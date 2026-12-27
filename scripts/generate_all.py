# -*- coding: utf-8 -*-
"""
Tight, zero-gap IEEE two-column publisher that emits BOTH:
  1. main.tex  (Compact Overleaf-ready IEEEtran LaTeX with flushend & placeins)
  2. main.pdf  (Tight, balanced IEEE two-column PDF via ReportLab, zero giant gaps)
Solo author ONLY: Pankaj Ahirwar (GitHub + LinkedIn, zero affiliations/email).
"""
import html
import re
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

import paper_part1 as p1
import paper_part2 as p2

ALL_ITEMS = p1.SECTIONS_PART1 + p2.SECTIONS_PART2
REFS = p2.REFERENCES

# Varied friendly callout labels so the paper doesn't feel repetitive/robotic
BOX_LABELS = [
    "Quick Analogy",
    "Think of It Like This",
    "Plain-English Picture",
    "How to Picture It",
    "Reality Check",
    "Why This Matters",
    "Core Takeaway",
    "Bottom Line",
]


def to_latex(s: str) -> str:
    s = html.unescape(s)
    s = s.replace("\\", "\\textbackslash{}")
    s = s.replace("&", "\\&")
    s = s.replace("%", "\\%")
    s = s.replace("$", "\\$")
    s = s.replace("#", "\\#")
    s = s.replace("_", "\\_")
    s = s.replace("—", "---")
    s = s.replace("–", "--")
    s = s.replace("“", "``").replace("”", "''")
    s = s.replace("’", "'").replace("‘", "`")
    return s


def write_latex(path="main.tex"):
    lines = [
        r"\documentclass[conference]{IEEEtran}",
        r"\usepackage{cite}",
        r"\usepackage{amsmath,amssymb,amsfonts}",
        r"\usepackage{graphicx}",
        r"\usepackage{textcomp}",
        r"\usepackage{xcolor}",
        r"\usepackage{booktabs}",
        r"\usepackage{url}",
        r"\usepackage[hidelinks]{hyperref}",
        r"\usepackage{tcolorbox}",
        r"\usepackage{placeins}",
        r"\usepackage{flushend}",
        "",
        r"% Compact IEEE spacing to eliminate large blank gaps",
        r"\setlength{\textfloatsep}{8pt plus 2pt minus 2pt}",
        r"\setlength{\floatsep}{6pt plus 2pt minus 2pt}",
        r"\setlength{\intextsep}{6pt plus 2pt minus 2pt}",
        r"\setlength{\dbltextfloatsep}{8pt plus 2pt minus 2pt}",
        r"\setlength{\dblfloatsep}{6pt plus 2pt minus 2pt}",
        r"\renewcommand{\arraystretch}{1.12}",
        r"\setlength{\tabcolsep}{4pt}",
        "",
        r"% Custom compact callout box for easy reading",
        r"\newtcolorbox{simplebox}[1][]{",
        r"  colback=gray!10,",
        r"  colframe=black!65,",
        r"  fonttitle=\bfseries\small,",
        r"  boxsep=3pt, left=5pt, right=5pt, top=3pt, bottom=3pt,",
        r"  before skip=5pt, after skip=5pt,",
        r"  title={#1}",
        r"}",
        "",
        r"\begin{document}",
        "",
        rf"\title{{{to_latex(p1.TITLE_MAIN)} \\",
        rf"\large {to_latex(p1.TITLE_SUB)}}}",
        "",
        rf"\author{{\IEEEauthorblockN{{{p1.AUTHOR}}}",
        r"\IEEEauthorblockA{GitHub: \url{https://github.com/pankajj74} \quad | \quad LinkedIn: \url{https://linkedin.com/in/pankaj-ahirwar}}}",
        "",
        r"\maketitle",
        "",
        r"\begin{abstract}",
        to_latex(p1.ABSTRACT),
        r"\end{abstract}",
        "",
        r"\begin{IEEEkeywords}",
        to_latex(p1.KEYWORDS),
        r"\end{IEEEkeywords}",
        "",
        r"\begin{simplebox}[Paper Snapshot (5 Quick Lines)]",
        to_latex(p1.TLDR_LINES),
        r"\end{simplebox}",
        "",
    ]

    box_idx = 0
    for kind, val in ALL_ITEMS:
        if kind == "h1":
            clean = re.sub(r"^[IVX]+\.\s*", "", html.unescape(val))
            lines.append(rf"\section{{{to_latex(clean)}}}")
            lines.append("")
        elif kind == "h2":
            clean = re.sub(r"^[A-Z]\.\s*", "", html.unescape(val))
            lines.append(rf"\subsection{{{to_latex(clean)}}}")
            lines.append("")
        elif kind == "p":
            lines.append(to_latex(val))
            lines.append("")
        elif kind == "b":
            lines.append(r"\begin{itemize}")
            lines.append(r"\item " + to_latex(val))
            lines.append(r"\end{itemize}")
            lines.append("")
        elif kind == "box":
            t, body = val
            label = BOX_LABELS[box_idx % len(BOX_LABELS)]
            box_idx += 1
            lines.append(rf"\begin{{simplebox}}[{label}: {to_latex(t)}]")
            lines.append(to_latex(body))
            lines.append(r"\end{simplebox}")
            lines.append("")
        elif kind == "eq":
            _, latex_eq, expl = val
            lines.append(r"\begin{equation}")
            lines.append(latex_eq)
            lines.append(r"\end{equation}")
            expl_tex = (
                expl.replace("<i>e</i><sup><i>j</i>&#8736;<i>H</i>(<i>f</i><sub><i>k</i></sub>, <i>t</i>)</sup>", r"$e^{j \angle H(f_k, t)}$")
                    .replace("|<i>H</i>(<i>f</i><sub><i>k</i></sub>, <i>t</i>)|", r"$|H(f_k, t)|$")
                    .replace("<i>H</i>(<i>f</i><sub><i>k</i></sub>, <i>t</i>)", r"$H(f_k, t)$")
                    .replace("<i>f</i><sub><i>k</i></sub>", r"$f_k$")
                    .replace("<i>t</i>", r"$t$")
            )
            expl_tex = expl_tex.replace("—", "---").replace("–", "--")
            lines.append(expl_tex)
            lines.append("")
        elif kind == "table":
            cap, headers, rows, widths, wide = val
            env = "table*" if wide else "table"
            placement = "[!t]" if wide else "[!htbp]"
            lines.append(rf"\begin{{{env}}}{placement}")
            lines.append(r"\centering")
            lines.append(r"\footnotesize")
            clean_cap = re.sub(r"^TABLE\s+[IVX]+\.\s*", "", html.unescape(cap))
            lines.append(rf"\caption{{{to_latex(clean_cap)}}}")
            total_cm = 16.0 if wide else 8.0
            col_spec = "".join(f"p{{{w*total_cm:.2f}cm}}" for w in widths)
            lines.append(rf"\begin{{tabular}}{{@{{}}{col_spec}@{{}}}}")
            lines.append(r"\toprule")
            lines.append(" & ".join(rf"\textbf{{{to_latex(h)}}}" for h in headers) + r" \\ \midrule")
            for r in rows:
                lines.append(" & ".join(to_latex(c) for c in r) + r" \\")
            lines.append(r"\bottomrule")
            lines.append(r"\end{tabular}")
            lines.append(rf"\end{{{env}}}")
            lines.append("")
        elif kind == "fig":
            fname, cap, _, wide = val
            env = "figure*" if wide else "figure"
            placement = "[!t]" if wide else "[!htbp]"
            wspec = r"0.90\textwidth" if wide else r"\columnwidth"
            clean_cap = re.sub(r"^Fig\.\s*\d+\.\s*", "", html.unescape(cap))
            lines.append(rf"\begin{{{env}}}{placement}")
            lines.append(r"\centering")
            lines.append(rf"\includegraphics[width={wspec}]{{{fname}}}")
            lines.append(rf"\caption{{{to_latex(clean_cap)}}}")
            lines.append(rf"\end{{{env}}}")
            lines.append("")

    lines.append(r"\begin{thebibliography}{00}")
    for i, ref in enumerate(REFS, start=1):
        txt = re.sub(r"^\[\d+\]\s*", "", ref)
        lines.append(rf"\bibitem{{ref{i}}} {to_latex(txt)}")
    lines.append(r"\end{thebibliography}")
    lines.append("")
    lines.append(r"\end{document}")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"LATEX_WRITTEN: {path} ({len(lines)} lines)")


# ------------------------------------------------------------------
# Tight, Zero-Gap IEEE Two-Column PDF Builder (ReportLab)
# ------------------------------------------------------------------
PAGE_W, PAGE_H = letter
MARGIN_L = 0.54 * inch
MARGIN_R = 0.54 * inch
MARGIN_T = 0.54 * inch
MARGIN_B = 0.52 * inch
GUTTER = 0.22 * inch

FULL_W = PAGE_W - MARGIN_L - MARGIN_R
COL_W = (FULL_W - GUTTER) / 2.0


def footer_cb(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 8.2)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawCentredString(PAGE_W / 2.0, 0.30 * inch, f"— {doc.page} —")
    canvas.restoreState()


def build_pdf(path="main.pdf"):
    doc = BaseDocTemplate(
        path,
        pagesize=letter,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title=p1.TITLE,
        author=p1.AUTHOR,
    )

    std_h = PAGE_H - MARGIN_T - MARGIN_B

    f_full = Frame(MARGIN_L, MARGIN_B, FULL_W, std_h, id="full",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    f_l = Frame(MARGIN_L, MARGIN_B, COL_W, std_h, id="left",
                leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    f_r = Frame(MARGIN_L + COL_W + GUTTER, MARGIN_B, COL_W, std_h, id="right",
                leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    doc.addPageTemplates([
        PageTemplate(id="FullPage", frames=[f_full], onPage=footer_cb),
        PageTemplate(id="TwoCol", frames=[f_l, f_r], onPage=footer_cb),
    ])

    # Crisp, compact IEEE typography
    s_title = ParagraphStyle(
        "Title", fontName="Times-Bold", fontSize=18.5, leading=22.0,
        alignment=TA_CENTER, spaceAfter=4, spaceBefore=6,
        textColor=colors.HexColor("#111111")
    )
    s_subtitle = ParagraphStyle(
        "SubTitle", fontName="Times-Roman", fontSize=11.0, leading=13.6,
        alignment=TA_CENTER, spaceAfter=6, textColor=colors.HexColor("#222222")
    )
    s_author = ParagraphStyle(
        "Author", fontName="Times-Roman", fontSize=12.0, leading=14.5,
        alignment=TA_CENTER, spaceAfter=2, textColor=colors.HexColor("#222222")
    )
    s_author_links = ParagraphStyle(
        "AuthorLinks", fontName="Times-Roman", fontSize=8.9, leading=11.2,
        alignment=TA_CENTER, spaceAfter=10, textColor=colors.HexColor("#1d4ed8")
    )
    s_abs_hdr = ParagraphStyle(
        "AbsHdr", fontName="Times-BoldItalic", fontSize=9.8, leading=12,
        alignment=TA_CENTER, spaceAfter=5, textColor=colors.HexColor("#111111")
    )
    s_abs = ParagraphStyle(
        "Abs", fontName="Times-Roman", fontSize=9.2, leading=12.4,
        alignment=TA_JUSTIFY, leftIndent=14, rightIndent=14, spaceAfter=8
    )
    s_kw = ParagraphStyle(
        "KW", fontName="Times-Roman", fontSize=8.9, leading=11.6,
        alignment=TA_JUSTIFY, leftIndent=14, rightIndent=14, spaceAfter=10
    )
    s_h1 = ParagraphStyle(
        "H1", fontName="Times-Bold", fontSize=9.6, leading=11.8,
        alignment=TA_CENTER, spaceBefore=9, spaceAfter=4,
        textColor=colors.HexColor("#111111")
    )
    s_h2 = ParagraphStyle(
        "H2", fontName="Times-BoldItalic", fontSize=8.9, leading=11.0,
        alignment=TA_LEFT, spaceBefore=6.5, spaceAfter=2.5,
        textColor=colors.HexColor("#1a1a1a")
    )
    s_body = ParagraphStyle(
        "Body", fontName="Times-Roman", fontSize=8.45, leading=10.6,
        alignment=TA_JUSTIFY, spaceAfter=3.8, firstLineIndent=9
    )
    s_bullet = ParagraphStyle(
        "Bullet", fontName="Times-Roman", fontSize=8.25, leading=10.3,
        alignment=TA_JUSTIFY, leftIndent=10, firstLineIndent=-5.5, spaceAfter=2.6
    )
    s_cap = ParagraphStyle(
        "Cap", fontName="Times-Roman", fontSize=7.4, leading=9.0,
        alignment=TA_CENTER, spaceBefore=2.5, spaceAfter=4.5,
        textColor=colors.HexColor("#222222")
    )
    s_th = ParagraphStyle(
        "TH", fontName="Times-Bold", fontSize=7.0, leading=8.4,
        alignment=TA_LEFT, textColor=colors.HexColor("#111111")
    )
    s_tc = ParagraphStyle(
        "TC", fontName="Times-Roman", fontSize=6.85, leading=8.2,
        alignment=TA_LEFT, textColor=colors.HexColor("#1f1f1f")
    )
    s_eq_math = ParagraphStyle(
        "EQMath", fontName="Times-Roman", fontSize=10.2, leading=12.6,
        alignment=TA_CENTER, textColor=colors.HexColor("#1a2f4a")
    )
    s_eq_expl = ParagraphStyle(
        "EQE", fontName="Times-Italic", fontSize=7.85, leading=9.9,
        alignment=TA_JUSTIFY, spaceBefore=2, spaceAfter=4.5,
        textColor=colors.HexColor("#333333")
    )
    s_ref = ParagraphStyle(
        "Ref", fontName="Times-Roman", fontSize=7.5, leading=9.2,
        alignment=TA_JUSTIFY, leftIndent=14, firstLineIndent=-14, spaceAfter=2.6
    )

    def make_box(header_text, body, width=COL_W, font_sz=8.0):
        hs = ParagraphStyle("BH", fontName="Times-Bold", fontSize=font_sz, leading=font_sz + 1.8,
                            textColor=colors.white)
        bs = ParagraphStyle("BB", fontName="Times-Roman", fontSize=font_sz, leading=font_sz + 2.3,
                            alignment=TA_JUSTIFY, textColor=colors.HexColor("#1b1f26"))
        t = Table(
            [[Paragraph(header_text, hs)],
             [Paragraph(body, bs)]],
            colWidths=[width],
        )
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#364252")),
            ("BACKGROUND", (0, 1), (0, 1), colors.HexColor("#f0f3f7")),
            ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#364252")),
            ("TOPPADDING", (0, 0), (0, 0), 3.0),
            ("BOTTOMPADDING", (0, 0), (0, 0), 3.0),
            ("TOPPADDING", (0, 1), (0, 1), 4.0),
            ("BOTTOMPADDING", (0, 1), (0, 1), 4.2),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        return t

    def make_table(headers, rows, widths, width_total):
        data = [[Paragraph(h, s_th) for h in headers]]
        for r in rows:
            data.append([Paragraph(c, s_tc) for c in r])
        col_w = [w * width_total for w in widths]
        tbl = Table(data, colWidths=col_w, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.black),
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
            ("LINEBELOW", (0, -1), (-1, -1), 0.9, colors.black),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f7fa")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 3.2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3.2),
        ]))
        return tbl

    story = []

    # ================== CLEAN FULL-WIDTH PAGE 1 ==================
    story.append(Paragraph(p1.TITLE_MAIN, s_title))
    story.append(Paragraph(p1.TITLE_SUB, s_subtitle))
    story.append(Paragraph(p1.AUTHOR, s_author))
    story.append(Paragraph(
        'GitHub: <a href="https://github.com/pankajj74" color="#1d4ed8"><u>https://github.com/pankajj74</u></a>'
        ' &nbsp;&nbsp;|&nbsp;&nbsp; '
        'LinkedIn: <a href="https://linkedin.com/in/pankaj-ahirwar" color="#1d4ed8"><u>https://linkedin.com/in/pankaj-ahirwar</u></a>',
        s_author_links
    ))
    story.append(Paragraph("ABSTRACT", s_abs_hdr))
    story.append(Paragraph(f"<b>{p1.ABSTRACT}</b>", s_abs))
    story.append(Paragraph(f"<b><i>Index Terms—</i>{p1.KEYWORDS}</b>", s_kw))
    story.append(make_box("Paper Snapshot (5 Quick Lines)", p1.TLDR_LINES, width=FULL_W - 0.3 * inch, font_sz=9.0))
    story.append(Spacer(1, 14))

    toc_rows = [
        ["I.", "Introduction (Seeing Without Cameras)", "VI.", "Four Real-World Perspectives (4 POVs)"],
        ["II.", "Basic Concepts Explained Simply", "VII.", "Privacy, Ethics, and Law (DPDP &amp; GDPR)"],
        ["III.", "Past Research &amp; Reality Check", "VIII.", "How to Stay Safe &amp; The Future"],
        ["IV.", "How WiFi-DensePose Works (Step-by-Step)", "IX.", "Conceptual 3D Visualizer &amp; Future Practical Work"],
        ["V.", "Limitations &amp; Real-World Problems", "X.", "Conclusion &amp; 26 IEEE References"],
    ]
    toc_data = [[Paragraph("<b>Sec.</b>", s_th), Paragraph("<b>Chapter Title</b>", s_th),
                 Paragraph("<b>Sec.</b>", s_th), Paragraph("<b>Chapter Title</b>", s_th)]]
    for row in toc_rows:
        toc_data.append([Paragraph(f"<b>{row[0]}</b>", s_tc), Paragraph(row[1], s_tc),
                         Paragraph(f"<b>{row[2]}</b>", s_tc), Paragraph(row[3], s_tc)])
    toc_tbl = Table(toc_data, colWidths=[0.38 * inch, 3.12 * inch, 0.38 * inch, 3.12 * inch])
    toc_tbl.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.HexColor("#364252")),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor("#364252")),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, colors.HexColor("#364252")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f6f8fb")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.2),
    ]))
    story.append(Paragraph("TABLE OF CONTENTS (AT A GLANCE)", s_cap))
    story.append(toc_tbl)

    story.append(NextPageTemplate("TwoCol"))
    story.append(PageBreak())

    # ================== CONTINUOUS, ZERO-GAP TWO-COLUMN BODY ==================
    # Queue Figs. 5–8 so we pair Figs. 5+6 tightly on one page and Figs. 7+8 on the next!
    paired_3d_figs = {}
    box_idx = 0

    for kind, val in ALL_ITEMS:
        if kind == "h1":
            story.append(Paragraph(val, s_h1))
        elif kind == "h2":
            story.append(Paragraph(val, s_h2))
        elif kind == "p":
            story.append(Paragraph(val, s_body))
        elif kind == "b":
            story.append(Paragraph(f"• {val}", s_bullet))
        elif kind == "box":
            t, body = val
            label = BOX_LABELS[box_idx % len(BOX_LABELS)]
            box_idx += 1
            story.append(KeepTogether([Spacer(1, 2), make_box(f"{label}: {t}", body, width=COL_W), Spacer(1, 4)]))
        elif kind == "eq":
            plain, _, expl = val
            box = Table([[Paragraph(plain + " &nbsp;&nbsp;&nbsp; (1)", s_eq_math)]], colWidths=[COL_W])
            box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f2f5fa")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#8095b0")),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ]))
            story.append(KeepTogether([Spacer(1, 2), box, Paragraph(expl, s_eq_expl)]))
        elif kind == "table":
            cap, headers, rows, widths, _ = val
            tbl = make_table(headers, rows, widths, COL_W)
            story.append(KeepTogether([Spacer(1, 3), Paragraph(cap, s_cap), tbl, Spacer(1, 4.5)]))
        elif kind == "fig":
            fname, cap, _, _ = val
            if fname in ("pose_walking_3d.png", "pose_fall_3d.png", "pose_privacy_noise_3d.png", "python_3d_combined_grid.png"):
                paired_3d_figs[fname] = (fname, cap)
                if fname == "python_3d_combined_grid.png":
                    # Emit tight 2-per-page visual plates for Figs. 5+6 and Figs. 7+8!
                    def add_plate(pair_names, plate_title):
                        story.append(NextPageTemplate("FullPage"))
                        story.append(PageBreak())
                        story.append(Paragraph(plate_title, s_h1))
                        story.append(Spacer(1, 6))
                        for fn in pair_names:
                            f_path, f_cap = paired_3d_figs[fn]
                            with PILImage.open(f_path) as im:
                                iw, ih = im.size
                            tw = FULL_W * 0.90
                            th = tw * (ih / iw)
                            if th > 4.05 * inch:
                                th = 4.05 * inch
                                tw = th * (iw / ih)
                            story.append(KeepTogether([
                                Image(f_path, width=tw, height=th),
                                Paragraph(f_cap, s_cap),
                                Spacer(1, 10),
                            ]))

                    add_plate(
                        ["pose_walking_3d.png", "pose_fall_3d.png"],
                        "CONCEPTUAL 3D VISUALIZATION PLATES — THREE.JS INTERACTIVE MODEL (FIGS. 5–6)"
                    )
                    add_plate(
                        ["pose_privacy_noise_3d.png", "python_3d_combined_grid.png"],
                        "CONCEPTUAL 3D VISUALIZATION PLATES — PRIVACY NOISE &amp; PYTHON 3D GRID (FIGS. 7–8)"
                    )
                    story.append(NextPageTemplate("TwoCol"))
                    story.append(PageBreak())
            else:
                # Diagrams 1–4 flow tightly inline in two-column body — ZERO blank gaps!
                with PILImage.open(fname) as im:
                    iw, ih = im.size
                tw = COL_W
                th = tw * (ih / iw)
                story.append(KeepTogether([Spacer(1, 3), Image(fname, width=tw, height=th), Paragraph(cap, s_cap), Spacer(1, 3)]))

    story.append(Paragraph("REFERENCES", s_h1))
    for r in REFS:
        story.append(Paragraph(r, s_ref))

    doc.build(story)
    print(f"PDF_BUILT: {path}")


if __name__ == "__main__":
    write_latex("main.tex")
    build_pdf("main.pdf")
