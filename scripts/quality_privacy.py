#!/usr/bin/env python3
"""Fail-closed quality, k-threshold, and differencing gate for ShopFast aggregate reports."""
import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REVIEWER = "Bradly Brun Abeng — Quality & Privacy"
METRICS = ("order_count", "sales_amount_eur")
REPORTS = {
    "monthly_sales_reporting.csv": ("month",),
    "country_sales_report.csv": ("shipping_country",),
    "category_sales_report.csv": ("category",),
    "category_sales_per_country.csv": ("shipping_country", "category"),
}
REPORT_BY_STEM = {Path(name).stem: (name, dims) for name, dims in REPORTS.items()}
FORBIDDEN = {
    "distinct_customer_count", "customer_id", "order_id", "payment_id", "ticket_id",
    "order_item_id", "product_id", "product_name", "sku", "supplier", "method",
    "payment_method", "card_last4", "email", "first_name", "last_name", "name",
    "phone", "address", "free_text", "comment", "notes", "message", "description",
}


def _number(value, integer=False):
    value = (value or "").strip()
    if integer:
        if not re.fullmatch(r"[+-]?\d+", value):
            raise ValueError("not an integer")
        number = int(value)
    else:
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("not finite")
    return number


def _read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header")
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("CSV contains duplicate column names")
        rows = list(reader)
        if any(None in row for row in rows):
            raise ValueError("CSV contains rows with extra fields")
        return reader.fieldnames, rows


def _key(row, dims):
    return tuple((row.get(d) or "").strip() for d in dims)


def _safe_cell_key(report_stem, dims, key):
    return (report_stem,) + tuple(key)


def validate(published_dir, validation_file, k=10):
    """Run checks and return a JSON-serializable report dictionary."""
    result = {
        "reviewer": REVIEWER,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "threshold_k": k,
        "published_dir": str(published_dir),
        "validation_file": str(validation_file),
        "decision": "GO",
        "checks": {},
        "counts": {"published_files": 0, "published_rows": 0,
                   "validation_rows": 0, "k_failures": 0,
                   "recoverable_groups": 0, "recoverable_cells": 0},
        "issues": [],
    }
    issues = result["issues"]

    def fail(check, message, **extra):
        item = {"check": check, "message": message}
        item.update(extra)
        issues.append(item)

    if k < 1:
        fail("configuration", "k must be a positive integer")
    expected_names = set(REPORTS)
    published_paths = {}
    if not published_dir.is_dir():
        fail("published_files", "Published directory is missing")
        entries = []
    else:
        entries = list(published_dir.iterdir())
        found_names = {p.name for p in entries if p.is_file()}
        extras = sorted(p.name for p in entries if not p.is_file()) + sorted(found_names - expected_names)
        missing = sorted(expected_names - found_names)
        if extras or missing:
            fail("published_files", "Published directory must contain exactly the four agreed CSV files.",
                 missing=missing, extra=extras)
        for name in expected_names & found_names:
            published_paths[name] = published_dir / name
        result["checks"]["published_files"] = {"status": "FAIL" if extras or missing else "PASS",
                                                "expected": sorted(expected_names),
                                                "found": sorted(found_names), "missing": missing, "extra": extras}

    # Load the private full-cell population/count file. Its report/dimension columns
    # must cover all candidate cells (published and suppressed) for differencing review.
    validation_cells = {}
    validation_complete = False
    try:
        headers, vrows = _read_csv(validation_file)
        result["counts"]["validation_rows"] = len(vrows)
        if "report" not in headers or "distinct_customer_count" not in headers:
            raise ValueError("validation CSV must contain report and distinct_customer_count columns")
        allowed_validation = {"report", "distinct_customer_count"} | {
            dim for dims in REPORTS.values() for dim in dims
        }
        unknown = sorted(set(headers) - allowed_validation)
        if unknown:
            raise ValueError("unrecognized validation columns: " + ", ".join(unknown))
        for line, row in enumerate(vrows, 2):
            stem = (row.get("report") or "").strip()
            if stem not in REPORT_BY_STEM:
                # Accept the intended alternate semantic stems from Justine's earlier script.
                aliases = {"product_sales_report": "category_sales_report",
                           "product_sales_per_country": "category_sales_per_country"}
                stem = aliases.get(stem, stem)
            if stem not in REPORT_BY_STEM:
                fail("validation", f"Unknown report name at validation line {line}.", line=line)
                continue
            _, dims = REPORT_BY_STEM[stem]
            if any(dim not in headers for dim in dims):
                fail("validation", f"Validation file lacks dimensions for {stem}.", report=stem,
                     required=list(dims))
                continue
            key = _key(row, dims)
            if not all(key):
                fail("validation", f"Blank dimension value at validation line {line}.", line=line)
                continue
            try:
                count = _number(row.get("distinct_customer_count"), integer=True)
                if count < 0:
                    raise ValueError("negative count")
            except ValueError:
                fail("validation", f"Invalid distinct_customer_count at validation line {line}.", line=line)
                continue
            vk = (stem,) + key
            if vk in validation_cells:
                fail("validation", f"Duplicate validation cell at line {line}.", report=stem, key=list(key))
                continue
            validation_cells[vk] = count
        validation_complete = not any(i["check"] == "validation" for i in issues)
        result["checks"]["validation_file"] = {"status": "PASS" if validation_complete else "FAIL",
                                                "rows": len(vrows),
                                                "purpose": "Private full cell population/counts, including suppressed cells"}
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        fail("validation", f"Cannot use private validation file: {exc}")
        result["checks"]["validation_file"] = {"status": "FAIL", "error": str(exc)}

    published = {}
    duplicate_count = 0
    invalid_month_count = 0
    negative_count = 0
    schema_failures = 0
    for filename, dims in REPORTS.items():
        path = published_paths.get(filename)
        if path is None:
            continue
        stem = Path(filename).stem
        expected_columns = list(dims + METRICS)
        try:
            headers, rows = _read_csv(path)
        except (OSError, UnicodeError, csv.Error, ValueError) as exc:
            fail("csv_read", f"Cannot read {filename}: {exc}", file=filename)
            continue
        unexpected = sorted(set(headers) - set(expected_columns))
        missing_columns = sorted(set(expected_columns) - set(headers))
        forbidden_columns = sorted({h for h in headers if h.strip().lower() in FORBIDDEN})
        if unexpected or missing_columns or forbidden_columns or headers != expected_columns:
            schema_failures += 1
            fail("schema", f"{filename} does not match its exact public allowlist.", file=filename,
                 expected=expected_columns, actual=headers, unexpected=unexpected,
                 missing=missing_columns, forbidden=forbidden_columns)
        seen = set()
        cells = {}
        for line, row in enumerate(rows, 2):
            result["counts"]["published_rows"] += 1
            key = _key(row, dims)
            if not all(key):
                fail("quality", f"Blank dimension value in {filename} line {line}.", file=filename, line=line)
            if key in seen:
                duplicate_count += 1
                fail("duplicate_key", f"Duplicate reporting key in {filename} line {line}.", file=filename,
                     line=line, key=list(key))
            seen.add(key)
            if "month" in dims:
                month = row.get("month", "").strip()
                try:
                    if not re.fullmatch(r"\d{4}-\d{2}", month):
                        raise ValueError
                    datetime.strptime(month, "%Y-%m")
                    if not ("2025-01" <= month <= "2026-11"):
                        raise ValueError
                except ValueError:
                    invalid_month_count += 1
                    fail("month", f"Invalid or out-of-period month in {filename} line {line}.",
                         file=filename, line=line, value=month)
            values = {}
            for metric, is_integer in (("order_count", True), ("sales_amount_eur", False)):
                try:
                    number = _number(row.get(metric), integer=is_integer)
                    if number < 0:
                        raise ValueError("negative")
                    values[metric] = number
                except ValueError:
                    negative_count += 1
                    fail("numeric", f"Invalid, negative, or non-finite {metric} in {filename} line {line}.",
                         file=filename, line=line, metric=metric, value=row.get(metric))
            cells[key] = {"row": row, "values": values}
            vkey = (stem,) + key
            if vkey not in validation_cells:
                result["counts"]["k_failures"] += 1
                fail("k_threshold", f"No private distinct-person count for published cell in {filename} line {line}.",
                     file=filename, line=line, key=list(key), count=None)
            elif validation_cells[vkey] < k:
                result["counts"]["k_failures"] += 1
                fail("k_threshold", f"Published cell is below k={k} in {filename} line {line}.",
                     file=filename, line=line, key=list(key), count=validation_cells[vkey])
        published[stem] = {"dims": dims, "cells": cells, "filename": filename}

    result["counts"]["published_files"] = len(published_paths)
    result["checks"].update({
        "schema_allowlist": {"status": "FAIL" if schema_failures else "PASS", "failed_files": schema_failures},
        "duplicate_keys": {"status": "FAIL" if duplicate_count else "PASS", "duplicates": duplicate_count},
        "month_validity": {"status": "FAIL" if invalid_month_count else "PASS", "invalid_months": invalid_month_count,
                           "period": "2025-01..2026-11"},
        "nonnegative_metrics": {"status": "FAIL" if negative_count else "PASS", "invalid_values": negative_count},
        "k_threshold": {"status": "FAIL" if result["counts"]["k_failures"] else "PASS",
                         "failures": result["counts"]["k_failures"], "minimum": k},
    })

    # Differencing: compare every coarser published cell with the complete private
    # child-cell universe from a strictly more detailed report. Exactly one absent
    # child makes parent minus visible children reveal that cell's metric.
    recoverable_groups = []
    recoverable_cells = set()
    incomplete_groups = 0
    if validation_complete:
        for parent_stem, parent in published.items():
            pdims = parent["dims"]
            for child_stem, child in published.items():
                cdims = child["dims"]
                if len(cdims) <= len(pdims) or not set(pdims).issubset(cdims):
                    continue
                shared = tuple(pdims)
                child_candidate_by_group = {}
                for vkey, count in validation_cells.items():
                    if vkey[0] != child_stem:
                        continue
                    ckey = vkey[1:]
                    mapping = dict(zip(cdims, ckey))
                    group = tuple(mapping[d] for d in shared)
                    child_candidate_by_group.setdefault(group, []).append((ckey, count))
                for pkey, pcell in parent["cells"].items():
                    candidates = child_candidate_by_group.get(pkey, [])
                    if not candidates:
                        continue
                    visible = []
                    absent = []
                    for ckey, count in candidates:
                        if ckey in child["cells"]:
                            visible.append((ckey, child["cells"][ckey]))
                        else:
                            absent.append((ckey, count))
                    # Cells with count >= k should not be absent from the released child table.
                    for ckey, count in absent:
                        if count >= k:
                            fail("publication_completeness",
                                 f"A k-eligible cell in {child['filename']} is absent from publication.",
                                 file=child["filename"], key=list(ckey), count=count)
                    if len(absent) == 1:
                        diffs = {}
                        for metric in METRICS:
                            parent_value = pcell["values"].get(metric)
                            child_sum = sum(cell["values"].get(metric, 0) for _, cell in visible)
                            if parent_value is not None and all(metric in cell["values"] for _, cell in visible):
                                diffs[metric] = round(parent_value - child_sum, 2 if metric == "sales_amount_eur" else 0)
                        rec = {"parent_report": parent_stem, "parent_key": list(pkey),
                               "child_report": child_stem, "suppressed_child_key": list(absent[0][0]),
                               "suppressed_count": absent[0][1], "published_children": len(visible),
                               "revealed_by_parent_minus_children": diffs}
                        recoverable_groups.append(rec)
                        recoverable_cells.add(_safe_cell_key(child_stem, cdims, absent[0][0]))
    else:
        incomplete_groups = 1
        fail("differencing", "Differencing review could not be completed because the private validation file is unavailable or invalid.")
    for rec in recoverable_groups:
        fail("differencing", "Exactly one suppressed child is recoverable by subtracting published children from its parent.",
             **rec)
    result["counts"]["recoverable_groups"] = len(recoverable_groups)
    result["counts"]["recoverable_cells"] = len(recoverable_cells)
    result["checks"]["differencing"] = {
        "status": "FAIL" if recoverable_groups or incomplete_groups else "PASS",
        "recoverable_groups": len(recoverable_groups), "distinct_recoverable_cells": len(recoverable_cells),
        "findings": recoverable_groups,
    }
    if any(issue for issue in issues):
        result["decision"] = "NO-GO"
    result["checks"]["overall"] = {"status": "PASS" if result["decision"] == "GO" else "FAIL",
                                    "decision": result["decision"]}
    return result


def write_reports(report, json_path, markdown_path):
    json_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# ShopFast Quality & Privacy Report", "", f"**Decision: {report['decision']}**",
             "", f"- Threshold: k ≥ {report['threshold_k']} distinct persons",
             f"- Published CSVs found: {report['counts']['published_files']}",
             f"- Published rows checked: {report['counts']['published_rows']}",
             f"- Private validation rows: {report['counts']['validation_rows']}",
             f"- k failures: {report['counts']['k_failures']}",
             f"- Recoverable differencing groups: {report['counts']['recoverable_groups']}",
             f"- Distinct suppressed cells implicated: {report['counts']['recoverable_cells']}", "",
             "## Checks", "", "| Check | Status | Details |", "|---|---|---|"]
    for name, info in report["checks"].items():
        details = ", ".join(f"{k}={v}" for k, v in info.items() if k not in ("status", "findings"))
        lines.append(f"| {name} | {info.get('status', 'INFO')} | {details or '—'} |")
    lines += ["", "## Findings", ""]
    if report["issues"]:
        for issue in report["issues"]:
            lines.append("- **" + issue["check"] + ":** " + issue["message"])
            if issue.get("revealed_by_parent_minus_children") is not None:
                lines.append("  - Parent/cell context: " + json.dumps(
                    {k: v for k, v in issue.items() if k not in ("check", "message")},
                    ensure_ascii=False, sort_keys=True))
    else:
        lines.append("No blocking findings.")
    lines += ["", "## Interpretation", "",
              "This automated gate checks the stated file/schema, data-quality, private k-count, and complementary-suppression controls. A GO is not legal, rights, linkage-risk, or owner approval.", ""]
    markdown_path.write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published-dir", type=Path, default=Path("output/published"))
    parser.add_argument("--validation", type=Path, default=Path("output/validation/cell_counts.csv"),
                        help="private cell counts for every candidate cell, including suppressed cells")
    parser.add_argument("--report", type=Path, default=Path("reports/quality_privacy_report.json"))
    parser.add_argument("--markdown-report", "--md-report", dest="markdown_report", type=Path,
                        default=Path("reports/quality_privacy_report.md"))
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--root", type=Path, default=Path("."), help="base directory for relative paths")
    args = parser.parse_args(argv)

    def rooted(path):
        return path if path.is_absolute() else args.root / path

    report = validate(rooted(args.published_dir), rooted(args.validation), args.k)
    write_reports(report, rooted(args.report), rooted(args.markdown_report))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["decision"] == "GO" else 1


if __name__ == "__main__":
    sys.exit(main())
