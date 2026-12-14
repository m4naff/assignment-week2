"""Pandas ilə birləşdirmə və analitik göstəricilər."""

import pandas as pd

from cleaning import clean_customers, clean_orders, remove_rows
from profile_data import read_customers, read_orders


MONTHS = [f"{month:02d}" for month in range(1, 13)]


def join_orders(orders, customers, log=None):
    joined = orders.merge(customers, on="customer_id", how="left", validate="many_to_one", indicator=True)
    matched = remove_rows(joined, joined["_merge"].eq("left_only"), log, "Müştərisi tapılmayan sifariş",
                          "Müştəri və şəhər təsdiqlənmədiyi üçün analitikadan çıxarıldı.")
    return matched.drop(columns="_merge")


def revenue_pivot(joined):
    completed = joined.loc[joined["status"].eq("completed")].assign(
        month=lambda orders: orders["order_date"].dt.strftime("%m"),
    )
    pivot = completed.pivot_table(index="city", columns="month", values="amount_cents", fill_value=0,
                                  aggfunc="sum")
    return pivot.reindex(columns=MONTHS, fill_value=0).sort_index().astype("int64")


def pandas_run(sid, *, max_amount_cents=None):
    customers = clean_customers(read_customers(sid))
    orders = clean_orders(read_orders(sid), max_amount_cents=max_amount_cents)
    return revenue_pivot(join_orders(orders, customers))


def first_order_gap(joined):
    ordered = joined.sort_values(["customer_id", "order_date", "order_id"])
    first_two = ordered.groupby("customer_id").head(2)
    gaps = first_two.groupby("customer_id")["order_date"].diff().dropna().dt.days
    return gaps
