"""Fərdi icranın nəticələrindən REPORT.md hazırla."""

import platform
from math import floor
from pathlib import Path
from statistics import mean

import pandas as pd
import polars as pl

from cleaning import AS_OF


def money(cents):
    units, change = divmod(int(cents), 100)
    return f"{units:,}.{change:02d}".replace(",", " ")


def table(headers, rows):
    lines = [headers, ["---"] * len(headers), *rows]
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in lines)


def write_report(student_id, sid, raw_orders, raw_customers, customers, joined, gaps, log, pivot, timings, plan):
    affected = {step: count for step, _, _, count, _ in log}
    completed = joined.loc[joined["status"].eq("completed")]
    city_total = pivot.sum(axis=1)
    month_total = pivot.sum()
    peak_city, peak_month = city_total.idxmax(), month_total.idxmax()
    peak_cell = pivot.stack().idxmax()

    amounts = joined["amount_cents"]
    q1, q3 = amounts.quantile([0.25, 0.75])
    cutoff = floor(q3 + 1.5 * (q3 - q1))
    outliers = amounts.gt(cutoff)
    completed_outliers = completed.loc[completed["amount_cents"].gt(cutoff), "amount_cents"]
    excess_revenue = completed_outliers.sum()
    total_revenue = completed["amount_cents"].sum()

    duplicated_merge = completed.merge(raw_customers[["customer_id"]], on="customer_id", how="inner")
    duplicated_revenue = duplicated_merge["amount_cents"].sum()

    raw_na = raw_orders["amount"].isna().sum()
    raw_negative = pd.to_numeric(raw_orders["amount"], errors="coerce").lt(0).sum()
    raw_completed_variants = raw_orders["status"].value_counts()
    missing_email = affected["Boş e-poçt"]
    invalid_phone = (~customers["phone"].str.fullmatch(r"\+994\d{9}", na=False)).sum()
    sample = raw_orders.sample(15, random_state=1)
    amount_summary = pd.to_numeric(raw_orders["amount"], errors="coerce").describe()
    pivot_table = table(["Şəhər", *pivot.columns],
                        [[city, *map(money, row)] for city, row in pivot.iterrows()])
    timing_table = table(["Kitabxana", "1 (ms)", "2 (ms)", "3 (ms)", "Orta (ms)"],
                         [[name, *(f"{value * 1000:.2f}" for value in values), f"{mean(values) * 1000:.2f}"]
                          for name, values in timings.items()])
    removed_table = table(["Addım", "Əvvəl", "Sonra", "Atılan", "Səbəb"],
                          [[step, before, after, count, reason] for step, before, after, count, reason in log
                           if before > after])
    customer_not_found = affected["Müştərisi tapılmayan sifariş"]
    pandas_time, polars_time = mean(timings["pandas"]), mean(timings["Polars"])
    fastest = min(timings, key=lambda name: mean(timings[name]))
    plan = "\n".join(line.rstrip() for line in plan.splitlines())
    report = f"""# Həftə 2 — Çirkli datanın təmizlənməsi

Tələbə ID-si **{student_id}**, qrup **M656a**. `gen_w2.py` tam ədəd qəbul etdiyi üçün generatora **{sid}** ötürüldü.

## İlkin tanıma

- Xam faylda **{raw_na}** sifarişin məbləği `N/A` kimi qeyd edilib.
- Xam faylda **{raw_negative}** mənfi məbləğli sətir var.
- Eyni status iki formada yazılıb. `completed` xam faylda **{raw_completed_variants.get('completed', 0)}**, `Completed` isə **{raw_completed_variants.get('Completed', 0)}** dəfə görünür.

## Sətir sayları və itkilər

Müştəri cədvəli **{len(raw_customers)} → {len(customers)}**, sifariş cədvəli **{len(raw_orders)} → {len(joined)}** sətir oldu. Səbəblər ardıcıllıqla hesablanıb. Hər sətir yalnız ilk uyğun atılma səbəbində sayılır.

{removed_table}

## Məlumat keyfiyyətinin altı ölçüsü

| Ölçü | Yoxlama və nəticə |
| --- | --- |
| Tamlıq | Dublikatlar çıxarıldıqdan sonra **{missing_email}** müştərinin e-poçtu boş qaldı və **{affected['Boş və ya qeyri-rəqəm məbləğ']}** sifarişdə istifadə oluna bilən məbləğ tapılmadı. |
| Unikallıq | `{len(raw_customers)}` müştəri sətrindən **{affected['Müştəri dublikatı']}**, `{len(raw_orders)}` sifariş sətrindən isə **{affected['Sifariş dublikatı']}** təkrar açar çıxarıldı. |
| Düzgünlük | Məbləğin sıfırdan kiçik olmaması, tarixin oxuna bilməsi və statusun icazəli siyahıda olması yoxlandı. **{affected['Mənfi məbləğ']}** mənfi məbləğ, **{affected['Etibarsız tarix']}** oxunmayan tarix, **{affected['Naməlum status']}** naməlum status tapıldı. |
| Ardıcıllıq | **{affected['Şəhər adı']}** şəhər adı, **{affected['Telefon formatı']}** telefon və **{affected['Status formatı']}** status dəyişdi. Standartlaşdırmadan sonra **{invalid_phone}** telefon formatı qaydaya uyğun gəlmədi və **{customer_not_found}** sifarişin müştəri açarı qarşı cədvəldə tapılmadı. |
| Vaxtında olma | Datasetin 2026 dövrü üçün son tarix **{AS_OF:%d.%m.%Y}** götürüldü. Bu sərhəddən sonrakı **{affected['Gələcək tarix']}** sifariş çıxarıldı. |
| Dəqiqlik | Mənbədə sifarişin həqiqi qiyməti və telefonun kimə aid olması haqqında müstəqil məlumat yoxdur. Məbləğ üçün IQR yoxlaması **{int(outliers.sum())}** şübhəli dəyər göstərdi. Belə yoxlama yalnız şübhəli dəyərləri işarələyir. |

## Birləşdirmə

Pandas-da sifarişlər solda qalmaqla `how="left"`, `validate="many_to_one"` və `indicator=True` işlədildi. Sağ cədvəldə `customer_id` unikallaşdırıldı. `_merge == "left_only"` olan **{customer_not_found}** sifariş şəhər və müştəri analizindən çıxarıldı, çünki təsdiqlənmiş müştəri və şəhər məlum deyildi. Birləşdirmədən sonra **{len(joined)}** sifariş qaldı.

## Analitik nəticələr

Şəhər × ay gəlir cədvəli **{len(completed)}** tamamlanmış sifarişdən qurulub. Məbləğlər iki onluq mərtəbə ilə göstərilib.

{pivot_table}

- **Ən yüksək aylıq gəlir** 2026-{peak_month} ayında **{money(month_total[peak_month])}** oldu.
- **Ən yüksək şəhər gəliri** {peak_city} üzrə **{money(city_total[peak_city])}** oldu.
- **Ən yüksək şəhər–ay xanası** {peak_cell[0]}, 2026-{peak_cell[1]} üzrə **{money(pivot.loc[peak_cell])}** oldu.
- **İlk iki sifariş arasındakı median** ən azı iki etibarlı sifarişi olan **{len(gaps)}** müştəri üzrə **{gaps.median():g} gün** oldu. Bu hesablamaya bütün etibarlı statuslar daxildir. Sifarişlər tarixə və eyni tarix daxilində `order_id`-yə görə sıralandı. Eyni tarixli ilk iki sifarişin fərqi 0 gündür.

## Kənar dəyərlər

Birləşdirmədən sonra məbləğin yuxarı IQR sərhədi `Q3 + 1.5 × (Q3 − Q1)` ilə hesablandı. Qəpiyə qədər aşağı yuvarlaqlaşdırılmış sərhəd **{money(cutoff)}** oldu. Bu həddi keçən **{int(outliers.sum())}** sifariş saxlanıldı. Generator məbləğin böyüdüldüyünü göstərən ayrıca sütun vermir və IQR həddi ilə bəzi normal sifarişlər də silinə bilər.

Bu qrupun **{len(completed_outliers)}** tamamlanmış sifarişi ümumi **{money(total_revenue)}** gəlirə **{money(excess_revenue)}** əlavə edir ({100 * excess_revenue / total_revenue:.2f}%). Hədd tətbiq edilsə, **{len(joined) - int(outliers.sum())}** sifariş qalar, gəlir isə **{money(total_revenue - excess_revenue)}** olar.

## Pandas və Polars

Təmizlənmiş sifarişlər və 12 aylıq pivotun hər bir xanası yoxlanıldı. Nəticələr eynidir. Hər iki icrada diskdən oxuma, təmizləmə, birləşdirmə və pivot daxil edildi. Audit, hesabat və nəticələrin müqayisəsi vaxt ölçməsinə daxil edilmədi. Polars optimallaşdırılmış pivot planında nəticə üçün istifadə edilməyən sütunları oxumaya bilər.

{timing_table}

Bu icrada **{fastest}** daha sürətli oldu. Orta fərq **{abs(pandas_time - polars_time) * 1000:.2f} ms**, vaxtların nisbəti **{max(pandas_time, polars_time) / min(pandas_time, polars_time):.2f} dəfə** oldu. Python {platform.python_version()}, pandas {pd.__version__}, Polars {pl.__version__}.

`explain(optimized=True)` çıxışı

```text
{plan}
```

## Sınanan üsullar

- `sample(15, random_state=1)` nümunəsində `Completed` və `completed` birlikdə **{sample['status'].isin(['completed', 'Completed']).sum()}** dəfə göründü. Dəqiq sayları bütün cədvəldə `value_counts()` ilə yoxladım.
- Rəqəmə çevrilmiş xam məbləğdə `describe()` **{amount_summary['50%']:.2f}** median və **{amount_summary['max']:.2f}** maksimum göstərdi. Maksimumla median arasındakı fərqi IQR ilə ayrıca araşdırdım.
- Tamamlanmış sifarişlər xam müştəri cədvəli ilə birləşdirilsəydi, **{len(duplicated_merge) - len(completed)}** artıq sətir və **{money(duplicated_revenue - total_revenue)}** artıq gəlir yaranardı.

## Təkrar icra və müdafiə

```bash
python -m pip install -r requirements.txt
python gen_w2.py {sid}
python profile_data.py {sid}
python solve.py {student_id}
python solve.py {student_id} --max-amount {cutoff // 100}.{cutoff % 100:02d}
```

Sonuncu əmr yuxarı həddi tətbiq edir və yeni sətir sayını terminalda göstərir. Əsas hesabat və təmizləmə jurnalı əvvəlki qayda ilə qalır.
"""
    Path("REPORT.md").write_text(report, encoding="utf-8")
