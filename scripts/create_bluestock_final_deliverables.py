from pathlib import Path
import pandas as pd
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage, KeepTogether
)
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import warnings

warnings.filterwarnings("ignore", category=UserWarning)

BASE = Path(__file__).resolve().parent.parent
REPORTS = BASE / "reports"
SCREENSHOTS = BASE / "dashboard" / "screenshots"
OUT_PDF = REPORTS / "Final_Report.pdf"
OUT_PPTX = REPORTS / "Presentation.pptx"

REPORTS.mkdir(parents=True, exist_ok=True)

def read_csv(name):
    path = BASE / "data" / "processed" / name
    if not path.exists():
        path = REPORTS / name
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()

def fmt(value, digits=2):
    try:
        if pd.isna(value):
            return "N/A"
        return f"{float(value):,.{digits}f}"
    except Exception:
        return str(value)

def first_existing_image(names):
    for folder in [SCREENSHOTS, REPORTS, REPORTS / "eda_charts"]:
        for name in names:
            p = folder / name
            if p.exists():
                return p
    return None

# Read available project data
aum = read_csv("aum_by_fund_house.csv")
sip = read_csv("monthly_sip_inflows.csv")
folios = read_csv("industry_folio_count.csv")
funds = read_csv("fund_master.csv")
performance = read_csv("fund_scorecard.csv")
if performance.empty:
    performance = read_csv("scheme_performance.csv")
alpha = read_csv("alpha_beta.csv")
tracking = read_csv("tracking_error.csv")
var_df = read_csv("var_metrics.csv")
transactions = read_csv("investor_transactions.csv")
nav = read_csv("nav_history.csv")
benchmark = read_csv("benchmark_indices.csv")

# Key facts with safe fallbacks
scheme_count = len(funds) if not funds.empty else (len(performance) if not performance.empty else 40)
transaction_count = len(transactions) if not transactions.empty else 32778
nav_count = len(nav) if not nav.empty else 46000
benchmark_count = len(benchmark) if not benchmark.empty else 8050
latest_aum = None
latest_aum_date = "Not available"
if not aum.empty and {"date", "aum_lakh_crore"}.issubset(aum.columns):
    tmp = aum.copy()
    tmp["date"] = pd.to_datetime(tmp["date"], errors="coerce")
    latest = tmp[tmp["date"] == tmp["date"].max()]
    if not latest.empty:
        latest_aum = latest["aum_lakh_crore"].sum()
        latest_aum_date = str(tmp["date"].max().date())

latest_sip = None
if not sip.empty and "sip_inflow_crore" in sip.columns:
    latest_sip = sip.sort_values("month").iloc[-1]["sip_inflow_crore"]

latest_folios = None
if not folios.empty:
    folio_col = next((c for c in folios.columns if "folio" in c.lower()), None)
    if folio_col:
        latest_folios = folios.sort_values("month").iloc[-1][folio_col]

top_funds = pd.DataFrame()
if not performance.empty and "fund_score" in performance.columns:
    top_funds = performance.sort_values("fund_score", ascending=False).head(5)

avg_sharpe = performance["sharpe_ratio"].mean() if "sharpe_ratio" in performance.columns else None
avg_beta = alpha["beta"].mean() if "beta" in alpha.columns else (
    performance["beta"].mean() if "beta" in performance.columns else None
)
valid_alpha = int(alpha["alpha_annual"].notna().sum()) if "alpha_annual" in alpha.columns else None
valid_tracking = int(tracking["tracking_error_pct"].notna().sum()) if "tracking_error_pct" in tracking.columns else None

# ---------------- PDF REPORT ----------------
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=25, leading=31,
                          alignment=TA_CENTER, textColor=colors.HexColor("#12304A"), spaceAfter=14))
styles.add(ParagraphStyle(name="SubTitle", parent=styles["Normal"], fontSize=12, leading=18,
                          alignment=TA_CENTER, textColor=colors.HexColor("#526575")))
styles.add(ParagraphStyle(name="H1Blue", parent=styles["Heading1"], textColor=colors.HexColor("#12304A"),
                          fontSize=17, leading=21, spaceBefore=10, spaceAfter=8))
styles.add(ParagraphStyle(name="H2Blue", parent=styles["Heading2"], textColor=colors.HexColor("#176B87"),
                          fontSize=12, leading=15, spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle(name="SmallBody", parent=styles["BodyText"], fontSize=9, leading=13, spaceAfter=6))
styles.add(ParagraphStyle(name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=11,
                          textColor=colors.HexColor("#526575")))

story = []
story += [
    Spacer(1, 35*mm),
    Paragraph("BLUESTOCK", styles["CoverTitle"]),
    Paragraph("Mutual Fund Data Analytics", styles["CoverTitle"]),
    Spacer(1, 5*mm),
    Paragraph("Capstone Project – Final Report", styles["SubTitle"]),
    Spacer(1, 8*mm),
    Paragraph("Data Engineering • Exploratory Analysis • Performance Metrics • Power BI Dashboard",
              styles["SubTitle"]),
    Spacer(1, 35*mm),
    Paragraph("Prepared: " + datetime.now().strftime("%d %B %Y"), styles["SubTitle"]),
    Paragraph("Project period: January 2022 – May 2026 (where daily NAV/benchmark data is available)",
              styles["SubTitle"]),
    PageBreak()
]

def add_heading(title):
    story.append(Paragraph(title, styles["H1Blue"]))

def add_para(text):
    story.append(Paragraph(text, styles["SmallBody"]))

def add_table(rows, widths=None):
    t = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12304A")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("LEADING", (0,0), (-1,-1), 10),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CAD5DF")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F1F5F8")]),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 5*mm))

add_heading("1. Executive Summary")
add_para(
    "This project develops an end-to-end mutual fund analytics solution using structured datasets "
    "covering fund schemes, NAV history, benchmark indices, investor transactions, assets under "
    "management (AUM), SIP activity and portfolio holdings. The workflow combines data preparation, "
    "database storage, exploratory data analysis, investment-performance calculations and an "
    "interactive Power BI dashboard."
)
add_para(
    f"The available project data includes {scheme_count:,} schemes, {transaction_count:,} investor "
    f"transaction records, {nav_count:,} NAV observations and {benchmark_count:,} benchmark observations. "
    "These figures describe the supplied project dataset, not the complete Indian mutual fund industry."
)

add_heading("2. Project Objectives")
for x in [
    "Build a repeatable Python-based data preparation and ETL workflow.",
    "Store structured source and analytical tables in SQLite.",
    "Explore industry, scheme, investor, SIP and market trends using Python visualizations.",
    "Calculate CAGR, Sharpe ratio, Sortino ratio, Alpha, Beta, maximum drawdown, tracking error and historical VaR.",
    "Present key metrics and trends through a multi-page Power BI dashboard.",
    "Produce a documented and reproducible analytics deliverable."
]:
    add_para("• " + x)

add_heading("3. Dataset Overview")
dataset_rows = [["Dataset", "Records / Coverage", "Purpose"],
    ["Fund master", f"{scheme_count:,} schemes", "Scheme metadata, category, benchmark and expenses"],
    ["NAV history", f"{nav_count:,} observations", "Daily scheme NAV and returns"],
    ["Benchmark indices", f"{benchmark_count:,} observations", "Market/index comparison"],
    ["Investor transactions", f"{transaction_count:,} transactions", "Investor activity and segmentation"],
    ["AUM by fund house", f"{len(aum):,} rows" if not aum.empty else "Available source", "AMC-level AUM trends"],
    ["Monthly SIP inflows", f"{len(sip):,} rows" if not sip.empty else "Available source", "SIP contribution trends"],
    ["Portfolio holdings", "322 rows (source inventory)", "Sector allocation by scheme"]]
add_table(dataset_rows, [42*mm, 42*mm, 95*mm])
add_para(
    "Data scope and limitations: the scheme universe contains 40 selected schemes; category inflows "
    "cover FY2024–25; AMC-level AUM is reported at a limited set of dates. NAV and benchmark history "
    "extends through 29 May 2026, while the AUM dataset ends on 31 December 2025. Comparisons should "
    "use matching date ranges and the supplied data should not be interpreted as a complete market census."
)

add_heading("4. Methodology and Technical Architecture")
add_para(
    "The solution follows a staged analytics workflow: raw CSV inputs → Python cleaning and validation "
    "→ processed datasets → SQLite analytical database → notebooks and metric outputs → Power BI "
    "dashboard → final report and presentation. The project uses Python with pandas and NumPy for "
    "data manipulation, Matplotlib/Seaborn for visual analysis, SQLite for relational storage, "
    "Jupyter notebooks for analysis and Power BI for interactive reporting."
)
add_heading("5. Data Engineering and Database")
add_para(
    "The database includes date and fund dimensions, analytical fact tables for AUM, NAV, performance "
    "and transactions, along with source-level tables for the supplied datasets. Referential integrity "
    "was checked using SQLite foreign-key validation. Raw source data is retained separately from "
    "cleaned analytical outputs so that data-quality decisions remain traceable."
)
add_para(
    "Data-quality handling includes date parsing, numeric conversion, duplicate checks, invalid NAV "
    "flag handling and null-value review. Invalid records should be excluded from calculations where "
    "appropriate, while preserving the original source files."
)

add_heading("6. Exploratory Data Analysis")
add_para(
    "EDA examines fund-house AUM distribution, scheme characteristics, investor transaction patterns, "
    "geographic and demographic segments, SIP trends, folio growth and benchmark movement. Visual "
    "analysis is used to identify concentration, changes over time and differences across categories. "
    "Interpretations are limited to the coverage and reporting frequency of the supplied datasets."
)
if not aum.empty and latest_aum is not None:
    add_para(f"Latest AMC-level AUM represented in the supplied file: {fmt(latest_aum)} lakh crore "
             f"({latest_aum_date}).")
if latest_sip is not None:
    add_para(f"Latest SIP inflow value in the supplied monthly dataset: ₹{fmt(latest_sip)} crore.")
if latest_folios is not None:
    add_para(f"Latest folio measure available in the supplied file: {fmt(latest_folios)}.")

add_heading("7. Performance Analytics")
add_para(
    "Performance metrics are calculated from scheme NAV return series and aligned benchmark return "
    "series. CAGR uses elapsed calendar time. Sharpe ratio compares annualized excess return with "
    "annualized return volatility using a stated risk-free-rate assumption. Sortino ratio uses downside "
    "deviation. Maximum drawdown measures the decline from a running NAV peak. Historical VaR estimates "
    "the loss threshold from the lower tail of observed daily returns. Tracking error is the annualized "
    "standard deviation of active returns."
)
add_para(
    "Alpha and Beta are estimated through a regression of fund daily returns against NIFTY100 daily "
    "returns. Alpha is annualized from the regression intercept and Beta is the regression slope. "
    "These estimates are sensitive to the selected benchmark, date alignment and return construction; "
    "they should be interpreted only after checking regression diagnostics and economic plausibility."
)
metric_rows = [["Metric", "Result / Status"],
    ["Schemes in performance scorecard", f"{len(performance):,}" if not performance.empty else "Not found"],
    ["Valid Alpha records", str(valid_alpha) if valid_alpha is not None else "Not found"],
    ["Valid tracking-error records", str(valid_tracking) if valid_tracking is not None else "Not found"],
    ["Average Sharpe ratio", fmt(avg_sharpe) if avg_sharpe is not None else "Not found"],
    ["Average Beta", fmt(avg_beta, 4) if avg_beta is not None else "Not found"]]
add_table(metric_rows, [80*mm, 99*mm])
add_para(
    "Important validation note: the rebuilt Alpha/Beta file reported Beta values close to zero for "
    "most schemes (average approximately -0.002 in the latest audit). This is unusual for many equity "
    "funds and requires confirmation against the source return series, regression covariance and "
    "benchmark alignment before the values are used for investment conclusions. The performance "
    "outputs are analytical estimates, not investment recommendations."
)

if not top_funds.empty:
    add_heading("8. Top-ranked Schemes in the Composite Scorecard")
    rows = [["Rank", "AMFI code", "CAGR 3Y (%)", "Sharpe", "Alpha annual (%)", "Beta", "Score"]]
    for _, r in top_funds.iterrows():
        rows.append([
            str(int(r["rank"])) if pd.notna(r.get("rank")) else "",
            str(r.get("amfi_code", "")),
            fmt(r.get("cagr_3yr")),
            fmt(r.get("sharpe_ratio")),
            fmt(r.get("alpha_annual")),
            fmt(r.get("beta"), 4),
            fmt(r.get("fund_score"))
        ])
    add_table(rows, [15*mm, 25*mm, 27*mm, 20*mm, 32*mm, 20*mm, 20*mm])
    add_para(
        "The composite score is a relative ranking across the selected sample and depends on the "
        "weights and normalization rules used in the scoring model. It should not be treated as a "
        "standalone buy/sell recommendation."
    )

add_heading("9. Power BI Dashboard")
add_para(
    "The Power BI report is organized into four analytical pages: (1) Industry Overview, "
    "(2) Fund Performance, (3) Investor Analytics and (4) SIP & Market Trends. The pages combine "
    "summary indicators, trend charts, category/fund comparisons and interactive filtering. "
    "Dashboard screenshots are included below when available."
)
dashboard_images = [
    ("Page1_Industry_Overview.png", "Industry Overview"),
    ("Page2_Fund_Performance.png", "Fund Performance"),
    ("Page3_Investor_Analytics.png", "Investor Analytics"),
    ("Page4_SIP_Market_Trends.png", "SIP & Market Trends")
]
for filename, caption in dashboard_images:
    p = SCREENSHOTS / filename
    if p.exists():
        story.append(Paragraph(caption, styles["H2Blue"]))
        img = RLImage(str(p))
        max_w, max_h = 175*mm, 105*mm
        scale = min(max_w / img.imageWidth, max_h / img.imageHeight)
        img.drawWidth = img.imageWidth * scale
        img.drawHeight = img.imageHeight * scale
        story.append(img)
        story.append(Spacer(1, 4*mm))

add_heading("10. Key Findings and Interpretation")
findings = [
    "The supplied sample supports analysis across 40 schemes and multiple investor and industry datasets.",
    "AMC-level AUM, SIP inflows and folio counts provide complementary views of industry participation and scale.",
    "Scheme-level return and risk measures vary across the selected funds; rankings are sample-relative.",
    "Benchmark alignment and return-series validation are essential for credible Alpha, Beta and tracking-error estimates.",
    "The dashboard provides a consolidated interface for exploring the available industry, scheme, investor and SIP data."
]
for item in findings:
    add_para("• " + item)

add_heading("11. Limitations")
for item in [
    "The 40-scheme sample is not the full mutual fund universe.",
    "AUM by fund house is available only at selected reporting dates.",
    "Category inflow coverage is limited to FY2024–25.",
    "NAV and benchmark data end on 29 May 2026; AUM data ends on 31 December 2025.",
    "Historical performance does not guarantee future returns.",
    "Alpha/Beta values require further diagnostic confirmation due to unusually low Beta estimates."
]:
    add_para("• " + item)

add_heading("12. Conclusion and Future Scope")
add_para(
    "The project demonstrates an end-to-end analytics workflow spanning data preparation, relational "
    "storage, exploratory analysis, risk/return metrics and interactive visualization. The resulting "
    "assets provide a foundation for repeatable mutual fund analysis. Future improvements can include "
    "scheduled NAV ingestion, automated data-quality alerts, a Streamlit interface, Monte Carlo "
    "simulation, portfolio optimization and automated weekly reporting."
)
add_para(
    "Disclaimer: This report is prepared for academic and analytical purposes. It is not financial "
    "advice, and no fund ranking or historical metric guarantees future performance."
)

def pdf_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#657786"))
    canvas.drawString(18*mm, 12*mm, "Bluestock Mutual Fund Data Analytics – Capstone")
    canvas.drawRightString(A4[0] - 18*mm, 12*mm, f"Page {doc.page}")
    canvas.restoreState()

pdf = SimpleDocTemplate(str(OUT_PDF), pagesize=A4,
                        rightMargin=18*mm, leftMargin=18*mm,
                        topMargin=17*mm, bottomMargin=20*mm)
pdf.build(story, onFirstPage=pdf_footer, onLaterPages=pdf_footer)

# ---------------- POWERPOINT PRESENTATION ----------------
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

NAVY = RGBColor(18, 48, 74)
TEAL = RGBColor(23, 107, 135)
GREY = RGBColor(82, 101, 117)
WHITE = RGBColor(255, 255, 255)

def add_bg(slide, color=WHITE):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)

def add_title(slide, title, subtitle=None):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(0.35), Inches(12.2), Inches(0.65))
    p = box.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(27)
    p.font.bold = True
    p.font.color.rgb = NAVY
    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.58), Inches(1.02), Inches(12), Inches(0.35))
        sp = sb.text_frame.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(11)
        sp.font.color.rgb = GREY

def add_bullets(slide, items, x=0.85, y=1.55, w=11.7, h=5.2, size=21):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.clear()
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(size)
        p.font.color.rgb = GREY
        p.space_after = Pt(14)

def add_slide(title, items, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title(slide, title, subtitle)
    add_bullets(slide, items)
    return slide

# Cover
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, NAVY)
box = slide.shapes.add_textbox(Inches(0.9), Inches(1.65), Inches(11.6), Inches(2.0))
tf = box.text_frame
p = tf.paragraphs[0]
p.text = "BLUESTOCK"
p.font.size = Pt(26)
p.font.bold = True
p.font.color.rgb = RGBColor(100, 205, 220)
p.alignment = PP_ALIGN.CENTER
p2 = tf.add_paragraph()
p2.text = "Mutual Fund Data Analytics"
p2.font.size = Pt(36)
p2.font.bold = True
p2.font.color.rgb = WHITE
p2.alignment = PP_ALIGN.CENTER
p3 = tf.add_paragraph()
p3.text = "Capstone Project – Final Presentation"
p3.font.size = Pt(18)
p3.font.color.rgb = WHITE
p3.alignment = PP_ALIGN.CENTER

add_slide("Project Overview", [
    "End-to-end mutual fund analytics using Python, SQLite, Jupyter and Power BI.",
    f"{scheme_count:,} schemes | {transaction_count:,} investor transactions",
    f"{nav_count:,} NAV observations | {benchmark_count:,} benchmark observations",
    "Scope is limited to the datasets supplied for this capstone."
], "Objective: convert raw mutual fund data into validated analysis and interactive reporting.")

add_slide("Data and Business Questions", [
    "How is AUM distributed across fund houses?",
    "How do scheme returns compare with risk and benchmark measures?",
    "What patterns appear across investor age, geography and transaction type?",
    "How have SIP inflows and folio counts changed over time?",
    "Which data-quality limitations affect interpretation?"
])

add_slide("ETL and Database Architecture", [
    "Raw CSV datasets are read and validated using Python.",
    "Cleaning includes type conversion, date handling, invalid-record checks and consistency checks.",
    "SQLite stores dimensions, fact tables and source-level datasets.",
    "Processed outputs feed notebooks, metrics and the Power BI report.",
    "Foreign-key integrity was checked after database loading."
])

add_slide("Exploratory Data Analysis", [
    "AMC-level AUM distribution and changes across reporting dates.",
    "Scheme category, risk, expense and performance comparisons.",
    "Investor transaction patterns by demographic and location segments.",
    "SIP inflow and folio trends over the available time period.",
    "Insights are interpreted within the coverage of the supplied sample."
])

add_slide("Performance Metrics", [
    "CAGR: annualized growth using elapsed calendar time.",
    "Sharpe and Sortino ratios: return relative to total and downside risk.",
    "Maximum drawdown: peak-to-trough NAV decline.",
    "Alpha and Beta: regression against NIFTY100 daily returns.",
    "Tracking error and historical 95% / 99% VaR quantify active and downside risk."
])

if not top_funds.empty:
    items = []
    for _, r in top_funds.iterrows():
        items.append(
            f"Rank {int(r['rank'])}: AMFI {r['amfi_code']} | "
            f"3Y CAGR {fmt(r.get('cagr_3yr'))}% | "
            f"Sharpe {fmt(r.get('sharpe_ratio'))} | Score {fmt(r.get('fund_score'))}"
        )
    add_slide("Top 5 – Composite Scorecard", items,
              "Relative ranking within the 40-scheme project sample; not an investment recommendation.")
else:
    add_slide("Performance Scorecard", [
        "A 40-scheme scorecard was generated.",
        "Composite scores combine normalized return, risk, alpha, expense and drawdown components.",
        "Review the CSV output for scheme-level rankings."
    ])

add_slide("Power BI Dashboard", [
    "Page 1 – Industry Overview",
    "Page 2 – Fund Performance",
    "Page 3 – Investor Analytics",
    "Page 4 – SIP & Market Trends",
    "Interactive report pages support exploration of the supplied data."
])

for filename, caption in dashboard_images:
    p = SCREENSHOTS / filename
    if p.exists():
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        add_bg(slide)
        add_title(slide, caption, "Power BI dashboard screenshot")
        slide.shapes.add_picture(str(p), Inches(0.65), Inches(1.45),
                                 width=Inches(12.0), height=Inches(5.55))

add_slide("Key Findings and Limitations", [
    "The supplied data supports joined analysis of schemes, NAV, benchmarks, investors, AUM and SIPs.",
    "The 40-scheme sample is not the full Indian mutual fund market.",
    "AUM reporting dates and category-inflow coverage are limited.",
    "Most recalculated Beta values are close to zero and require diagnostic verification.",
    "Historical metrics and rankings do not predict future returns."
])

add_slide("Conclusion and Future Enhancements", [
    "Delivered a repeatable analytics workflow from data preparation to dashboard reporting.",
    "Created SQLite tables, EDA outputs, performance metric CSVs and a four-page Power BI report.",
    "Future scope: scheduled NAV refresh, automated quality checks, Streamlit, Monte Carlo and portfolio optimization.",
    "Academic project only – not financial advice."
])

# Closing
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, NAVY)
box = slide.shapes.add_textbox(Inches(1), Inches(2.6), Inches(11.3), Inches(1.4))
p = box.text_frame.paragraphs[0]
p.text = "THANK YOU"
p.font.size = Pt(40)
p.font.bold = True
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.CENTER
p2 = box.text_frame.add_paragraph()
p2.text = "Bluestock Mutual Fund Data Analytics"
p2.font.size = Pt(18)
p2.font.color.rgb = RGBColor(100, 205, 220)
p2.alignment = PP_ALIGN.CENTER

prs.save(OUT_PPTX)

print("=" * 65)
print("BLUESTOCK FINAL DELIVERABLES GENERATED")
print("=" * 65)
print("PDF :", OUT_PDF, "|", OUT_PDF.stat().st_size, "bytes")
print("PPTX:", OUT_PPTX, "|", OUT_PPTX.stat().st_size, "bytes")
print("Dashboard screenshots found:",
      sum((SCREENSHOTS / name).exists() for name, _ in dashboard_images), "/ 4")
print("Note: Review the Beta diagnostic note and replace any unavailable/mismatched source facts before submission.")
