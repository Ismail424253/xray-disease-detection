# Rapor Yazım Kuralları (Antigravity ajanı için)

Bu kurallar yalnızca `report/` klasöründe geçerlidir ve kök klasördeki `AGENTS.md` kurallarına ek olarak uygulanır.

## Dil ve üslup

- Bitirme raporu İngilizce yazılır. Kullanıcıyla yine Türkçe konuşulur.
- Akademik ve resmî bir üslup kullanılır. Yapılmış işler geçmiş zamanla anlatılır ("We trained…", "The model achieved…").
- Abartılı ifadeler kullanılmaz ("revolutionary", "perfect accuracy" gibi). Sınırlılıklar açıkça yazılır.
- Terimler `report/terminology.md` dosyasındaki listeye göre tutarlı kullanılır.

## Sayılar ve sonuçlar

- Rapordaki her sayı `results/` klasöründeki bir dosyadan (örneğin `results/experiments.csv`, `results/eda/eda_summary.json`) alınır. Hangi dosyadan alındığı, sayının yanına HTML yorumu olarak yazılır: `<!-- source: results/eda/eda_summary.json -->`.
- Henüz elde edilmemiş bir sonuç için asla tahmini veya örnek sayı yazılmaz. Bunun yerine `TODO(result): ...` yazılır.
- Bir şekil veya görüntü hakkında açıklama yazmadan önce dosyayı mutlaka aç ve incele. Göremiyorsan tahmin etme, kullanıcıya sor.
- Henüz yapılmamış bir işlemi yapılmış gibi yazma. Planlanan işler gelecek zamanla anlatılır.

## Kaynaklar

- Kaynak uydurulmaz. Yalnızca kullanıcının verdiği veya doğrulanabilen kaynaklar `report/references.bib` dosyasına eklenir. DOI'si olan kaynakların DOI'si yazılır.
- Emin olunmayan bir iddia için `[CITATION NEEDED]` yazılır ve kullanıcıya bildirilir.
- Metin içi atıf biçimi Pandoc biçimindedir: `[@wang2017chestxray]`.

## Akademik dürüstlük

- Ajanın yazdığı her taslak, ekip üyeleri tarafından okunup kendi cümleleriyle düzenlenecek bir taslaktır.
- Ajan bir bölüme taslak yazdığında `report/ai_usage_log.md` dosyasına tarih, bölüm ve ne yaptığını tek satır olarak ekler. Bu kayıt, TÜBİTAK'ın üretken yapay zekâ kullanım beyanı ve bölümün kuralları için gereklidir.
- `ai_usage_log.md` dosyasına kayıt eklerken araç adı olarak işi gerçekten yapan aracı ve modeli yaz, örneğin "Antigravity (Claude Sonnet 4.6)". Dosyadaki eski satırlardaki araç adlarını kopyalama.

## Bölümler ve sırası

Bölümler `report/chapters/` klasöründe numaralı Markdown dosyalarıdır. Her dosyanın başındaki yorum, o bölümün ne zaman yazılacağını söyler. Henüz zamanı gelmemiş bir bölüm, kullanıcı açıkça istemedikçe doldurulmaz.

Word çıktısı için: `python report/build_report.py` (Pandoc gerekir).
