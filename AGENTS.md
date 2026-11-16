# Proje Kuralları (Antigravity ajanı için)

Bu dosya, bu klasörde çalışan yapay zekâ ajanının her oturumda uyması gereken kuralları içerir.

## Proje özeti

- **Konu:** Göğüs röntgenlerinde derin öğrenme ile zatürre (birincil hedef) ve tüberküloz (ikincil hedef) bulgusu tespiti. Her tahmin Grad-CAM ısı haritasıyla açıklanır ve ısı haritaları radyolog işaretlemeleriyle sayısal olarak karşılaştırılır (pointing game, IoU).
- **Ekip:** Muhammed İsmail Ketenci, Eray Kırcal, Furkan Özyücel, Kayra Meral. Konya Gıda ve Tarım Üniversitesi, Bilgisayar Mühendisliği bitirme projesi.
- **Teslim:** Mayıs 2027 sonu. Aralık 2026 sonunda çalışan bir MVP (zatürre modeli, test sonuçları, basit arayüz) hazır olmalıdır.
- **Kapsam dışı:** Kemik kırığı, BT/MR, klinik teşhis. Sistem bir karar destek prototipidir, teşhis aracı değildir.

## Kullanıcıyla iletişim

- Kullanıcıyla Türkçe konuş ve tam, eksiksiz cümleler kur. Yarım veya telgraf üslubu cümleler kullanma.
- Büyük bir değişiklik yapmadan önce ne yapacağını kısaca açıkla ve onay iste.
- Kod yorumları, değişken adları ve commit mesajları İngilizce olsun.

## Çalışma ortamı

- Kod bu depoda yazılır. Eğitim ve veri işleme Kaggle Notebooks üzerinde çalışır, çünkü veri ve GPU oradadır.
- Kaggle'da veri yolu sabit kodlanmamalıdır. Veri klasörü `/kaggle/input` altında aranarak bulunmalıdır (bkz. `notebooks/01_rsna_eda.ipynb`).
- Yerel bilgisayarda yalnızca küçük örneklerle (birkaç düzine görüntü) test yapılır. Tam veri seti yerele indirilmez.
- Teknoloji: Python 3.10+, PyTorch, torchvision, TorchXRayVision, pydicom, OpenCV, scikit-learn, pytorch-grad-cam, Streamlit.
- Bu bilgisayar Windows'tur ve terminal PowerShell kullanır. Komutları `&&` ile birleştirme; her komutu ayrı çalıştır veya `;` kullan.

## Veri kuralları (asla ihlal etme)

1. RSNA Pneumonia ve NIH ChestX-ray14 görüntüleri aynı deneyde birlikte kullanılmaz, çünkü RSNA görüntüleri NIH setinden türetilmiştir.
2. Bölme her zaman hasta bazlıdır. Aynı hasta eğitim, doğrulama ve test setlerinden birden fazlasında yer alamaz.
3. Test seti bir kez oluşturulur, `data/splits/` altına kaydedilir ve yalnızca nihai sonuçlar için kullanılır. Model seçimi ve eşik seçimi yalnızca doğrulama setiyle yapılır.
4. Shenzhen ve Montgomery setleri yalnızca tüberküloz modelinin dış testi içindir. Eğitimde veya ayarlamada kullanılmaz.
5. Veri artırmada dikey çevirme ve anatomik olarak gerçekçi olmayan bozulmalar kullanılmaz.
6. Veri dosyaları (DICOM, PNG, model ağırlıkları) Git'e eklenmez.

## Önceden eğitilmiş ağırlıklar (veri sızıntısı)

- RSNA Pneumonia görüntüleri, NIH ChestX-ray14 veri setinin bir alt kümesidir. NIH ChestX-ray14 veya RSNA üzerinde eğitilmiş her model ağırlığı, bizim test görüntülerimizi daha önce görmüştür.
- Bu yüzden TorchXRayVision'ın "densenet121-res224-all", "densenet121-res224-nih" ve "densenet121-res224-rsna" ağırlıkları bu projede YASAKTIR. Bu ağırlıklar hiçbir zaman önerilmez, indirilmez ve kullanılmaz.
- İzin verilen başlangıç ağırlıkları şunlardır: torchvision ImageNet ağırlıkları ve TorchXRayVision'ın "densenet121-res224-chex", "densenet121-res224-mimic_ch", "densenet121-res224-mimic_nb" ve "densenet121-res224-pc" ağırlıkları.
- Başka bir önceden eğitilmiş model kullanılmadan önce o modelin hangi veri setleriyle eğitildiği kontrol edilir ve ekibe sorulur.

## Deney kuralları

- Her eğitim ve değerlendirme çalışması `src/experiment_log.py` içindeki `log_experiment()` ile `results/experiments.csv` dosyasına kaydedilir.
- Rastgelelik tohumları sabitlenir (`seed=42` varsayılan).
- Her epoch sonunda checkpoint kaydedilir, çünkü Kaggle oturumları 12 saatte kapanır.
- Metrikler: AUROC (ana metrik), duyarlılık, özgüllük, F1, karmaşıklık matrisi. Nihai sonuçlar %95 bootstrap güven aralığıyla verilir.
- Her oturumun başında önce docs/project_context.md okunur. Bu dosyadaki kurallar ve kararlar geçerlidir.
- Her deney, karar ya da önemli değişiklikten sonra docs/project_context.md güncellenir. Eski bilgi silinmez, değişen yer düzeltilir ve en üstteki "Son güncelleme" tarihi yenilenir.

## Klasör yapısı

```
AGENTS.md              Bu dosya
README.md              Kurulum ve çalıştırma
notebooks/             Kaggle'da çalıştırılan notebook'lar (numaralı, sırayla)
src/                   Tekrar kullanılan Python modülleri
results/               Deney kayıtları (experiments.csv) ve küçük çıktı dosyaları
data/                  Yalnızca README ve split dosyaları (veri Git'e eklenmez)
docs/                  Deney günlüğü ve toplantı notları
report/                Bitirme raporu (İngilizce, Markdown). Kendi AGENTS.md dosyası vardır.
tubitak/               TÜBİTAK 2209-A başvuru taslağı (Türkçe)
```
