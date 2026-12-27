"""Create the one-page brief from the independently verified Excel results."""

from pathlib import Path

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from analysis import LATEST, OUTPUT
from verify_workbook import verify


sheets = verify()
a = sheets["Analysis"]
m = sheets["Regression"]
if a["B17"] != LATEST:
    raise ValueError("Select EES-2024-05 in Analysis B17 before rendering the May brief.")
pdf = OUTPUT / "Employee_Advocacy.pdf"
pdf.parent.mkdir(parents=True, exist_ok=True)

# Use the original fonts on macOS, with standard PDF fonts on other systems.
font_dir = Path("/System/Library/Fonts/Supplemental")
fonts = {"Sans": "Arial", "Bold": "Arial Bold", "SerifB": "Georgia Bold"}
if all((font_dir / f"{font}.ttf").is_file() for font in fonts.values()):
    for name, font in fonts.items():
        pdfmetrics.registerFont(TTFont(name, str(font_dir / f"{font}.ttf")))
    font_names = {name: name for name in fonts}
else:
    font_names = {"Sans": "Helvetica", "Bold": "Helvetica-Bold", "SerifB": "Times-Bold"}


w, h = A4
c = Canvas(str(pdf), pagesize=A4)
c.setTitle("Who would recommend their workplace?")
c.setAuthor("Seoyoung Yi")
c.setSubject("Employee advocacy at an online education company")
ink = "#132F45"
muted = "#445E70"
teal = "#006E65"
faint = "#D2DFE3"
L = 37
R = w - 37
span = R - L


def txt(x, y, t, size=10, f="Sans", fill=ink, right=False):
    t = str(t)
    f = font_names[f]
    tw = pdfmetrics.stringWidth(t, f, size)
    left = x - tw if right else x
    assert left > 15 and left + tw <= R + 1, (t, tw, left)
    c.setFillColor(HexColor(fill))
    c.setFont(f, size)
    c.drawString(left, h - y, t)
    return tw


def rule(top, colour=faint, weight=0.55):
    c.setStrokeColor(HexColor(colour))
    c.setLineWidth(weight)
    c.line(L, h - top, R, h - top)


def box(x, y, width, height, fill):
    c.setFillColor(HexColor(fill))
    c.rect(x, h - y - height, width, height, fill=1, stroke=0)


def paragraph(x, y, t, width=span, pt=10.5, lead=14.6, font="Sans", fill=ink):
    lines = []
    tmp = ""
    for word in t.split():
        test = (tmp + " " + word).strip()
        if pdfmetrics.stringWidth(test, font_names[font], pt) > width:
            lines.append(tmp)
            tmp = word
        else:
            tmp = test
    if tmp:
        lines.append(tmp)
    for i, line in enumerate(lines):
        txt(x, y + lead * i, line, pt, font, fill)

    return y + lead * (len(lines) - 1)


def pct(n):
    return f"{n:.1%}"


def count(n):
    return f"{int(n):,}"


def src_link(x, top, text, url):
    wid = txt(x, top, text, 8.5, "Bold", teal)
    c.linkURL(url, (x, h - top - 2, x + wid, h - top + 9), relative=0, thickness=0)
    return wid


rule(31, teal, 2.2)
txt(L, 50, "PEOPLE ANALYTICS     /     EMPLOYEE SURVEY", 9, "Bold", teal)
txt(R, 50, "Seoyoung Yi", 10, "Bold", muted, True)
txt(L, 88, "Who would recommend their workplace?", 23.3, "SerifB")
txt(
    L,
    110,
    "Online education company     /     Four surveys from October 2022 to May 2024     /     715 responses",
    10,
    "Sans",
    muted,
)
rule(123)
txt(L, 147, "A gap between manager support and employee advocacy", 14, "SerifB")
paragraph(
    L,
    168,
    f"From October 2022 to May 2024, the share of respondents who felt supported by their supervisor rose from {pct(a['F8'])} to {pct(a['F11'])}. The share who would recommend the company to a friend fell from {pct(a['G8'])} to {pct(a['G11'])}. In May 2024, {count(a['E17'])} of the {count(a['D11'])} employees who felt supported gave a neutral or negative recommendation rating.",
)
txt(L, 229, "What employees who felt supported said about work", 12, "Bold", teal)
box(L, 241, span, 35, ink)
txt(L + 8, 262, "Share agreeing with each statement", 9.4, "Bold", "#FFFFFF")
for x, l1, l2 in [
    (L + 327, "Recommend", f"4-5 (n = {count(a['C17'])})"),
    (L + 432, "Neutral or disagree", f"1-3 (n = {count(a['E17'])})"),
    (R - 9, "Gap", "pct. points"),
]:
    txt(x, 255, l1, 9, "Bold", "#FFFFFF", True)
    txt(x, 268, l2, 8.7, "Sans", "#E5F2F5", True)
names = {
    20: "I see opportunities to grow here.",
    21: "The workplace is friendly and productive.",
    22: "People take my opinions into account.",
    23: "My work receives a fair assessment.",
    24: "My schedule supports work-life balance.",
    25: "My pay reflects my skills and results.",
}
ordered = sorted(names, key=lambda i: -a["H" + str(i)])
for rank, row in enumerate(ordered):
    y0 = 276 + rank * 25
    if rank == 0:
        box(L, y0, span, 25, "#E2F3EF")
    elif rank % 2 == 0:
        box(L, y0, span, 25, "#F3F7F8")
    label = names[row]
    txt(L + 8, y0 + 16.4, label, 9.7, "Bold" if rank == 0 else "Sans")
    for x, key in [(L + 327, "F"), (L + 432, "G"), (R - 9, "H")]:
        v = a[key + str(row)]
        txt(
            x,
            y0 + 16.4,
            f"{v:+.1f}" if key == "H" else pct(v),
            10,
            "Bold" if key == "H" or rank == 0 else "Sans",
            teal if key == "H" else ink,
            True,
        )
rule(426)
paragraph(
    L,
    440,
    "May 2024. All 189 respondents rated supervisor support 4 or 5. Columns group them by their recommendation score. Agreement means 4 or 5 on a five-point scale. Statements are abbreviated. Gaps use unrounded values.",
    span,
    8.7,
    11.7,
    "Sans",
    muted,
)
txt(L, 485, "Career growth and workplace climate stand out", 14, "SerifB")
paragraph(
    L,
    506,
    f"Among employees who felt supported, {count(a['D20'])} of {count(a['C17'])} who would recommend the company saw real opportunities to grow, compared with {count(a['E20'])} of {count(a['E17'])} in the other group. At {a['H20']:.1f} percentage points, this was the largest gap across the six topics.",
)
paragraph(
    L,
    557,
    f"Across all {count(m['E7'])} respondents, workplace climate had the strongest adjusted association with recommendation. A one-point higher climate rating corresponded to a {m['D14']:.2f}-point higher recommendation score, holding six other ratings constant. The comparable estimate for career growth was {m['D13']:.2f} points.",
)
box(L, 607, span, 91, "#EAF4F2")
box(L, 607, 3, 91, teal)
txt(L + 14, 629, "What HR could test next", 12, "Bold", teal)
paragraph(
    L + 14,
    648,
    "Pilot a career conversation in two teams. Ask each manager and employee to agree on one skill to build and a project where the employee can practice it. After 90 days, repeat the growth, climate and recommendation questions in pilot and comparison teams. Share the results and the next action with staff.",
    span - 28,
    10.1,
    13.2,
)
rule(715)
txt(L, 733, "METHOD AND SOURCE", 8.6, "Bold", teal)
paragraph(
    L,
    749,
    f"Ordinary least squares regression used the original 1-5 scores for the six topics above and supervisor support to estimate recommendation ratings (R² = {m['G7']:.3f}). The results describe associations within one company. The survey cannot establish causation or track individual employees across waves.",
    span,
    8.8,
    11.6,
    "Sans",
    muted,
)
x = L
x += txt(x, 795, "Data: Vitalii Kaplan, ", 8.5, "Sans", muted)
x += src_link(
    x,
    795,
    "Employee Engagement Survey",
    "https://www.kaggle.com/datasets/vitaliikaplan/employee-engagement-survey",
)
x += txt(x, 795, ", Kaggle v3. Four files combined and analyzed under ", 8.5, "Sans", muted)
src_link(x, 795, "CC BY-NC 4.0", "https://creativecommons.org/licenses/by-nc/4.0/")
c.showPage()
c.save()
print("Wrote output/Employee_Advocacy.pdf")
