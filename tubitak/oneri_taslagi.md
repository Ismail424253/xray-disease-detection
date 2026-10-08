# TÜBİTAK 2209-A Araştırma Önerisi Taslağı

Bu dosya, başvuru sistemindeki (TYBS) bölümlerin taslağıdır. Metin Türkçe yazılır ve en sonda sisteme bölüm bölüm kopyalanır.

**Takvim:** Başvuru 11 Kasım 2026 saat 17:30'da kapanır. Ekibin hedefi 4 Kasım'da sisteme girmek ve danışman onayını kapanıştan önce almaktır.

**Kurallar (ön incelemede eleme sebebi):**
- Metin Türkçe olmalıdır ve şablondaki en az karakter sınırlarına uymalıdır.
- Başlıkta ve metinde hiçbir kurum, firma, ticari ürün veya marka öne çıkarılmamalıdır. Araç ve platform adları yerine genel ifadeler kullanılır ("bulut tabanlı GPU hizmeti" gibi); veri setlerinin adları kaynakçada verilir.
- Kaynakçadaki her kaynağa metinde atıf yapılmalıdır. DOI'si olan kaynaklara DOI eklenmelidir.
- Üretken yapay zekâ kullanımı, TÜBİTAK'ın ÜYZ rehberine göre doğru ve eksiksiz beyan edilmelidir (bkz. `report/ai_usage_log.md`).

**Puanlama:** Bilimsel nitelik %35 · Yöntem %25 · Proje yönetimi %20 · Yaygın etki %20.

---

## Proje Başlığı

TODO: Amacı yansıtan, marka içermeyen, açık bir başlık. Örnek yön: "Göğüs Röntgenlerinde Derin Öğrenme ile Zatürre ve Tüberküloz Bulgusu Tespiti ve Model Kararlarının Açıklanabilirliğinin Nicel Değerlendirilmesi"

## Özet (en az 25, en fazla 450 kelime — en son yazılır)

TODO: Bilimsel nitelik, yöntem, proje yönetimi ve yaygın etki hakkında birer iki cümle.

## 1. Araştırma Önerisinin Bilimsel Niteliği

### 1.1 Konunun Önemi ve Bilimsel Niteliği (en az 350 karakter)

TODO:
- Sorun: Göğüs röntgeni okuma yükü ve bulguların gözden kaçması.
- Literatürdeki eksiklik: Isı haritalarının çoğu çalışmada yalnızca görsel olarak sunulması; modellerin farklı hastanelerin verisinde nadiren test edilmesi.
- Araştırma soruları ve hipotezler.
- Öncelikli alanlarla ilişki: "Yapay zekâ" ve "Tıbbi cihaz teknolojileri" alanlarıyla neden ilişkili olduğu ve bu alanlara katkısı.

### 1.2 Amaç ve Hedefler (en az 350 karakter)

TODO: Ölçülebilir hedefler. Örnek yön: zatürre için ayrılmış test setinde AUROC ≥ 0,85; ısı haritalarının radyolog işaretlemeleriyle örtüşmesinin pointing game ve IoU ile ölçülmesi; tüberküloz modelinin dış veride performans düşüşünün raporlanması.

## 2. Yöntem (en az 350 karakter)

TODO: Veri setleri (genel tarif), hasta bazlı bölme, transfer öğrenme, karşılaştırılacak kayıp fonksiyonları, metrikler (AUROC, duyarlılık, özgüllük, bootstrap güven aralıkları), Grad-CAM değerlendirmesi, dış doğrulama. Varsa ön çalışma: notebook 01'in bulguları. Yöntemler çalışma takvimindeki iş paketleriyle ilişkilendirilmelidir.

## 3. Proje Yönetimi

### 3.1 Çalışma Takvimi

Kurallar: Toplam süre en fazla 12 aydır. Literatür taraması, malzeme alımı ve sonuç raporu ayrı iş adımı olarak yazılmaz. Başarı ölçütü katkılarının toplamı 100 olmalıdır.

| No | İş Paketi | Süre (ay) | Başarı Ölçütü | Projenin Başarısına Katkı (%) |
|---|---|---|---|---|
| 1 | Veri hazırlama ve hasta bazlı bölme | TODO | TODO | TODO |
| 2 | Zatürre modelinin eğitimi ve karşılaştırmalı deneyler | TODO | TODO | TODO |
| 3 | Isı haritalarının nicel değerlendirilmesi | TODO | TODO | TODO |
| 4 | Tüberküloz modeli ve dış doğrulama | TODO | TODO | TODO |
| 5 | Karar destek arayüzünün geliştirilmesi ve testi | TODO | TODO | TODO |
| | | | **Toplam** | **100** |

### 3.2 Risk Yönetimi

| No | Risk | B Planı |
|---|---|---|
| 1 | Model hedef performansa ulaşamaz. | TODO |
| 2 | Bulut GPU süresi yetersiz kalır. | TODO |
| 3 | Isı haritaları ilgisiz bölgelere odaklanır (kısayol öğrenme). | TODO |

### 3.3 Araştırma Olanakları

TODO: Bölümün bilgisayar laboratuvarı, ekip üyelerinin bilgisayarları, ücretsiz bulut GPU hizmeti.

## 4. Araştırma Önerisinin Yaygın Etkisi

TODO: Ölçülebilir çıktılar. Örnek yön: açık kaynak kod deposu, bir ulusal kongre bildirisi, çalışan karar destek prototipi, bitirme raporu.

## 5. Bütçe

Destek üst sınırı 12.000 TL'dir ve başvurudan sonra değiştirilemez. Faturalar yürütücü veya ortaklar adına kesilmelidir. Konferans, yayın ve patent giderleri bütçeye konamaz.

| Kalem | Türü | Gerekçe | Tutar (TL) |
|---|---|---|---|
| TODO | Hizmet alımı / Sarf / Teçhizat | TODO | TODO (gerçek teklif fiyatı) |

## Kaynakça

TODO: `report/references.bib` dosyasındaki kaynaklar TÜBİTAK'ın bibliyografik veri kurallarına göre yazılır.
