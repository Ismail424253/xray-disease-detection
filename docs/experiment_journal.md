# Deney Günlüğü

Her deneyden veya önemli bir karardan sonra en üste yeni bir kayıt ekleyin. İki üç cümle yeterlidir. Bu günlük rapora doğrudan girmez, ama raporda ve jüri sorularında "neden böyle yaptınız?" sorusunun cevabı buradan çıkar.

## Şablon

```
### YYYY-AA-GG · Ad (kim yaptı) · kısa başlık
- Ne denendi: 
- Ayarlar / kod sürümü (git commit): 
- Sonuç (results/ içindeki dosya veya experiments.csv satırı): 
- Ne öğrendik / sonraki adım: 
```

---

### 2026-11-23 · Muhammed · Streamlit arayüzü ve 1. katman girdi kontrolleri
- Ne denendi: Streamlit arayüzünün ilk sürümü (app/streamlit_app.py) ve 1. katman girdi kontrolleri (app/checks.py) eklendi. Kurallar: yan çekim, röntgen dışı modalite, göğüs dışı bölge, renkli, çok küçük, boş, okunamayan ve desteklenmeyen dosyalar reddedilir; 18 yaş altı, PA/AP bilgisi olmayan dosyalar ve PNG/JPEG dosyaları uyarıyla analiz edilir. Kabul testi örneğindeki gerçek test görüntüleriyle elle denendi: d57802e4 (AP, %91,6, şüpheli; dosyadaki yaş 14 olduğu için çocuk uyarısı çıktı), 0cbf3284 (PA, %12,6, zatürreli ama şüpheli değil; PA notu çıktı), 9a88ccc2 (PA, %0,4; ısı haritası boş ve açıklaması çıktı), .txt dosyası (hata mesajı, uygulama çalışmaya devam etti). Kabul testi yeniden çalıştırıldı, yedi kontrolün hepsi PASS.

### 2026-11-23 · Muhammed · Uygulama kabul testi
- Ne denendi: Model dosyası yedeklendi (yerel models/, Google Drive, özel Kaggle veri seti); SHA-256 not defteri 09 ile aynı. Uygulamanın çekirdeği (app/inference.py) ve kabul testi (scripts/acceptance_test.py) eklendi. Not defteri 10 test kümesinden 20 görüntüyü (AP/PA × zatürreli/zatürresiz, beşer, seed 42) paketledi; hiçbir seçim yapılmadı. Kabul testi Windows 11 dizüstünde CPU ile çalıştırıldı ve yedi kontrolün hepsi geçti: 512 × 512 görüntüler eğitimdekiyle piksel piksel aynı, olasılık farkı en çok 0,0018 (sınır 0,005), 20 kararın hepsi aynı, 10 zatürreli görüntüde Grad-CAM tepe noktası not defteri 09 ile aynı piksel, analiz süresi en çok 0,10 s (sınır 10 s), aynı görüntü beş kez aynı sonucu verdi. Bir zatürresiz PA görüntüsünde (olasılık 0,0043) ısı haritası boş; arayüzde açıklama gösterilecek.

### 2026-11-21 · Muhammed · Tek seferlik final test ve test kümesinde Grad-CAM (not defteri 09)
- Ne denendi: Not defteri 09 Kaggle'da bir kez çalıştırıldı; test kümesi tek kullanımla açıldı. Model SHA-256 kaydedildi, doğrulama yeniden üretim farkı 0,00036. Test AUROC 0,869 (0,855–0,883): NFR-01 ve TÜBİTAK İP1 hedefleri tuttu. Eşik 0,2344'te duyarlılık 0,837 (0,803–0,867): NFR-02 tutmadı; eşik test sonrası değiştirilmedi. Aynı eşik AP'de duyarlılık 0,90 / özgüllük 0,48, PA'da 0,58 / 0,89 veriyor. Grad-CAM pointing game 0,686, öncülden fark +0,130 (0,085–0,174); IoU öncülden ayrışmıyor. Sonuçlar ve gereksinim belgesinden sapmalar rapora yazıldı.
- Ayarlar / kod sürümü (git commit): c063a1b (kod ve sonuçlar)
- Sonuç: results/test/metrics.json ve results/experiments.csv içindeki rsna_final_test_384 ve rsna_gradcam_test_384 satırları.
- Ne öğrendik / sonraki adım: NFR-01 ve TÜBİTAK İP1 tuttu, NFR-02 tutmadı. PA'da düşük duyarlılık beklenen bir sonuç: eğitim verisinde PA pozitif oranı düşük ve tek eşik iki farklı çalışma noktası veriyor. Sonraki adım: model dosyasını yedeklemek, NFR-02'yi danışmanla görüşmek, Aralık'ta Streamlit MVP.

### 2026-11-20 · Muhammed · Test öncesi son kontroller: CLAHE, ağırlıklı kayıp, tohumlar
- Ne denendi: Not defteri 08 ile 384 × 384 referans modele göre üç tek değişiklik doğrulama kümesinde denendi: CLAHE, ağırlıklı kayıp (pozitif ağırlık 3,44) ve tohum 43 ile 44. Karar kuralları çalıştırmadan önce commit edildi (61951a7). Test kümesine dokunulmadı.
- Ayarlar / kod sürümü (git commit): 61951a7 (kod), 60649c0 (sonuçlar)
- Sonuç: results/pretest/metrics.json. CLAHE 0,885 (fark −0,003; −0,008 ile +0,001), ağırlıklı kayıp 0,887 (fark −0,000; −0,007 ile +0,006): ikisi de benimsenmedi. Tohumlar 0,888 / 0,883 / 0,884, fark 0,005 < 0,02: B planı gerekmedi. Üç tohum ortalaması 0,893, kural gereği kullanılmadı.
- Ne öğrendik / sonraki adım: Doğrulama başarısı platoda ve şansa çok az bağlı. Final model not defteri 05'in 384 × 384 modeli (tohum 42). Referansın doğrulama sonucu seçim nedeniyle biraz iyimser olabilir; testte 0,88 civarı beklenebilir. Sonraki adım: tek seferlik final test (not defteri 09).

### 2026-11-16 · Muhammed · Grad-CAM ısı haritaları doğrulama kümesinde radyolog kutularıyla karşılaştırıldı
- Ne denendi: Notebook 07 ile 384 × 384 referans modelin Grad-CAM haritaları, doğrulama kümesindeki 934 zatürre görüntüsünde (365 hasta, 1.509 kutu) pointing game, IoU ve kutu içi enerji ile ölçüldü. Rastgele nokta, görüntü merkezi ve eğitim kutularının ortalaması referans olarak kullanıldı. Test kümesine dokunulmadı.
- Ayarlar / kod sürümü (git commit): 0fe4fb7 (kod), c258542 (sonuçlar)
- Sonuç: results/gradcam/metrics.json ve results/experiments.csv içindeki rsna_gradcam_validation_384 satırı. Pointing game 0,703 (rastgele 0,118, ortalama kutu 0,592). IoU 0,299, ortalama kutuyla aynı düzeyde. IoU eşiği 0,3 seçildi ve test için sabitlendi.
- Ne öğrendik / sonraki adım: Haritalar rastgele noktadan ve merkezden çok daha sık kutuya düşüyor, ortalama kutuyu da yaklaşık 0,11 geçiyor; ancak 12 × 12 çözünürlük nedeniyle IoU ortalama kutudan iyi değil. Modelin kaçırdığı vakalarda haritalar da kutuları kaçırıyor. Sonraki adım: CLAHE ve tohum kontrolleri, ardından tek seferlik final test.

### 2026-10-22 · Muhammed · Aşırı öğrenme deneyi: düşük öğrenme hızı, dropout ve güçlü veri artırma
- Ne denendi: Notebook 06 ile 384 × 384 ImageNet başlangıçlı DenseNet-121 modelinin üç varyantı eğitildi; her biri referans koşunun tek bir yönünü değiştirdi: (a) düşük öğrenme hızı (3×10⁻⁵), (b) dropout 0.5 + weight decay 1×10⁻², (c) daha güçlü veri artırma. Referans koşu notebook 05'ten alındı (yeniden eğitilmedi). Üç varyant aynı doğrulama görüntüleri üzerinde eşleştirilmiş hasta bazlı bootstrap ile karşılaştırıldı.
- Ayarlar / kod sürümü (git commit): 8bde212 (kod), edeb4fb (sonuçlar). Kaggle Version 1 başarısız oldu (Kaggle girdi verilerini bağlayamadı); Version 2 kullanıldı.
- Sonuç: results/regularisation/metrics.json ve results/experiments.csv içindeki üç yeni satır (rsna_densenet121_imagenet_384_lower_lr, rsna_densenet121_imagenet_384_regularised, rsna_densenet121_imagenet_384_strong_aug).
- Ne öğrendik / sonraki adım: Üç yöntemden hiçbiri doğrulama AUROC'unu iyileştirmedi. Düşük öğrenme hızı biraz daha kötü sonuç verdi (0.883 vs 0.888). Güçlü veri artırma aşırı öğrenmeyi geciktirdi (en iyi epoch 3'ten 5'e taşındı) ama engellemedi. Doğrulama AUROC'u bir platoya ulaşmış görünüyor. Sonraki adım: 384 × 384 referans modeli ile Grad-CAM ısı haritaları oluşturmak ve radyolog kutularıyla karşılaştırmak.

### 2026-10-19 · Muhammed · Görüntü boyutu deneyi: 224, 384 ve 512 karşılaştırıldı
- Ne denendi: Notebook 05 ile DenseNet-121 (ImageNet başlangıcı) aynı ayarlarla 384 × 384 ve 512 × 512 girdi boyutlarında eğitildi. 224 × 224 sonucu notebook 04'ten alındı (yeniden eğitilmedi). Üç boyut aynı doğrulama görüntüleri üzerinde eşleştirilmiş hasta bazlı bootstrap ile karşılaştırıldı.
- Ayarlar / kod sürümü (git commit): 80b7437 (kod), 8e0eed3 (sonuçlar)
- Sonuç: results/resolution/metrics.json ve results/experiments.csv içindeki iki yeni satır (rsna_densenet121_imagenet_384, rsna_densenet121_imagenet_512).
- Ne öğrendik / sonraki adım: 384 × 384, en yüksek doğrulama AUROC'unu verdi (0.888) ama 224 × 224'e (0.882) karşı fark anlamlılık sınırında (farkın CI alt sınırı 0.000). 512 × 512 daha iyi değildi ve 384'ün yaklaşık 1,8 katı sürdü (42.9 dk vs 24.4 dk). Üç boyut da 3. epoch'tan sonra aşırı öğrenmeye girdi. Sonraki adım: 384 × 384 ile devam etmek; aşırı öğrenmeyi azaltmak (daha düşük öğrenme hızı, daha güçlü düzenlileştirme).

### 2026-10-13 · Muhammed · İlk model: ImageNet ve CheXpert başlangıcı karşılaştırıldı
- Ne denendi: Notebook 04 ile DenseNet-121 modelinde ImageNet ve CheXpert başlangıç ağırlıkları karşılaştırıldı. Test setine dokunulmadan yalnızca eğitim ve doğrulama setleri kullanıldı.
- Ayarlar / kod sürümü (git commit): 4edb108 (kod), 067218f (sonuçlar)
- Sonuç: results/baseline/metrics.json ve results/experiments.csv içindeki iki satır.
- Ne öğrendik / sonraki adım: Doğrulama setinde ImageNet başlangıcı biraz daha iyi sonuç verdi ve erken durdurma sayesinde yarı sürede bitti (tur başına süre iki modelde de benzer). ImageNet koşusu 3. epoch'tan sonra aşırı öğrenmeye (overfitting) girdi; sonuç tek bir tohumdan (seed 42) elde edildi. Sonraki adım: ImageNet başlangıcı ile yola devam etmek; daha yüksek girdi çözünürlüğü ve daha güçlü düzenlileştirme denemek.

### 2026-10-12 · Muhammed · Görüntüler 512 × 512'ye dönüştürüldü
- Ne denendi: Notebook 03 ile 26.684 DICOM görüntüsü pydicom ile okundu, OpenCV INTER_AREA ile 512 × 512'ye küçültüldü ve tek bir uint8 NumPy bellek eşlemeli dosyasına yazıldı. 9.555 radyolog sınırlayıcı kutusu da yeni çözünürlüğe orantılı olarak ölçeklendi.
- Ayarlar / kod sürümü (git commit): 1e260a9 (notebook 03 ve ağırlık kuralı), b663400 (ön işleme sonuçları)
- Sonuç: results/preprocessing/preprocessing_summary.json — 26.684 görüntü, 7,0 GB çıktı, 0 siyah görüntü, 20 görüntüde 0 yeniden dönüşüm uyuşmazlığı.
- Ne öğrendik / sonraki adım: Tüm görüntüler zaten MONOCHROME2 ve uint8'di; ek düzeltme gerekmedi. Sonraki adım: GPU'da ilk temel model eğitimi (ImageNet başlangıç ağırlıkları ile CheXpert ön eğitimli ağırlıkları karşılaştırması).

### 2026-10-11 · Muhammed · Hasta bazlı veri bölmesi
- Ne denendi: Notebook 02 ile RSNA görüntüleri, RSNA'nın yayınladığı eşleme dosyası kullanılarak NIH'deki gerçek hasta numaralarına bağlandı. Veri, StratifiedGroupKFold (20 katman, tohum 42) ile hasta bazında ve etiket × çekim yönüne göre katmanlı olarak eğitim, doğrulama ve test setlerine bölündü.
- Sonuç: 26.684 görüntünün tamamı eşleşti ve 11.452 farklı hastaya ait olduğu görüldü. Görüntülerin %73,4'ü birden fazla görüntüsü olan hastalardan geliyor. Setler: eğitim 18.322, doğrulama 4.164, test 4.198 görüntü. Hiçbir hasta iki sette yer almıyor. Dosyalar: data/splits/rsna_splits.csv ve results/splits/split_summary.json.
- Ne öğrendik / sonraki adım: Rastgele bölme ciddi veri sızıntısına yol açardı. Test setindeki AP oranı (%48,4) eğitim setinden (%44,9) biraz yüksek; metrikler AP ve PA için ayrı raporlanacak. Test seti artık sabit. Sonraki adım: ön işleme ve ilk temel model.

### 2026-10-08 · Muhammed · Proje deposu kuruldu
- Ne denendi: Depo yapısı, ajan kuralları (AGENTS.md), rapor iskeleti ve ilk keşif notebook'u oluşturuldu.
- Sonuç: Notebook 01 Kaggle'da çalıştırıldı. Çıktılar results/eda/ klasöründe. Toplam 26.684 görüntü var ve pozitif oran %22,5. AP çekimlerde pozitif oran %38,3, PA çekimlerde %9,3. Bu fark kısayol öğrenme riski oluşturuyor.
- Sonraki adım: RSNA görüntülerinin NIH hasta kimlikleriyle eşlenip eşlenemeyeceğini araştırmak (hasta bazlı bölme için). Bölme yapılırken çekim yönü (AP/PA) dağılımı korunacak ve metrikler AP ve PA için ayrı raporlanacak.
