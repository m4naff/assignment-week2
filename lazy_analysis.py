"""Polars ilə təmizləmə, birləşdirmə və gəlir pivotu."""

import polars as pl

from analysis import MONTHS
from cleaning import AS_OF, CITY_NAMES, STATUSES


def polars_join(sid, *, max_amount_cents=None):
    city = pl.col("city").str.normalize("NFC").str.strip_chars().replace(CITY_NAMES)
    phone = pl.col("phone").str.replace_all(r"[^0-9]", "").str.replace(r"^0", "994")
    customers = (
        pl.scan_ndjson(f"customers_{sid}.jsonl")
        .unique(subset="customer_id", keep="first")
        .with_columns(city, (pl.lit("+") + phone).alias("phone"))
    )
    orders = (
        pl.scan_csv(f"orders_{sid}.csv", schema_overrides={"amount": pl.String}, null_values="N/A")
        .unique(subset="order_id", keep="first")
        .with_columns(
            pl.col("status").str.strip_chars().str.to_lowercase(),
            pl.col("amount").cast(pl.Float64, strict=False),
            pl.col("order_date").str.strptime(pl.Date, "%d.%m.%Y", strict=False),
        )
        .filter(pl.col("status").is_in(STATUSES), pl.col("amount") >= 0,
                pl.col("order_date") <= AS_OF)
        .with_columns((pl.col("amount") * 100).round().cast(pl.Int64).alias("amount_cents"))
        .drop("amount")
    )
    if max_amount_cents is not None:
        orders = orders.filter(pl.col("amount_cents") <= max_amount_cents)
    return orders.join(customers, on="customer_id", how="inner", validate="m:1")


def polars_pivot(joined):
    return (
        joined.filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.strftime("%m").alias("month"))
        .pivot("month", MONTHS, index="city", values="amount_cents", aggregate_function="sum")
        .with_columns(pl.col(MONTHS).fill_null(0))
        .select("city", *MONTHS)
        .sort("city")
    )
