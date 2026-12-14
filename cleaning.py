"""Pandas ilə təmizləmə qaydaları və sətir səviyyəsində audit."""

from datetime import date

import pandas as pd


AS_OF = date(2026, 12, 31)
STATUSES = ("completed", "cancelled", "new")
CITY_NAMES = {
    "BAKU": "Bakı",
    "baki": "Bakı",
    "Gence": "Gəncə",
    "GANJA": "Gəncə",
    "Sumgait": "Sumqayıt",
    "Lankaran": "Lənkəran",
}
LOG_COLUMNS = ("addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb")


def record(log, step, before, after, affected, reason):
    if log is not None:
        log.append((step, before, after, affected, reason))


def remove_rows(frame, rejected, log, step, reason):
    kept = frame.loc[~rejected].copy()
    record(log, step, len(frame), len(kept), len(frame) - len(kept), reason)
    return kept


def clean_customers(raw, log=None):
    customers = remove_rows(
        raw, raw.duplicated("customer_id"), log, "Müştəri dublikatı",
        "Hər customer_id üçün ilk sətir saxlanıldı.",
    )
    size = len(customers)
    city = customers["city"].str.normalize("NFC").str.strip().replace(CITY_NAMES)
    if log is not None:
        record(log, "Şəhər adı", size, size, customers["city"].ne(city).sum(),
               "Boşluqlar və alternativ yazılışlar standartlaşdırıldı.")
    customers["city"] = city

    phone = customers["phone"].str.replace(r"[^0-9]", "", regex=True)
    phone = "+" + phone.str.replace(r"^0", "994", regex=True)
    if log is not None:
        record(log, "Telefon formatı", size, size, customers["phone"].ne(phone).sum(),
               "Telefonlar +994XXXXXXXXX formasına salındı.")
        record(log, "Boş e-poçt", size, size, customers["email"].isna().sum(),
               "Real ünvanı çıxarmaq mümkün olmadığı üçün boş dəyər saxlanıldı.")
    customers["phone"] = phone
    return customers


def clean_orders(raw, log=None, *, max_amount_cents=None):
    orders = remove_rows(
        raw, raw.duplicated("order_id"), log, "Sifariş dublikatı",
        "Hər order_id üçün ilk sətir saxlanıldı.",
    )
    status = orders["status"].str.strip().str.lower()
    if log is not None:
        record(log, "Status formatı", len(orders), len(orders), orders["status"].ne(status).sum(),
               "Status dəyərləri kiçik hərflərə çevrildi və boşluqlar təmizləndi.")
    orders["status"] = status
    orders = remove_rows(orders, ~orders["status"].isin(STATUSES), log, "Naməlum status",
                         "Generatorun status siyahısından kənar dəyərlər çıxarıldı.")

    orders["amount"] = pd.to_numeric(orders["amount"], errors="coerce")
    orders = remove_rows(orders, orders["amount"].isna(), log, "Boş və ya qeyri-rəqəm məbləğ",
                         "Məbləği məlum olmayan sifarişlər çıxarıldı.")
    orders = remove_rows(orders, orders["amount"].lt(0), log, "Mənfi məbləğ",
                         "Generatorun mənfi məbləğ əlavə etdiyi sifarişlər çıxarıldı.")
    orders["amount_cents"] = orders.pop("amount").mul(100).round().astype("int64")

    orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y", errors="coerce")
    orders = remove_rows(orders, orders["order_date"].isna(), log, "Etibarsız tarix",
                         "Tarixə çevrilməyən dəyərlər çıxarıldı.")
    orders = remove_rows(orders, orders["order_date"].gt(pd.Timestamp(AS_OF)), log, "Gələcək tarix",
                         f"{AS_OF:%d.%m.%Y} tarixindən sonrakı sifarişlər çıxarıldı.")
    if max_amount_cents is not None:
        orders = remove_rows(orders, orders["amount_cents"].gt(max_amount_cents), log,
                             "Maksimum məbləğ həddi", "Seçilmiş həddən böyük sifarişlər çıxarıldı.")
    return orders
