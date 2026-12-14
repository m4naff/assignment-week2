"""Xam sifarişlərin və müştərilərin ilkin profili."""

import argparse

import pandas as pd


def read_orders(sid):
    return pd.read_csv(f"orders_{sid}.csv", dtype={"amount": "string"})


def read_customers(sid):
    return pd.read_json(f"customers_{sid}.jsonl", lines=True)


def show_profile(name, frame):
    print(f"\n{name} | shape = {frame.shape}")
    print("info()")
    frame.info(show_counts=True)
    print("\nisna().sum()")
    print(frame.isna().sum().to_string())

    columns = ("status", "amount") if name == "orders" else ("city", "email")
    for column in columns:
        counts = frame[column].value_counts(dropna=False)
        print(f"\n{column}.value_counts(dropna=False) — ilk 12")
        print(counts.head(12).to_string())

    if name == "orders":
        amounts = pd.to_numeric(frame["amount"], errors="coerce")
        print(f"\nMənfi məbləğli sifarişlər (xam sətirlər): {amounts.lt(0).sum()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sid", type=int)
    parser.add_argument("--table", choices=("orders", "customers", "both"), default="both")
    args = parser.parse_args()
    print(f"Tələbə ID: {args.sid}")
    if args.table in ("orders", "both"):
        show_profile("orders", read_orders(args.sid))
    if args.table in ("customers", "both"):
        show_profile("customers", read_customers(args.sid))


if __name__ == "__main__":
    main()
