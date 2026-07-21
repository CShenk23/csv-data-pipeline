from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "online_orders_raw.csv"
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_orders.csv"
QUALITY_ISSUES_PATH = PROJECT_ROOT / "data" / "processed" / "data_quality_issues.csv"
REPORT_PATH = PROJECT_ROOT / "reports" / "summary_report.md"

AUDIT_COLUMNS = [
    "order_date_raw",
    "ship_date_raw",
    "email_raw",
    "quantity_raw",
    "unit_price_raw",
    "discount_raw",
    "shipping_cost_raw",
]

REVENUE_EXCLUDED_STATUSES = {"Cancelled", "Refunded", "Returned"}


def resolve_path(path: str | Path) -> Path:
    """Resolve relative paths from the project root."""
    path = Path(path)
    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


def load_data(file_path: str | Path) -> pd.DataFrame:
    return pd.read_csv(resolve_path(file_path), dtype="string")


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    return df


def clean_text_fields(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )
        df[column] = df[column].replace("", pd.NA)

    return df


def standardize_values(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    country_map = {
        "us": "United States",
        "usa": "United States",
        "u s": "United States",
        "u.s": "United States",
        "u.s.": "United States",
        "united states": "United States",
    }
    region_map = {
        "east": "East",
        "west": "West",
        "south": "South",
        "midwest": "Midwest",
    }
    category_map = {
        "electronics": "Electronics",
        "electronic": "Electronics",
        "home office": "Home Office",
        "kitchen": "Kitchen",
        "outdoor": "Outdoor",
        "outdoors": "Outdoor",
        "fitness": "Fitness",
        "stationery": "Stationery",
        "stationary": "Stationery",
    }
    status_map = {
        "cancelled": "Cancelled",
        "delivered": "Delivered",
        "pending": "Pending",
        "refunded": "Refunded",
        "returned": "Returned",
        "shipped": "Shipped",
    }
    payment_map = {
        "apple pay": "Apple Pay",
        "cc": "Credit Card",
        "credit card": "Credit Card",
        "debit card": "Debit Card",
        "paypal": "PayPal",
    }

    df["email"] = df["email"].str.lower()
    df["state"] = df["state"].str.upper()
    df["city"] = df["city"].str.title()

    country_key = df["country"].str.lower().str.replace(".", "", regex=False)
    df["country"] = country_key.map(country_map).fillna(df["country"])

    df["region"] = df["region"].str.lower().map(region_map).fillna(df["region"])
    df["category"] = df["category"].str.lower().map(category_map).fillna(df["category"])
    df["order_status"] = (
        df["order_status"].str.lower().map(status_map).fillna(df["order_status"])
    )
    df["payment_method"] = (
        df["payment_method"].str.lower().map(payment_map).fillna(df["payment_method"])
    )

    return df


def parse_date(value: object) -> pd.Timestamp:
    if pd.isna(value):# type: ignore
        return pd.NaT# type: ignore

    text = str(value).strip()
    if not text:
        return pd.NaT# type: ignore

    return pd.to_datetime(text, errors="coerce")# type: ignore


def parse_currency(value: object) -> float | pd.NA:# type: ignore
    if pd.isna(value):# type: ignore
        return pd.NA

    text = str(value).strip()
    if not text or text.lower() in {"free", "n/a", "na"}:
        return pd.NA

    text = text.replace("$", "").replace(",", "")
    return pd.to_numeric(text, errors="coerce")


def parse_discount(value: object) -> float | pd.NA: # type: ignore
    if pd.isna(value): # type: ignore
        return 0.0

    text = str(value).strip().lower().replace(" ", "")
    if not text:
        return 0.0

    if "$" in text:
        return pd.NA

    if text.endswith("%"):
        number = pd.to_numeric(text.removesuffix("%"), errors="coerce")
        if pd.isna(number):
            return pd.NA
        return number / 100

    number = pd.to_numeric(text, errors="coerce")
    if pd.isna(number):
        return pd.NA

    if number > 1:
        return number / 100

    return number


def convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for column in AUDIT_COLUMNS:
        source_column = column.removesuffix("_raw")
        if source_column in df.columns:
            df[column] = df[source_column]

    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce").astype("Int64")
    df["order_date"] = df["order_date"].apply(parse_date)
    df["ship_date"] = df["ship_date"].apply(parse_date)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").astype("Float64")
    df["unit_price"] = df["unit_price"].apply(parse_currency).astype("Float64")
    df["discount_rate"] = df["discount"].apply(parse_discount).astype("Float64")
    df["shipping_cost"] = df["shipping_cost"].apply(parse_currency).astype("Float64")

    df = df.drop(columns=["discount"])

    return df


def add_calculated_fields(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["gross_revenue"] = df["quantity"] * df["unit_price"]
    df["discount_amount"] = df["gross_revenue"] * df["discount_rate"]
    df["net_revenue"] = df["gross_revenue"] - df["discount_amount"]
    df["total_order_value"] = df["net_revenue"] + df["shipping_cost"]
    df["shipping_days"] = (df["ship_date"] - df["order_date"]).dt.days.astype("Int64")

    money_columns = [
        "unit_price",
        "shipping_cost",
        "gross_revenue",
        "discount_amount",
        "net_revenue",
        "total_order_value",
    ]
    df[money_columns] = df[money_columns].round(2)

    return df


def build_quality_issues(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame]:
    df = df.copy()
    issues_by_row = [[] for _ in range(len(df))]

    duplicate_rows = df.duplicated(keep=False)
    duplicate_rows_to_drop = df.duplicated(keep="first")

    email_pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    missing_order_date = df["order_date_raw"].isna()
    invalid_order_date = df["order_date_raw"].notna() & df["order_date"].isna()
    missing_ship_date = df["ship_date_raw"].isna()
    ship_date_before_order_date = (
        df["order_date"].notna()
        & df["ship_date"].notna()
        & (df["ship_date"] < df["order_date"])
    )
    missing_email = df["email_raw"].isna()
    invalid_email = df["email_raw"].notna() & ~df["email"].str.match(email_pattern)
    invalid_quantity = df["quantity"].isna() | (df["quantity"].fillna(0) <= 0)
    invalid_unit_price = df["unit_price"].isna() | (df["unit_price"].fillna(0) <= 0)
    invalid_discount = (
        df["discount_rate"].isna()
        | (df["discount_rate"].fillna(-1) < 0)
        | (df["discount_rate"].fillna(2) > 1)
    )
    invalid_shipping_cost = df["shipping_cost"].isna() | (
        df["shipping_cost"].fillna(-1) < 0
    )

    issue_rules = [
        ("duplicate_row", duplicate_rows),
        ("missing_order_date", missing_order_date),
        ("invalid_order_date", invalid_order_date),
        ("missing_ship_date", missing_ship_date),
        ("ship_date_before_order_date", ship_date_before_order_date),
        ("missing_email", missing_email),
        ("invalid_email", invalid_email),
        ("invalid_quantity", invalid_quantity),
        ("invalid_unit_price", invalid_unit_price),
        ("invalid_discount", invalid_discount),
        ("invalid_shipping_cost", invalid_shipping_cost),
    ]

    for issue_name, mask in issue_rules:
        for position, has_issue in enumerate(mask.fillna(False)):
            if has_issue:
                issues_by_row[position].append(issue_name)

    df["quality_issues"] = ["; ".join(issues) for issues in issues_by_row]
    df["quality_issue_count"] = [len(issues) for issues in issues_by_row]

    critical_issue = (
        duplicate_rows_to_drop
        | missing_order_date
        | invalid_order_date
        | ship_date_before_order_date
        | invalid_quantity
        | invalid_unit_price
        | invalid_discount
        | invalid_shipping_cost
    )

    issue_rows = df[df["quality_issue_count"] > 0].copy()
    issue_columns = [
        "order_id",
        "customer_id",
        "customer_name",
        "email_raw",
        "order_date_raw",
        "ship_date_raw",
        "product_id",
        "product_name",
        "quantity_raw",
        "unit_price_raw",
        "discount_raw",
        "shipping_cost_raw",
        "quality_issue_count",
        "quality_issues",
    ]
    issue_rows = issue_rows[issue_columns]

    return issue_rows, critical_issue, df


def filter_clean_records(df: pd.DataFrame, critical_issue: pd.Series) -> pd.DataFrame:
    cleaned_df = df[~critical_issue].drop_duplicates().copy()
    cleaned_df = cleaned_df.drop(columns=AUDIT_COLUMNS, errors="ignore")
    cleaned_df["quantity"] = cleaned_df["quantity"].astype("Int64")

    ordered_columns = [
        "order_id",
        "order_date",
        "ship_date",
        "shipping_days",
        "customer_id",
        "customer_name",
        "email",
        "city",
        "state",
        "country",
        "region",
        "product_id",
        "product_name",
        "category",
        "quantity",
        "unit_price",
        "discount_rate",
        "discount_amount",
        "shipping_cost",
        "gross_revenue",
        "net_revenue",
        "total_order_value",
        "order_status",
        "payment_method",
        "quality_issue_count",
        "quality_issues",
    ]
    return cleaned_df[ordered_columns]


def table_to_markdown(df: pd.DataFrame, index: bool = False) -> str:
    if df.empty:
        return "_No records._"
    return df.to_markdown(index=index)


def currency(value: float) -> str:
    return f"${value:,.2f}"


def create_report(
    raw_df: pd.DataFrame, cleaned_df: pd.DataFrame, quality_issues_df: pd.DataFrame
) -> str:
    revenue_df = cleaned_df[
        ~cleaned_df["order_status"].isin(REVENUE_EXCLUDED_STATUSES)
    ].copy()

    overview = pd.DataFrame(
        [
            ("Raw rows", len(raw_df)),
            ("Clean analysis-ready rows", len(cleaned_df)),
            ("Rows with quality issues", len(quality_issues_df)),
            ("Exact duplicate rows removed", raw_df.duplicated().sum()),
            ("Unique customers", cleaned_df["customer_id"].nunique()),
            ("Unique products", cleaned_df["product_id"].nunique()),
            ("Net revenue", currency(revenue_df["net_revenue"].sum())),
            ("Total order value", currency(revenue_df["total_order_value"].sum())),
            ("Average order value", currency(revenue_df["total_order_value"].mean())),
        ],
        columns=["Metric", "Value"],
    )

    if quality_issues_df.empty:
        issue_summary = pd.DataFrame(columns=["Issue", "Rows affected"])
    else:
        issue_summary = (
            quality_issues_df["quality_issues"]
            .str.split("; ")
            .explode()
            .value_counts()
            .rename_axis("Issue")
            .reset_index(name="Rows affected")
        )

    revenue_by_region = (
        revenue_df.groupby("region", dropna=False)
        .agg(
            orders=("order_id", "count"),
            net_revenue=("net_revenue", "sum"),
            total_order_value=("total_order_value", "sum"),
        )
        .sort_values("net_revenue", ascending=False)
        .reset_index()
    )

    revenue_by_category = (
        revenue_df.groupby("category", dropna=False)
        .agg(
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            net_revenue=("net_revenue", "sum"),
        )
        .sort_values("net_revenue", ascending=False)
        .reset_index()
    )

    top_products = (
        revenue_df.groupby("product_name", dropna=False)
        .agg(
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            net_revenue=("net_revenue", "sum"),
        )
        .sort_values("net_revenue", ascending=False)
        .head(5)
        .reset_index()
    )

    orders_by_status = (
        cleaned_df["order_status"]
        .value_counts()
        .rename_axis("order_status")
        .reset_index(name="orders")
    )

    for table in [revenue_by_region, revenue_by_category, top_products]:
        money_columns = table.select_dtypes(include=["float", "Float64"]).columns
        table[money_columns] = table[money_columns].round(2)

    report = "# E-Commerce Orders Data Pipeline Report\n\n"
    report += "## Pipeline Overview\n\n"
    report += table_to_markdown(overview)
    report += "\n\n"
    report += "## Data Quality Issues\n\n"
    report += table_to_markdown(issue_summary)
    report += "\n\n"
    report += "## Revenue by Region\n\n"
    report += table_to_markdown(revenue_by_region)
    report += "\n\n"
    report += "## Revenue by Category\n\n"
    report += table_to_markdown(revenue_by_category)
    report += "\n\n"
    report += "## Top 5 Products by Net Revenue\n\n"
    report += table_to_markdown(top_products)
    report += "\n\n"
    report += "## Orders by Status\n\n"
    report += table_to_markdown(orders_by_status)
    report += "\n"

    return report


def save_outputs(
    cleaned_df: pd.DataFrame,
    quality_issues_df: pd.DataFrame,
    report: str,
    cleaned_data_path: str | Path = CLEANED_DATA_PATH,
    quality_issues_path: str | Path = QUALITY_ISSUES_PATH,
    report_path: str | Path = REPORT_PATH,
) -> None:
    cleaned_data_path = resolve_path(cleaned_data_path)
    quality_issues_path = resolve_path(quality_issues_path)
    report_path = resolve_path(report_path)

    cleaned_data_path.parent.mkdir(parents=True, exist_ok=True)
    quality_issues_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    cleaned_df.to_csv(cleaned_data_path, index=False)
    quality_issues_df.to_csv(quality_issues_path, index=False)
    report_path.write_text(report, encoding="utf-8")


def run_pipeline(
    raw_data_path: str | Path = RAW_DATA_PATH,
    cleaned_data_path: str | Path = CLEANED_DATA_PATH,
    quality_issues_path: str | Path = QUALITY_ISSUES_PATH,
    report_path: str | Path = REPORT_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw_df = load_data(raw_data_path)

    working_df = clean_column_names(raw_df)
    working_df = clean_text_fields(working_df)
    working_df = standardize_values(working_df)
    working_df = convert_data_types(working_df)
    working_df = add_calculated_fields(working_df)

    quality_issues_df, critical_issue, working_df = build_quality_issues(working_df)
    cleaned_df = filter_clean_records(working_df, critical_issue)
    report = create_report(raw_df, cleaned_df, quality_issues_df)

    save_outputs(
        cleaned_df=cleaned_df,
        quality_issues_df=quality_issues_df,
        report=report,
        cleaned_data_path=cleaned_data_path,
        quality_issues_path=quality_issues_path,
        report_path=report_path,
    )

    print("Pipeline completed successfully.")
    print(f"Raw rows loaded: {len(raw_df)}")
    print(f"Clean rows saved: {len(cleaned_df)}")
    print(f"Rows with quality issues: {len(quality_issues_df)}")
    print(f"Cleaned data: {resolve_path(cleaned_data_path)}")
    print(f"Quality issues: {resolve_path(quality_issues_path)}")
    print(f"Report: {resolve_path(report_path)}")

    return cleaned_df, quality_issues_df


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the CSV orders data pipeline.")
    parser.add_argument("--input", default=RAW_DATA_PATH, help="Raw CSV input path.")
    parser.add_argument(
        "--cleaned-output",
        default=CLEANED_DATA_PATH,
        help="Cleaned CSV output path.",
    )
    parser.add_argument(
        "--issues-output",
        default=QUALITY_ISSUES_PATH,
        help="Data quality issues CSV output path.",
    )
    parser.add_argument(
        "--report-output",
        default=REPORT_PATH,
        help="Markdown summary report output path.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(
        raw_data_path=args.input,
        cleaned_data_path=args.cleaned_output,
        quality_issues_path=args.issues_output,
        report_path=args.report_output,
    )
