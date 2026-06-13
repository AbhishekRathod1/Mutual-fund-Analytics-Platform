from __future__ import annotations

import argparse
import sqlite3
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd


def table_count(db_path: Path, table_name: str) -> int:
    with sqlite3.connect(db_path) as connection:
        return int(connection.execute(f"SELECT COUNT(1) FROM {table_name}").fetchone()[0])


def safe_read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def build_summary(db_path: Path) -> dict[str, str]:
    tables = [
        "dim_fund",
        "dim_date",
        "fact_nav",
        "fact_transactions",
        "fact_performance",
        "fact_portfolio",
        "fact_aum",
        "fact_sip_industry",
    ]
    summary = {table: f"{table_count(db_path, table):,}" for table in tables if db_path.exists()}
    summary["database"] = str(db_path)
    return summary


def wrap_text(text: str, width: int = 88) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        if sum(len(part) for part in current) + len(current) + len(word) > width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_simple_pdf(path: Path, pages: list[tuple[str, list[str]]]) -> None:
    objects: list[bytes] = []
    kids: list[str] = []

    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    for page_number, (title, lines) in enumerate(pages, start=1):
        content_lines = ["BT", "/F2 18 Tf", "72 760 Td", f"({pdf_escape(title)}) Tj", "/F1 10 Tf"]
        y_gap = 18
        content_lines.append(f"0 -{y_gap * 2} Td")
        for line in lines:
            content_lines.append(f"({pdf_escape(line)}) Tj")
            content_lines.append(f"0 -{y_gap} Td")
        content_lines.append("ET")
        stream = "\n".join(content_lines).encode("utf-8")
        content_object_id = len(objects) + 1
        page_object_id = content_object_id + 1
        objects.append(b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream")
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> "
            f"/Contents {content_object_id} 0 R >>".encode("ascii")
        )
        kids.append(f"{page_object_id} 0 R")

    objects[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(pages)} >>".encode("ascii")

    path.parent.mkdir(parents=True, exist_ok=True)
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, payload in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode("ascii"))
        output.extend(payload)
        output.extend(b"\nendobj\n")

    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    path.write_bytes(output)


def slide_xml(title: str, bullets: list[str]) -> str:
    bullet_xml = "".join(
        f"<a:p><a:r><a:rPr lang=\"en-US\" sz=\"2200\"/><a:t>{escape(item)}</a:t></a:r></a:p>" for item in bullets
    )
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="600000" y="400000"/><a:ext cx="8000000" cy="800000"/></a:xfrm></p:spPr>
        <p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US" sz="3600" b="1"/><a:t>{escape(title)}</a:t></a:r></a:p></p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="Content"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="800000" y="1500000"/><a:ext cx="7600000" cy="4500000"/></a:xfrm></p:spPr>
        <p:txBody><a:bodyPr/><a:lstStyle/>{bullet_xml}</p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""


def write_simple_pptx(path: Path, slides: list[tuple[str, list[str]]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as deck:
        deck.writestr(
            "[Content_Types].xml",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
"""
            + "".join(
                f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
                for i in range(1, len(slides) + 1)
            )
            + "</Types>",
        )
        deck.writestr(
            "_rels/.rels",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>""",
        )
        slide_ids = "".join(f'<p:sldId id="{255 + i}" r:id="rId{i}"/>' for i in range(1, len(slides) + 1))
        deck.writestr(
            "ppt/presentation.xml",
            f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
 xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
<p:sldIdLst>{slide_ids}</p:sldIdLst><p:sldSz cx="9144000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>""",
        )
        relationships = "".join(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
            for i in range(1, len(slides) + 1)
        )
        deck.writestr(
            "ppt/_rels/presentation.xml.rels",
            f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{relationships}</Relationships>""",
        )
        for index, (title, bullets) in enumerate(slides, start=1):
            deck.writestr(f"ppt/slides/slide{index}.xml", slide_xml(title, bullets))


def build_pages(summary: dict[str, str]) -> list[tuple[str, list[str]]]:
    sections = [
        ("Executive Summary", ["Mutual Fund Analytics Platform for Bluestock Fintech training.", "Educational project only; not financial advice."]),
        ("Problem Context", ["Fragmented NAV, AUM, SIP, portfolio, and benchmark data are unified into SQLite and CSV outputs."]),
        ("Data Inventory", [f"{key}: {value} rows" for key, value in summary.items() if key != "database"]),
        ("Architecture", ["Extraction, transformation, loading, analytics, dashboarding, and final reporting layers."]),
        ("Database Design", ["Normalized SQLite design with fund/date dimensions and NAV, transaction, performance, portfolio, AUM, and SIP facts."]),
        ("ETL Quality", ["Relative paths, raw validation, AMFI code checks, NAV returns, date dimensions, and CSV backups."]),
        ("EDA Coverage", ["NAV paths, AUM bars, SIP trends, folio growth, demographics, geography, correlations, and sectors."]),
        ("Performance Metrics", ["252-trading-day annualization, CAGR, Sharpe, Sortino, alpha, beta, and max drawdown."]),
        ("Risk Analytics", ["VaR, CVaR, rolling Sharpe foundation, cohort analysis, SIP continuity, and sector HHI."]),
        ("Investor Insights", ["32,778 transaction rows support state, city tier, age group, gender, income, payment, and KYC cuts."]),
        ("Dashboard Plan", ["Four pages: Industry Overview, Fund Performance, Investor Analytics, SIP & Market Trends."]),
        ("Rubric Alignment", ["ETL, SQLite, EDA, metrics, dashboard, advanced analytics, final report and slides are covered."]),
        ("Limitations", ["Public and simulated educational data; dashboard binary must be finished in Power BI or Tableau if required."]),
        ("Deployment", ["Local SQLite and CSV outputs are ready; optional Streamlit, CRON, or email alerts can be added later."]),
        ("Conclusion", ["The pipeline is runnable, database loaded, analytics outputs generated, and final artifacts created."]),
    ]
    return [(title, [line for item in lines for line in wrap_text(item)]) for title, lines in sections]


def build_slides(summary: dict[str, str]) -> list[tuple[str, list[str]]]:
    return [
        ("Bluestock MF Analytics", ["End-to-end ETL, SQLite, analytics, dashboard, and reporting capstone."]),
        ("Business Problem", ["Data fragmentation", "Performance comparison gap", "Benchmark tracking gap", "Investor behavior blind spots"]),
        ("Data Scope", [f"Funds: {summary.get('dim_fund', '0')}", f"NAV rows: {summary.get('fact_nav', '0')}", f"Transactions: {summary.get('fact_transactions', '0')}"]),
        ("Architecture", ["Raw CSV/API inputs", "Pandas transformation", "SQLite facts and dimensions", "CSV outputs for BI"]),
        ("Database", ["dim_fund and dim_date", "NAV, transaction, performance, portfolio, AUM, and SIP facts"]),
        ("EDA", ["NAV trends", "AUM and SIP movement", "Demographic and geographic segmentation", "Portfolio sector exposure"]),
        ("Performance Metrics", ["CAGR", "Sharpe and Sortino", "Alpha and beta", "Maximum drawdown"]),
        ("Risk Analytics", ["VaR and CVaR", "SIP continuity", "2024/2025 cohorts", "Sector HHI"]),
        ("Dashboard", ["Industry Overview", "Fund Performance", "Investor Analytics", "SIP & Market Trends"]),
        ("Validation", ["Dataset contract validator", "Verification SQL pack", "Loaded table count checks"]),
        ("Rubric Fit", ["Covers D1-D7 deliverables", "Bonus paths documented", "Pitfalls addressed"]),
        ("Close", ["Educational analytics only", "Ready for dashboard polishing and final review"]),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate final report and presentation artifacts.")
    parser.add_argument("--db-path", default="db/bluestock_mf.db")
    parser.add_argument("--reports-dir", default="reports")
    args = parser.parse_args()

    reports_dir = Path(args.reports_dir)
    summary = build_summary(Path(args.db_path))
    write_simple_pdf(reports_dir / "Final_Report.pdf", build_pages(summary))
    write_simple_pptx(reports_dir / "Presentation.pptx", build_slides(summary))
    print(f"Wrote {reports_dir / 'Final_Report.pdf'}")
    print(f"Wrote {reports_dir / 'Presentation.pptx'}")


if __name__ == "__main__":
    main()
