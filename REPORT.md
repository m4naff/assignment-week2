# Həftə 2 — Çirkli datanın təmizlənməsi

Tələbə ID-si **M2026201217**, qrup **M656a**. `gen_w2.py` tam ədəd qəbul etdiyi üçün generatora **2026201217** ötürüldü.

## İlkin tanıma

- Xam faylda **153** sifarişin məbləği `N/A` kimi qeyd edilib.
- Xam faylda **316** mənfi məbləğli sətir var.
- Eyni status iki formada yazılıb. `completed` xam faylda **15300**, `Completed` isə **15470** dəfə görünür.

## Sətir sayları və itkilər

Müştəri cədvəli **2233 → 2217**, sifariş cədvəli **61566 → 59803** sətir oldu. Səbəblər ardıcıllıqla hesablanıb. Hər sətir yalnız ilk uyğun atılma səbəbində sayılır.

| Addım | Əvvəl | Sonra | Atılan | Səbəb |
| --- | --- | --- | --- | --- |
| Müştəri dublikatı | 2233 | 2217 | 16 | Hər customer_id üçün ilk sətir saxlanıldı. |
| Sifariş dublikatı | 61566 | 61217 | 349 | Hər order_id üçün ilk sətir saxlanıldı. |
| Boş və ya qeyri-rəqəm məbləğ | 61217 | 61064 | 153 | Məbləği məlum olmayan sifarişlər çıxarıldı. |
| Mənfi məbləğ | 61064 | 60749 | 315 | Generatorun mənfi məbləğ əlavə etdiyi sifarişlər çıxarıldı. |
| Gələcək tarix | 60749 | 60633 | 116 | 31.12.2026 tarixindən sonrakı sifarişlər çıxarıldı. |
| Müştərisi tapılmayan sifariş | 60633 | 59803 | 830 | Müştəri və şəhər təsdiqlənmədiyi üçün analitikadan çıxarıldı. |

## Məlumat keyfiyyətinin altı ölçüsü

| Ölçü | Yoxlama və nəticə |
| --- | --- |
| Tamlıq | Dublikatlar çıxarıldıqdan sonra **82** müştərinin e-poçtu boş qaldı və **153** sifarişdə istifadə oluna bilən məbləğ tapılmadı. |
| Unikallıq | `2233` müştəri sətrindən **16**, `61566` sifariş sətrindən isə **349** təkrar açar çıxarıldı. |
| Düzgünlük | Məbləğin sıfırdan kiçik olmaması, tarixin oxuna bilməsi və statusun icazəli siyahıda olması yoxlandı. **315** mənfi məbləğ, **0** oxunmayan tarix, **0** naməlum status tapıldı. |
| Ardıcıllıq | **1365** şəhər adı, **2217** telefon və **15383** status dəyişdi. Standartlaşdırmadan sonra **0** telefon formatı qaydaya uyğun gəlmədi və **830** sifarişin müştəri açarı qarşı cədvəldə tapılmadı. |
| Vaxtında olma | Datasetin 2026 dövrü üçün son tarix **31.12.2026** götürüldü. Bu sərhəddən sonrakı **116** sifariş çıxarıldı. |
| Dəqiqlik | Mənbədə sifarişin həqiqi qiyməti və telefonun kimə aid olması haqqında müstəqil məlumat yoxdur. Məbləğ üçün IQR yoxlaması **3829** şübhəli dəyər göstərdi. Belə yoxlama yalnız şübhəli dəyərləri işarələyir. |

## Birləşdirmə

Pandas-da sifarişlər solda qalmaqla `how="left"`, `validate="many_to_one"` və `indicator=True` işlədildi. Sağ cədvəldə `customer_id` unikallaşdırıldı. `_merge == "left_only"` olan **830** sifariş şəhər və müştəri analizindən çıxarıldı, çünki təsdiqlənmiş müştəri və şəhər məlum deyildi. Birləşdirmədən sonra **59803** sifariş qaldı.

## Analitik nəticələr

Şəhər × ay gəlir cədvəli **29890** tamamlanmış sifarişdən qurulub. Məbləğlər iki onluq mərtəbə ilə göstərilib.

| Şəhər | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bakı | 102 166.27 | 69 572.58 | 52 931.79 | 83 082.26 | 74 877.51 | 49 125.36 | 28 414.81 | 27 595.02 | 29 816.42 | 61 169.71 | 29 632.00 | 28 205.36 |
| Gəncə | 65 479.29 | 43 679.42 | 29 940.98 | 54 690.71 | 103 329.66 | 65 484.26 | 46 664.57 | 24 994.31 | 93 430.21 | 57 941.59 | 34 359.74 | 37 686.42 |
| Lənkəran | 73 086.62 | 52 583.52 | 66 206.24 | 89 370.93 | 77 994.07 | 74 257.50 | 74 879.17 | 36 012.85 | 38 032.07 | 102 955.76 | 77 990.00 | 27 840.22 |
| Sumqayıt | 35 448.93 | 69 389.11 | 26 770.55 | 24 429.30 | 68 208.61 | 70 949.93 | 25 422.43 | 101 386.99 | 44 479.61 | 25 142.60 | 143 604.24 | 24 910.30 |

- **Ən yüksək aylıq gəlir** 2026-05 ayında **324 409.85** oldu.
- **Ən yüksək şəhər gəliri** Lənkəran üzrə **791 208.95** oldu.
- **Ən yüksək şəhər–ay xanası** Sumqayıt, 2026-11 üzrə **143 604.24** oldu.
- **İlk iki sifariş arasındakı median** ən azı iki etibarlı sifarişi olan **2217** müştəri üzrə **9 gün** oldu. Bu hesablamaya bütün etibarlı statuslar daxildir. Sifarişlər tarixə və eyni tarix daxilində `order_id`-yə görə sıralandı. Eyni tarixli ilk iki sifarişin fərqi 0 gündür.

## Kənar dəyərlər

Birləşdirmədən sonra məbləğin yuxarı IQR sərhədi `Q3 + 1.5 × (Q3 − Q1)` ilə hesablandı. Qəpiyə qədər aşağı yuvarlaqlaşdırılmış sərhəd **113.13** oldu. Bu həddi keçən **3829** sifariş saxlanıldı. Generator məbləğin böyüdüldüyünü göstərən ayrıca sütun vermir və IQR həddi ilə bəzi normal sifarişlər də silinə bilər.

Bu qrupun **1877** tamamlanmış sifarişi ümumi **2 745 621.80** gəlirə **1 704 399.89** əlavə edir (62.08%). Hədd tətbiq edilsə, **55974** sifariş qalar, gəlir isə **1 041 221.91** olar.

## Pandas və Polars

Təmizlənmiş sifarişlər və 12 aylıq pivotun hər bir xanası yoxlanıldı. Nəticələr eynidir. Hər iki icrada diskdən oxuma, təmizləmə, birləşdirmə və pivot daxil edildi. Audit, hesabat və nəticələrin müqayisəsi vaxt ölçməsinə daxil edilmədi. Polars optimallaşdırılmış pivot planında nəticə üçün istifadə edilməyən sütunları oxumaya bilər.

| Kitabxana | 1 (ms) | 2 (ms) | 3 (ms) | Orta (ms) |
| --- | --- | --- | --- | --- |
| pandas | 308.17 | 326.39 | 348.13 | 327.56 |
| Polars | 67.13 | 52.94 | 62.03 | 60.70 |

Bu icrada **Polars** daha sürətli oldu. Orta fərq **266.87 ms**, vaxtların nisbəti **5.40 dəfə** oldu. Python 3.12.16, pandas 2.2.3, Polars 1.44.2.

`explain(optimized=True)` çıxışı

```text
SORT BY [col("city")]
   WITH_COLUMNS:
   [col("01").fill_null([0]), col("02").fill_null([0]), col("03").fill_null([0]), col("04").fill_null([0]), col("05").fill_null([0]), col("06").fill_null([0]), col("07").fill_null([0]), col("08").fill_null([0]), col("09").fill_null([0]), col("10").fill_null([0]), col("11").fill_null([0]), col("12").fill_null([0])]
    AGGREGATE[maintain_order: false]
      [col("amount_cents").filter(col("month") ==v "01").sum().alias("01"), col("amount_cents").filter(col("month") ==v "02").sum().alias("02"), col("amount_cents").filter(col("month") ==v "03").sum().alias("03"), col("amount_cents").filter(col("month") ==v "04").sum().alias("04"), col("amount_cents").filter(col("month") ==v "05").sum().alias("05"), col("amount_cents").filter(col("month") ==v "06").sum().alias("06"), col("amount_cents").filter(col("month") ==v "07").sum().alias("07"), col("amount_cents").filter(col("month") ==v "08").sum().alias("08"), col("amount_cents").filter(col("month") ==v "09").sum().alias("09"), col("amount_cents").filter(col("month") ==v "10").sum().alias("10"), col("amount_cents").filter(col("month") ==v "11").sum().alias("11"), col("amount_cents").filter(col("month") ==v "12").sum().alias("12")] BY [col("city")]
      FROM
      simple π 3/3 ["city", "amount_cents", ... 1 other column]
         WITH_COLUMNS:
         [col("order_date").dt.to_string().alias("month")]
          simple π 3/3 ["order_date", "amount_cents", ... 1 other column]
            INNER JOIN:
            LEFT PLAN ON: [col("customer_id")]
              simple π 3/3 ["order_date", "amount_cents", ... 1 other column]
                 WITH_COLUMNS:
                 [((col("amount") * 100.0)).round().strict_cast(Int64).alias("amount_cents")]
                  simple π 3/3 ["customer_id", "order_date", ... 1 other column]
                    FILTER ((col("amount") >= 0.0) & (col("order_date") <= 2026-12-31)) & (col("status").is_in([["completed", "cancelled", "new"]]) & (col("status") == "completed"))
                    FROM
                      simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                         WITH_COLUMNS:
                         [col("status").str.strip_chars([null]).str.to_lowercase(), col("amount").cast(Float64), col("order_date").str.strptime(["raise"])]
                          simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                            UNIQUE[maintain_order: false, keep_strategy: First] BY Some(["order_id"])
                              simple π 5/5 ["customer_id", "order_date", ... 3 other columns]
                                Csv SCAN [orders_2026201217.csv]
                                PROJECT 5/5 COLUMNS
                                ESTIMATED ROWS: 66568
            RIGHT PLAN ON: [col("customer_id")]
              simple π 2/2 ["city", "customer_id"]
                 WITH_COLUMNS:
                 [col("city").str.normalize().str.strip_chars([null]).replace([["BAKU", "baki", … "Lankaran"], ["Bakı", "Bakı", … "Lənkəran"]])]
                  UNIQUE[maintain_order: false, keep_strategy: First] BY Some(["customer_id"])
                    NDJson SCAN [customers_2026201217.jsonl]
                    PROJECT 2/4 COLUMNS
            END INNER JOIN
```

## Sınanan üsullar

- `sample(15, random_state=1)` nümunəsində `Completed` və `completed` birlikdə **4** dəfə göründü. Dəqiq sayları bütün cədvəldə `value_counts()` ilə yoxladım.
- Rəqəmə çevrilmiş xam məbləğdə `describe()` **32.92** median və **213710.00** maksimum göstərdi. Maksimumla median arasındakı fərqi IQR ilə ayrıca araşdırdım.
- Tamamlanmış sifarişlər xam müştəri cədvəli ilə birləşdirilsəydi, **201** artıq sətir və **8 202.98** artıq gəlir yaranardı.

## Təkrar icra və müdafiə

```bash
python -m pip install -r requirements.txt
python gen_w2.py 2026201217
python profile_data.py 2026201217
python solve.py M2026201217
python solve.py M2026201217 --max-amount 113.13
```

Sonuncu əmr yuxarı həddi tətbiq edir və yeni sətir sayını terminalda göstərir. Əsas hesabat və təmizləmə jurnalı əvvəlki qayda ilə qalır.
