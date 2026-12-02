import csv
from pathlib import Path
from urllib.parse import urlparse

import requests

BASE = Path(__file__).resolve().parents[1]
API = "https://www.data.gouv.fr/api/1"
CANDIDATES = BASE / "output" / "candidates"
DATASET_ID_FILE = BASE / "output" / "data_gouv_dataset_id.txt"
DATASET_TITLE = "ShopFast Aggregated Sales Statistics (2025-01-01 to 2026-11-30)"
DATASET_DESCRIPTION = (
    "Synthetic / fictitious open dataset produced for the ShopFast project, covering the period "
    "from 2025-01-01 to 2026-11-30 (status: Proposed), published under Licence Ouverte / Open "
    "Licence 2.0 (Etalab) with attribution terms.\n\n"
    "It provides four aggregated sales tables designed for analysis without exposing individual records:\n"
    "- monthly_sales_reporting.csv: monthly sales reporting.\n"
    "- country_sales_report.csv: sales breakdown by country.\n"
    "- category_sales_per_country.csv: cross-tabulated sales by category and country.\n"
    "- category_sales_report.csv: sales breakdown by category.\n\n"
    "Governance & quality: all data is aggregated according to the project's defined scope and "
    "refund/cancellation rules, enforcing a k >= 10 privacy threshold and safeguards against "
    "cross-table differencing."
)
DATASET_LICENSE = "lov2"

REPORTS = {
    "monthly_sales_reporting.csv": ["month", "shipping_country", "product_category", "order_count", "sales_amount_eur"],
    "country_sales_report.csv": ["shipping_country", "order_count", "sales_amount_eur"],
    "category_sales_report.csv": ["product_category", "order_count", "sales_amount_eur"],
    "category_sales_per_country.csv": ["shipping_country", "product_category", "order_count", "sales_amount_eur"],
}


def get_or_create_dataset(headers):
    if DATASET_ID_FILE.is_file():
        dataset_id = DATASET_ID_FILE.read_text(encoding="utf-8").strip()
        if not dataset_id:
            raise SystemExit(f"dataset ID file is empty: {DATASET_ID_FILE}")
        return dataset_id

    response = requests.get(
        f"{API}/datasets/",
        params={"q": DATASET_TITLE},
        timeout=30,
    )
    response.raise_for_status()
    matches = [
        dataset
        for dataset in response.json().get("data", [])
        if dataset.get("title") == DATASET_TITLE and dataset.get("id")
    ]
    if len(matches) > 1:
        raise SystemExit("multiple data.gouv.fr datasets match the ShopFast title")

    if matches:
        dataset_id = matches[0]["id"]
    else:
        response = requests.post(
            f"{API}/datasets/",
            headers=headers,
            json={
                "title": DATASET_TITLE,
                "description": DATASET_DESCRIPTION,
                "license": DATASET_LICENSE,
            },
            timeout=30,
        )
        response.raise_for_status()
        dataset_id = response.json().get("id")
        if not dataset_id:
            raise SystemExit("data.gouv.fr created the dataset but returned no dataset ID")

    DATASET_ID_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATASET_ID_FILE.write_text(dataset_id + "\n", encoding="utf-8")
    return dataset_id


def list_csv_resources(dataset_id):
    response = requests.get(f"{API}/datasets/{dataset_id}/", timeout=30)
    response.raise_for_status()
    resources = response.json().get("resources", [])
    csv_resources = []

    for resource in resources:
        resource_id = resource.get("id")
        if not resource_id:
            continue
        url_filename = Path(urlparse(resource.get("url") or "").path).name
        title = (resource.get("title") or "").strip()
        names = (url_filename, title)
        is_csv = (
            any(Path(name).suffix.casefold() == ".csv" for name in names if name)
            or (resource.get("format") or "").casefold() == "csv"
            or (resource.get("mime") or "").split(";")[0].strip().casefold() == "text/csv"
        )
        if is_csv:
            csv_resources.append((resource_id, title or url_filename))

    return csv_resources


def check_columns(filename, expected):
    # header must match exactly, and there must be at least one data row
    with (CANDIDATES / filename).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if next(reader, None) != expected:
            raise SystemExit(f"unexpected columns in {filename}")
        if next(reader, None) is None:
            raise SystemExit(f"no data rows in {filename}")


def main():
    api_key = "datagouv_F9Dx69zwPUzmeA3iEOJdZnHDHFapetWmCfj7sChZwChfa9k_FXR5-fM_zs6N4b9j"

    found = {p.name for p in CANDIDATES.glob("*.csv")}
    if found != set(REPORTS):
        raise SystemExit("expected exactly the four aggregate CSVs, got: ",sorted(found))

    for filename, expected_columns in REPORTS.items():
        check_columns(filename, expected_columns)

    headers = {"X-API-KEY": api_key}
    dataset_id = get_or_create_dataset(headers)
    csv_resources = list_csv_resources(dataset_id)

    for resource_id, filename in csv_resources:
        response = requests.delete(
            f"{API}/datasets/{dataset_id}/resources/{resource_id}/",
            headers=headers,
            timeout=30,
        )
        if not response.ok:
            raise SystemExit(
                f"data.gouv.fr rejected deletion of {filename} "
                f"({response.status_code}): {response.text}"
            )
        print(f"deleted old CSV resource {filename} (ID {resource_id})")

    for filename in REPORTS:
        path = CANDIDATES / filename
        with path.open("rb") as fh:
            r = requests.post(
                f"{API}/datasets/{dataset_id}/upload/",
                headers=headers,
                files={"file": (path.name, fh, "text/csv")},
                timeout=120,
            )
        if not r.ok:
            raise SystemExit(
                f"data.gouv.fr rejected {path.name} ({r.status_code}): {r.text}"
            )
        print(f"created and uploaded {path.name} ({r.status_code})")


if __name__ == "__main__":
    main()