# Qərar jurnalı

| Məsələ | Seçilən qayda | Rədd edilən alternativ və səbəb |
| --- | --- | --- |
| Təkrar açarlar | Sifariş və müştəri açarlarına görə ilk sətir saxlanıldı. | Bütün nüsxələri saxlamaq rədd edildi, çünki təkrar sifariş gəliri artırır, təkrar müştəri isə bir sifarişi bir neçə sətrə çevirir. |
| Boş məbləğ | `N/A` olan sifariş çıxarıldı. | Medianla doldurmaq rədd edildi, çünki uydurulmuş qiymət gəlir hesabına daxil olardı. |
| Boş e-poçt | Müştəri saxlanıldı, e-poçt boş qaldı. | Müştərini silmək rədd edildi, çünki məlum şəhəri olan sifarişlər də itərdi. |
| Mənfi məbləğ | Generatorun mənfi etdiyi sifariş çıxarıldı. | Mütləq qiymət götürmək rədd edildi, çünki səhv sətri gəlir kimi əlavə edərdi. |
| Şəhər və status | Şəhərlər məlum yazılışlar üzrə eyniləşdirildi, statuslar kiçik hərfə çevrildi. | Xam yazılışları saxlamaq rədd edildi, çünki eyni şəhərin gəliri bölünər, bəzi tamamlanmış sifarişlər seçilməzdi. |
| Gələcək tarix | Datasetin 2026 dövrü üçün son tarix 31.12.2026 götürüldü. | Sistemin cari gününü sərhəd götürmək rədd edildi, çünki eyni dataset başqa gün işə salınanda nəticə dəyişərdi. |
| Müştərisi tapılmayan sifariş | Sol birləşdirmədə sayı hesablandı və analitikadan çıxarıldı. | `Naməlum` şəhər qrupu yaratmaq rədd edildi, çünki həmin sifarişlərin şəhəri və həqiqi müştərisi müəyyən edilə bilmir. |
| Kənar məbləğ | Yuxarı IQR sərhədini keçən məbləğlər saxlanıldı və gəlirə təsiri hesablandı. | Həddi keçən bütün sətirləri silmək rədd edildi, çünki statistik hədd düzgün yüksək məbləğləri də işarələyə bilər. |
