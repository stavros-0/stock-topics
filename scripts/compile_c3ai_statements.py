"""Compile C3.ai's primary statements from SEC XBRL filing reports.

Fetches each 10-Q/10-K report table and keeps the original line order, label,
XBRL concept, and filing URL. Cash flow values are converted from cumulative
fiscal-year amounts to standalone quarters where a prior period is available.
"""

import json
import re
import subprocess
import sys
import time
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree
from zoneinfo import ZoneInfo


CIK = "1577526"
LATEST_RELEASE = "https://www.sec.gov/Archives/edgar/data/1577526/000157752626000186/ex991-fy27xq2earnings.htm"
ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/c3ai_sec_statements")
OUTPUT = ROOT / "data/c3ai_statements.json"
USER_AGENT = "Mozilla/5.0 (compatible; StockTopics/1.0; research@stocktopics.local)"
REFRESH = "--refresh" in sys.argv


def fetch(url, name):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    if REFRESH or not path.exists():
        result = subprocess.run(
            ["curl", "-L", "-sS", "--fail", "--retry", "2", "--max-time", "30", "-A", USER_AGENT, "-o", str(path), url],
            capture_output=True, text=True,
        )
        if result.returncode:
            path.unlink(missing_ok=True)
            raise RuntimeError(f"Could not fetch {url}: {result.stderr.strip()}")
        time.sleep(0.15)
    return path.read_text(errors="replace")


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = {"text": [], "class": attrs.get("class", ""), "concept": None}
        elif tag == "a" and self.cell is not None:
            match = re.search(r"defref_([^']+)", attrs.get("onclick", ""))
            if match:
                self.cell["concept"] = match.group(1)

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["text"].append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.cell["text"] = " ".join(" ".join(self.cell["text"]).split())
            self.row.append(self.cell)
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None


def parse_value(text):
    text = text.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if text in ("—", "–", "-", "−"):
        return 0
    if not text:
        return None
    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text = text[1:-1]
    if not re.fullmatch(r"\d+(?:\.\d+)?", text):
        return None
    value = float(text) if "." in text else int(text)
    return -value if negative else value


def statement_rows(html, column=0):
    parser = TableParser()
    parser.feed(html)
    output = []
    seen = {}
    dimension = None
    for row in parser.rows:
        if len(row) < 2 or row[0]["class"].strip() not in ("pl", "ple", "plu", "plx"):
            continue
        label = row[0]["text"]
        concept = row[0]["concept"]
        if concept and "Axis=" in concept:
            dimension = label
            continue
        value_cells = [cell for cell in row[1:] if cell["class"].startswith("num")]
        if len(value_cells) <= column:
            continue
        value_cell = value_cells[column]
        value = parse_value(value_cell["text"])
        if value is None or not label:
            continue
        key = concept or re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            key = f"{key}__{seen[key]}"
        unit = "USD thousands"
        if re.search(r"weighted.average.*shares|shares used in computing", label, re.I):
            unit = "shares thousands" if "shares in Thousands" in html[:2000] else "shares"
        elif re.search(r"per share|per basic share|per diluted share", label, re.I):
            unit = "USD per share"
        elif value_cell["text"].strip().endswith("%"):
            unit = "percent"
        item = {"key": key, "label": label, "value": value, "unit": unit}
        if dimension:
            item["dimension"] = dimension
        output.append(item)
    return output


def subtract_rows(current, previous):
    prior = {r["key"]: r for r in previous}
    by_label = {}
    for row in previous:
        by_label.setdefault(re.sub(r"[^a-z0-9]+", " ", row["label"].lower()).strip(), []).append(row)
    result = []
    for row in current:
        match = prior.get(row["key"])
        if not match:
            matches = by_label.get(re.sub(r"[^a-z0-9]+", " ", row["label"].lower()).strip(), [])
            match = matches[0] if len(matches) == 1 else None
        if not match or match["unit"] != row["unit"] or row["unit"] in ("USD per share", "shares thousands", "shares", "percent"):
            continue
        label = row["label"].lower()
        if "at beginning of period" in label or "at end of period" in label or label.startswith(("cash and cash equivalents", "restricted cash included", "total cash, cash equivalents")):
            continue
        result.append({**row, "value": row["value"] - match["value"]})
    return result


class ReleaseTableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None


def release_rows(table, column=0):
    rows = []
    seen = {}
    section = None
    for cells in table:
        if len(cells) < 2 or not cells[0]:
            continue
        label = cells[0]
        numbers = [parse_value(cell) for cell in cells[1:]]
        numbers = [value for value in numbers if value is not None]
        if len(numbers) <= column:
            if label in ("Revenue", "Cost of revenue", "Operating expenses") or label.lower().startswith(("cash flows from", "liabilities and stockholders", "assets")):
                section = label
            continue
        key = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            key += f"__{seen[key]}"
        unit = "USD thousands"
        if re.search(r"weighted.average.*shares|shares used in computing", label, re.I):
            unit = "shares thousands"
        elif re.search(r"per share", label, re.I):
            unit = "USD per share"
        item = {"key": key, "label": label, "value": numbers[column], "unit": unit}
        if section:
            item["section"] = section
        rows.append(item)
    return rows


def metric(rows, *keys):
    for key in keys:
        match = next((row for row in rows if row["key"] == key), None)
        if match:
            return match["value"]
    raise ValueError(f"Missing metric: {keys}")


def validate_period(period):
    balance = period["balanceSheet"]
    income = period["incomeStatement"]
    cash = period["cashFlow"]
    assets = metric(balance, "us-gaap_Assets", "total_assets")
    liabilities_and_equity = metric(balance, "us-gaap_LiabilitiesAndStockholdersEquity", "total_liabilities_and_stockholders_equity")
    revenue = metric(income, "us-gaap_RevenueFromContractWithCustomerExcludingAssessedTax", "total_revenue")
    cost = metric(income, "us-gaap_CostOfRevenue", "total_cost_of_revenue")
    gross = metric(income, "us-gaap_GrossProfit", "gross_profit")
    operating = metric(cash, "us-gaap_NetCashProvidedByUsedInOperatingActivities")
    investing = metric(cash, "us-gaap_NetCashProvidedByUsedInInvestingActivities")
    financing = metric(cash, "us-gaap_NetCashProvidedByUsedInFinancingActivities")
    cash_change = metric(cash,
        "us-gaap_CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsPeriodIncreaseDecreaseIncludingExchangeRateEffect",
        "net_increase_decrease_in_cash_cash_equivalents_and_restricted_cash")
    if assets != liabilities_and_equity or revenue - cost != gross or operating + investing + financing != cash_change:
        raise ValueError(f"Statement totals do not reconcile for {period['period']}")


def main():
    submissions = json.loads(fetch(f"https://data.sec.gov/submissions/CIK{int(CIK):010d}.json", "submissions.json"))
    filings = submissions["filings"]["recent"]
    reports = []
    for i, form in enumerate(filings["form"]):
        if form not in ("10-Q", "10-K") or filings["reportDate"][i] < "2021-01-01":
            continue
        accession = filings["accessionNumber"][i]
        base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{accession.replace('-', '')}/"
        summary = ElementTree.fromstring(fetch(base + "FilingSummary.xml", accession + "-summary.xml"))
        names = {}
        for report in summary.findall(".//Report"):
            title = (report.findtext("ShortName") or "").upper()
            filename = report.findtext("HtmlFileName")
            if not filename or "PARENTHETICAL" in title:
                continue
            if "BALANCE SHEETS" in title and "balanceSheet" not in names:
                names["balanceSheet"] = filename
            elif "STATEMENTS OF OPERATIONS" in title and "incomeStatement" not in names:
                names["incomeStatement"] = filename
            elif "STATEMENTS OF CASH FLOWS" in title and "cashFlowReported" not in names:
                names["cashFlowReported"] = filename
        missing = {"balanceSheet", "incomeStatement", "cashFlowReported"} - names.keys()
        if missing:
            raise RuntimeError(f"Missing {missing} for {accession}")
        period_end = filings["reportDate"][i]
        fiscal_year = int(period_end[:4]) + (int(period_end[5:7]) > 4)
        fiscal_quarter = {7: 1, 10: 2, 1: 3, 4: 4}[int(period_end[5:7])]
        period = {
            "period": f"FY{fiscal_year} Q{fiscal_quarter}",
            "fiscalYear": fiscal_year,
            "fiscalQuarter": fiscal_quarter,
            "periodEnd": period_end,
            "filingDate": filings["filingDate"][i],
            "form": form,
            "source": base + filings["primaryDocument"][i],
            "statementSources": {},
        }
        for kind, filename in names.items():
            html = fetch(base + filename, accession + "-" + filename)
            period[kind] = statement_rows(html)
            period["statementSources"][kind] = base + filename
            if not period[kind]:
                raise RuntimeError(f"No rows in {kind} for {accession}")
            if kind == "incomeStatement" and fiscal_quarter in (2, 3):
                period["incomeStatementYtd"] = statement_rows(html, 2)
            if kind == "cashFlowReported" and fiscal_year == 2022 and fiscal_quarter == 2:
                period["cashFlowPriorYearYtd"] = statement_rows(html, 1)
        reports.append(period)
        print(period["period"], len(period["balanceSheet"]), len(period["incomeStatement"]), len(period["cashFlowReported"]), flush=True)

    if not any(period["periodEnd"] == "2026-10-31" for period in reports):
        release_parser = ReleaseTableParser()
        release_parser.feed(fetch(LATEST_RELEASE, "fy27q2-earnings.htm"))
        def find_release_table(*labels):
            matches = [table for table in release_parser.tables if all(label in [row[0] for row in table if row] for label in labels)]
            if len(matches) != 1:
                raise RuntimeError(f"Expected one release table containing {labels}; found {len(matches)}")
            return matches[0]
        release_income = find_release_table("Total revenue", "Net loss", "Gross profit")
        release_balance = find_release_table("Total assets", "Total liabilities and stockholders’ equity")
        release_cash = find_release_table("Net loss", "Net cash used in operating activities", "Net cash provided by financing activities")
        release_period = {
            "period": "FY2027 Q2", "fiscalYear": 2027, "fiscalQuarter": 2,
            "periodEnd": "2026-10-31", "filingDate": "2026-12-02",
            "form": "8-K earnings release; 10-Q pending",
            "source": LATEST_RELEASE,
            "statementSources": {name: LATEST_RELEASE for name in ("balanceSheet", "incomeStatement", "cashFlowReported")},
            "balanceSheet": release_rows(release_balance),
            "incomeStatement": release_rows(release_income),
            "incomeStatementYtd": release_rows(release_income, 2),
            "cashFlowReported": release_rows(release_cash),
        }
        cash_flow_concepts = {
            "Net cash used in operating activities": "us-gaap_NetCashProvidedByUsedInOperatingActivities",
            "Net cash (used in) provided by investing activities": "us-gaap_NetCashProvidedByUsedInInvestingActivities",
            "Net cash provided by financing activities": "us-gaap_NetCashProvidedByUsedInFinancingActivities",
        }
        for row in release_period["cashFlowReported"]:
            row["key"] = cash_flow_concepts.get(row["label"], row["key"])
        reports.append(release_period)
        print(release_period["period"], len(release_period["balanceSheet"]), len(release_period["incomeStatement"]), len(release_period["cashFlowReported"]), flush=True)
    reports.sort(key=lambda r: r["periodEnd"])
    by_period = {(r["fiscalYear"], r["fiscalQuarter"]): r for r in reports}
    for period in reports:
        q = period["fiscalQuarter"]
        period["derivationSources"] = {}
        if q == 1:
            period["cashFlow"] = period["cashFlowReported"]
            period["cashFlowBasis"] = "standalone quarter, as reported"
        else:
            previous = by_period.get((period["fiscalYear"], q - 1))
            comparative = by_period.get((2022, 2)) if period["fiscalYear"] == 2021 and q == 3 else None
            prior_rows = previous["cashFlowReported"] if previous else comparative.get("cashFlowPriorYearYtd") if comparative else None
            if prior_rows:
                period["cashFlow"] = subtract_rows(period["cashFlowReported"], prior_rows)
                period["cashFlowBasis"] = "standalone quarter, derived from consecutive year-to-date statements"
                prior_source = previous if previous else comparative
                period["derivationSources"]["cashFlow"] = [period["statementSources"]["cashFlowReported"], prior_source["statementSources"]["cashFlowReported"]]
            else:
                period["cashFlow"] = []
                period["cashFlowBasis"] = "year-to-date only; prior fiscal year-to-date filing unavailable"
        if q == 4:
            previous = by_period.get((period["fiscalYear"], 3))
            period["incomeStatementAnnual"] = period["incomeStatement"]
            period["incomeStatement"] = subtract_rows(period["incomeStatement"], previous["incomeStatementYtd"]) if previous and "incomeStatementYtd" in previous else []
            period["incomeStatementBasis"] = "standalone Q4 derived from annual less nine-month statement" if period["incomeStatement"] else "annual only"
            if period["incomeStatement"]:
                period["derivationSources"]["incomeStatement"] = [period["statementSources"]["incomeStatement"], previous["statementSources"]["incomeStatement"]]
        elif q in (2, 3):
            period["incomeStatementBasis"] = "standalone quarter, as reported"
        else:
            period["incomeStatementBasis"] = "standalone quarter, as reported"
        validate_period(period)
    output = {
        "company": "C3.ai, Inc.", "cik": CIK,
        "asOf": datetime.now(ZoneInfo("America/New_York")).date().isoformat(),
        "units": "Monetary values in USD thousands; per-row units identify per-share amounts and shares (absolute or thousands)",
        "notes": [
            "Fiscal year ends April 30; Q1 ends July 31, Q2 October 31, Q3 January 31, and Q4 April 30.",
            "Rows preserve each SEC statement report's line-item label and XBRL concept. Cash-flow statements in 10-Qs are fiscal year-to-date; standalone quarterly values are differences from the prior year-to-date statement.",
            "Fiscal Q4 income statement and cash flow values require annual less nine-month figures. Values absent from one of those statements are omitted from the derived quarter.",
            "Per-share amounts and weighted-average shares are non-additive, so they are retained in reported annual statements but omitted from derived Q4 income statement rows.",
            "FY2021 Q3 standalone cash flows are nine-month FY2021 values less the six-month FY2021 comparison in the FY2022 Q2 filing.",
        ],
        "periods": reports,
    }
    if any(period["form"].startswith("8-K") for period in reports):
        output["notes"].append("FY2027 Q2 is from the December 2, 2026 earnings-release exhibit; the 10-Q was not yet filed when compiled.")
    OUTPUT.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    print("Wrote", OUTPUT, len(reports), "periods")


if __name__ == "__main__":
    main()
