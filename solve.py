"""Tələbənin datasını təmizlə, kitabxanaları müqayisə et və hesabatı yaz."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
from statistics import mean
from time import perf_counter

import pandas as pd
import polars as pl
from pandas.testing import assert_frame_equal

from analysis import first_order_gap, join_orders, pandas_run, revenue_pivot
from cleaning import LOG_COLUMNS, clean_customers, clean_orders
from lazy_analysis import polars_join, polars_pivot
from profile_data import read_customers, read_orders
from report import write_report


def read_max_amount(value):
    try:
        cents = Decimal(value) * 100
        if cents.is_finite() and cents == cents.to_integral_value() and 0 <= cents <= 2**63 - 1:
            return int(cents)
    except InvalidOperation:
        pass
    raise argparse.ArgumentTypeError("Mənfi olmayan, ən çox iki onluq mərtəbəli məbləğ daxil edin.")


def benchmark(sid, max_amount_cents):
    def run_pandas():
        return pandas_run(sid, max_amount_cents=max_amount_cents)

    def run_polars():
        return polars_pivot(polars_join(sid, max_amount_cents=max_amount_cents)).collect()

    functions = {"pandas": run_pandas, "Polars": run_polars}
    timings = {name: [] for name in functions}
    for names in (("pandas", "Polars"), ("Polars", "pandas"), ("pandas", "Polars")):
        results = {}
        for name in names:
            start = perf_counter()
            results[name] = functions[name]()
            timings[name].append(perf_counter() - start)
        polars_frame = pd.DataFrame(results["Polars"].to_dict(as_series=False)).set_index("city")
        assert_frame_equal(results["pandas"], polars_frame, check_names=False)
    return timings


def verify_join(pandas_result, polars_result):
    actual = pd.DataFrame(polars_result.collect().to_dict(as_series=False))
    actual["order_date"] = pd.to_datetime(actual["order_date"])
    expected = pandas_result.sort_values("order_id").reset_index(drop=True)
    actual = actual[expected.columns].sort_values("order_id").reset_index(drop=True)
    assert_frame_equal(expected, actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("student_id", help="Rəqəmli və ya M prefiksli tələbə ID-si.")
    parser.add_argument("--max-amount", type=read_max_amount, help="Saxlanılan maksimum məbləğ.")
    args = parser.parse_args()
    try:
        sid = int(args.student_id.removeprefix("M"))
    except ValueError:
        parser.error("Tələbə ID-sinin M prefiksindən sonrakı hissəsi tam ədəd olmalıdır.")

    log = []
    raw_orders = read_orders(sid)
    raw_customers = read_customers(sid)
    customers = clean_customers(raw_customers, log)
    orders = clean_orders(raw_orders, log, max_amount_cents=args.max_amount)
    joined = join_orders(orders, customers, log)
    matched_customers = joined["customer_id"].nunique()
    gaps = first_order_gap(joined)

    print(f"Tələbə ID: {args.student_id}")
    print(f"Generator ID: {sid}")
    print(f"Müştəri sətirləri: {len(raw_customers)} → {len(customers)}")
    print(f"Sifariş sətirləri: {len(raw_orders)} → {len(orders)} → {len(joined)}")
    print(f"Müştərisi tapılmayan sifarişlər: {len(orders) - len(joined)}")
    print(f"Qalan sifarişlərdə fərqli müştərilər: {matched_customers}")
    print(f"İlk iki sifariş arasındakı median: {gaps.median():g} gün ({len(gaps)} müştəri)")
    if args.max_amount is not None:
        print(f"Tətbiq edilən maksimum məbləğ: {args.max_amount / 100:.2f}")
        return

    lazy_joined = polars_join(sid)
    verify_join(joined, lazy_joined)
    timings = benchmark(sid, args.max_amount)
    print("Pandas və Polars: təmiz sətirlər və pivot dəyərləri eynidir.")
    for library, measurements in timings.items():
        print(f"{library}: orta {mean(measurements) * 1000:.2f} ms")

    with open("cleaning_log.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(LOG_COLUMNS)
        writer.writerows(log)
    write_report(args.student_id, sid, raw_orders, raw_customers, customers, joined, gaps, log,
                 revenue_pivot(joined), timings, polars_pivot(lazy_joined).explain(optimized=True))


if __name__ == "__main__":
    main()
