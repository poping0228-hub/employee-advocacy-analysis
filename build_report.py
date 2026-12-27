"""Create the one-page brief from verified Excel results and survey-level tests."""

from pathlib import Path

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from analysis import LATEST, OUTPUT, read_waves, survey_inference
from verify_workbook import verify


sheets = verify()
a = sheets["Analysis"]
m = sheets["Regression"]
if a["B17"] != LATEST:
    raise ValueError("Select EES-2024-05 in Analysis B17 before rendering the May brief.")
intervals, group_p, contrast_p, slope_p = survey_inference(dict(read_waves())[LATEST])
largest_p = max(group_p.values())
group_result = "all adjusted p < 0.001" if largest_p < 0.001 else f"largest adjusted p = {largest_p:.4f}"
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
txt(L, 229, "How the two recommendation groups differed in May 2024", 12, "Bold", teal)
box(L, 241, span, 35, ink)
txt(L + 8, 262, "Share agreeing with each statement", 9.4, "Bold", "#FFFFFF")
for x, l1, l2 in [
    (L + 257, "Recommend", f"4-5 (n = {count(a['C17'])})"),
    (L + 353, "Neutral or disagree", f"1-3 (n = {count(a['E17'])})"),
    (L + 420, "Gap", "pct. points"),
    (R - 9, "95% CI", "pct. points"),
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
    for x, key in [(L + 257, "F"), (L + 353, "G"), (L + 420, "H")]:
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
    code = int(a[f"C{row}"][1:])
    low, high = intervals[code]
    txt(R - 9, y0 + 16.4, f"{low:.1f} to {high:.1f}", 9.6, "Sans", muted, True)
rule(426)
paragraph(
    L,
    440,
    f"The table covers {count(a['D11'])} respondents who rated support 4 or 5. Agreement means 4 or 5. Gaps use unrounded shares. Each gap has a pointwise 95% confidence interval (CI). Two-sided Fisher's exact tests found differences across six topics ({group_result}).",
    span,
    8.8,
    11.5,
    "Sans",
    muted,
)
txt(L, 488, "What the evidence says about growth, pay and climate", 14, "SerifB")
paragraph(
    L,
    509,
    f"Growth opportunities drew positive ratings from {count(a['D20'])} of {count(a['C17'])} employees who would recommend the company and {count(a['E20'])} of {count(a['E17'])} in the other group. The growth gap exceeded the pay gap by {a['H20'] - a['H25']:.1f} percentage points. That difference was statistically inconclusive (exploratory Welch test, p = {contrast_p:.3f}).",
)
paragraph(
    L,
    560,
    f"Across all {count(m['E7'])} May responses, a one-point higher workplace climate rating corresponded to a {m['D14']:.2f}-point higher recommendation score, holding six other ratings constant (adjusted p = {slope_p[12]:.4f}). The estimate for growth was {m['D13']:.2f} points (adjusted p = {slope_p[29]:.3f}). Only climate met the 5% threshold in this model.",
)
box(L, 607, span, 91, "#EAF4F2")
box(L, 607, 3, 91, teal)
txt(L + 14, 629, "What HR could test next", 12, "Bold", teal)
paragraph(
    L + 14,
    648,
    "Ask employees which skills they want to build and what makes it hard to get help from colleagues. Pilot a mentored assignment in two teams. After 90 days, share how many assignments started and repeat the growth, climate and recommendation questions in pilot and comparison teams.",
    span - 28,
    10.1,
    13.2,
)
rule(715)
txt(L, 733, "METHOD AND SOURCE", 8.6, "Bold", teal)
paragraph(
    L,
    749,
    f"Holm adjustment covers six Fisher tests and, separately, seven OLS slopes. Intervals use Newcombe's method. Welch's test compares groups on each person's binary growth rating minus their binary pay rating (unadjusted). OLS uses 1-5 scores and HC3 robust errors (R² = {m['G7']:.3f}). The surveys cannot establish causation or track individuals over time.",
    span,
    8.8,
    11.6,
    "Sans",
    muted,
)
x = L
x += txt(x, 807, "Vitalii Kaplan, ", 8.5, "Sans", muted)
x += src_link(
    x,
    807,
    "Employee Engagement Survey",
    "https://www.kaggle.com/datasets/vitaliikaplan/employee-engagement-survey",
)
x += txt(x, 807, ", Kaggle v3. Four files combined under ", 8.5, "Sans", muted)
src_link(x, 807, "CC BY-NC 4.0", "https://creativecommons.org/licenses/by-nc/4.0/")
src_link(
    R - 62,
    807,
    "View notebook",
    "https://github.com/poping0228-hub/employee-advocacy-analysis/blob/main/employee_advocacy.ipynb",
)
c.showPage()
c.save()
print("Wrote output/Employee_Advocacy.pdf")
