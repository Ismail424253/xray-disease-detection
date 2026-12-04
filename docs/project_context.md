# Proje Bağlamı (project_context.md)

Bu dosya projenin ortak hafızasıdır. Yeni bir yapay zekâ oturumu, yeni bir ekip üyesi ya da danışman, projede neyin neden yapıldığını önce buradan okur.
Her adımın sonunda güncellenir. Ayrıntılı sayılar `results/` altındaki dosyalardadır; bu dosya kararları, kuralları ve açık işleri özetler.

Son güncelleme: 2026-12-04 arayüz değişiklikleri sonrası (önceki: 2026-12-04 NFR-10 ikinci bilgisayar testi sonrası; daha önce: 2026-11-23 Streamlit arayüzü sonrası (Antigravity, Claude Sonnet ile hazırlandı, Muhammed İsmail Ketenci tarafından kontrol edilecek)

---

## 1. Proje

- **Konu:** Göğüs röntgenlerinde derin öğrenme ile zatürre (birincil) ve tüberküloz (ikincil) bulgusu tespiti. Kararlar Grad-CAM ısı haritalarıyla açıklanır ve haritalar radyolog kutularıyla sayısal olarak karşılaştırılır.
- **Ekip:** Muhammed İsmail Ketenci, Eray Kırcal, Furkan Özyücel, Kayra Meral. Danışman: Prof. Dr. Şenol Zafer Erdoğan. Konya Gıda ve Tarım Üniversitesi, Bilgisayar Mühendisliği.
- **Takvim:** Aralık 2026 sonu MVP (zatürre modeli, test sonuçları, basit arayüz). Mayıs 2027 sonu final teslim.
- **Kaynak belge:** Danışmanın "Proje 4 – Röntgen Görüntülerinden Görüntü İşleme ile Hastalık Tespiti" önerisi. Bu belgede ayrıca sınıf dengesizliği (ağırlıklı kayıp / focal loss), kontrast normalizasyonu ve accuracy, recall, specificity, F1 raporlaması geçer.
- **Depo:** GitHub, özel depo `Ismail424253/xray-disease-detection`. Kaggle kullanıcı adı: `muhammedsmailketenci`.

## 2. Çalışma düzeni

1. Not defterlerini Claude (claude.ai) yazar ve göndermeden önce küçük ya da sahte veriyle baştan sona çalıştırır.
2. Ekip not defterini Kaggle'da çalıştırır ve çıktıları Claude'a gönderir.
3. Claude çıktıları kontrol eder, sonra Antigravity'ye yapıştırılacak bir yönerge verir. Yönerge şunları yaptırır: sonuçları `results/` altına koymak, `results/experiments.csv`'ye satır eklemek (`log_experiment()`), `docs/experiment_journal.md` ve `report/ai_usage_log.md`'yi güncellemek, raporun ilgili bölümünü İngilizce yazmak ve bu dosyayı güncellemek.
4. Claude, Antigravity'nin yazdığı metni kontrol eder. Geçmişte yakalanan abartılar: "consistently", "unlikely due to chance", %57 için "about half", dalgalanan kayıp için "validation loss rose", "did not depend on input size".
5. Antigravity'den özet değil, ham terminal çıktısı istenir ("Do not summarise. Paste the raw output").
6. Antigravity commit ederken asla force push yapmaz. Çakışma olursa durur ve sorar.
7. Kullanıcıya açıklamalar Türkçe, tam cümlelerle ve adım adım yapılır.

## 3. Değişmez kurallar

**Veri**
- RSNA ve NIH ChestX-ray14 aynı deneyde kullanılmaz (RSNA, NIH'nin alt kümesidir).
- Bölme hasta bazlıdır. Test kümesi bir kez oluşturuldu (`data/splits/rsna_splits.csv`) ve yalnızca nihai değerlendirmede bir kez kullanılır. Model, eşik ve ayar seçimi yalnızca doğrulama kümesinde yapılır.
- Yasak hazır ağırlıklar: TorchXRayVision `densenet121-res224-all`, `-nih`, `-rsna`. İzinli: torchvision ImageNet, TorchXRayVision `chex`, `mimic_ch`, `mimic_nb`, `pc`.
- Shenzhen ve Montgomery yalnızca tüberküloz dış testi içindir.
- Veri artırmada çevirme (yatay ya da dikey) yoktur.
- Veri dosyaları ve model ağırlıkları Git'e eklenmez.

**Deney**
- Tohum 42. Her çalışma `results/experiments.csv`'ye kaydedilir.
- Ana ölçü AUROC. Ayrıca AUPRC, AP içi ve PA içi AUROC, yalnızca çekim yönüne dayanan referans AUROC.
- Güven aralıkları hasta bazlı bootstrap ile hesaplanır; karşılaştırmalar eşleştirilmiştir. Not defteri 04–06: 1.000 yeniden örnekleme. Not defteri 07 ve sonrası: 2.000 (TÜBİTAK metniyle uyumlu).

**Rapor** (`report/`, İngilizce)
- Her sayının yanında `<!-- source: dosya -->` notu bulunur. Henüz olmayan sonuçlar için `TODO(result)` yazılır.
- Şekil ve tablo numaraları sabit yazılmaz. Başlık, tablo ve şekillerin önünde ve arkasında boş satır olur.
- Şekil açıklamalarında anatomi, sağ/sol ve klinik yorum olmaz. (Röntgende hastanın sağı görüntünün solundadır; ajan bunu 12 Ekim'de karıştırmıştı.)
- Yapılmamış iş geçmiş zamanla yazılmaz.
- Yapay zekâ kullanımı `report/ai_usage_log.md`'ye araç adıyla dürüstçe yazılır.

**Kaggle**
- GPU gerektiren işlerde hızlandırıcı GPU T4 x2.
- Girdiler not defterinde yol sabit kodlanmadan, `/kaggle/input` altında sınırlı derinlikte aranarak bulunur (`find()`; tam `rglob` 13 dakika sürmüştü).
- Çalıştırma, hücreler elle çalıştırılmadan Save Version → Save & Run All (Commit) ile yapılır. (Not defteri 06 Sürüm 1, ERRORED_MOUNTING_DATASET ile düşmüştü.) Ardından etkileşimli oturum güç düğmesiyle kapatılır.
- Çıktılar Output sekmesinden tek tek indirilir; "Download All" kullanılmaz (7 GB'lık dosyayı da indirir). Chrome JSON'u .txt olarak kaydedebilir, uzantı kontrol edilir.

## 4. Veri

- **RSNA Pneumonia Detection Challenge:** 26.684 görüntü; 6.012 "Lung Opacity" (pozitif), 8.851 "Normal", 11.821 "No Lung Opacity / Not Normal". Negatif sınıf zatürre dışı anormallikleri de içerir.
- Pozitif oranı %22,5; AP'de %38,3, PA'da %9,3 (kısayol riski).
- Gereksinim belgesi (Requirements_Report_EN.pdf): zatürre için NFR-01 ve NFR-02 hedefleri, tüberküloz için iç testte AUROC ≥ 0,90 (NFR-03), analiz süresi ≤ 10 sn (NFR-05).
- `patientId` aslında görüntü kimliğidir. RSNA eşleme dosyası (30.000 kayıt) ile her görüntü NIH hasta numarasına bağlandı (%100 eşleşme): 11.452 hasta; 4.355 hastanın birden fazla görüntüsü var (19.587 görüntü, %73,4); bir hastada en çok 65 görüntü.
- **Bölme (not defteri 02):** StratifiedGroupKFold, 20 kat, grup = NIH hastası, katman = etiket × çekim yönü. Katlar 0–2 test, 3–5 doğrulama, 6–19 eğitim.

| Küme | Görüntü | Hasta | Pozitif | AP payı | AP pozitif | PA pozitif |
|---|---|---|---|---|---|---|
| Eğitim | 18.322 | 7.979 | %22,5 | %44,9 | %38,7 | %9,3 |
| Doğrulama | 4.164 | 1.743 | %22,4 | %46,1 | %37,2 | %9,8 |
| Test | 4.198 | 1.730 | %22,7 | %48,4 | %37,8 | %8,5 |

- **Ön işleme (not defteri 03):** Bütün görüntüler 1024 × 1024, MONOCHROME2, uint8. Kırpma ve dolgu olmadan INTER_AREA ile 512 × 512'ye küçültüldü; tek dosya `images_512.npy` (7,0 GB), satırlar `index.csv` sırasında (patientId'ye göre sıralı). 9.555 kutu her görüntünün kendi boyutuna göre ölçeklenip `boxes_512.csv`'ye yazıldı. Kontroller: 0 siyah görüntü, 20 rastgele görüntüde 0 uyuşmazlık.
- AP görüntülerde "PORTABLE" yazısı ve yön işaretleri görülüyor; ısı haritalarında kısayol olarak kontrol edilecek.

## 5. Not defterleri

| No | Dosya | Ne yapar | Kaggle girdileri | Çıktı → depo |
|---|---|---|---|---|
| 01 | `01_rsna_eda.ipynb` | Keşif analizi | RSNA yarışma verisi | `results/eda/` |
| 02 | `02_rsna_patient_split.ipynb` | Hasta bazlı bölme (internet açık) | RSNA verisi + eşleme dosyası | `data/splits/rsna_splits.csv`, `results/splits/` |
| 03 | `03_rsna_preprocess_512.ipynb` | 512 × 512'ye dönüştürme | RSNA verisi | `results/preprocessing/` (npy Kaggle'da kalır) |
| 04 | `04_rsna_baseline_densenet121.ipynb` | ImageNet ve CheXpert başlangıcı, 224 | 03 çıktısı, `rsna-patient-splits` | `results/baseline/` |
| 05 | `05_rsna_resolution_imagenet.ipynb` | 384 ve 512 girdi boyutu | 03, splits, 04 çıktısı | `results/resolution/` |
| 06 | `06_rsna_regularisation_384.ipynb` | Aşırı öğrenmeye karşı üç deneme | 03, splits, 05 çıktısı | `results/regularisation/` |
| 07 | `07_rsna_gradcam_validation.ipynb` | Grad-CAM, pointing game, IoU (doğrulama) | 03, splits, 05 çıktısı | `results/gradcam/` |
| 08 | `08_rsna_pretest_checks_384.ipynb` | CLAHE, ağırlıklı kayıp, tohum 43 ve 44 (doğrulama) | 03, splits, 05 çıktısı | `results/pretest/` |
| 09 | `09_rsna_final_test.ipynb` | Final test (test kümesinin tek kullanımı) ve test kümesinde Grad-CAM | 03, splits, 05 çıktısı | `results/test/` (bekleniyor) |
| 10 | `10_app_acceptance_sample.ipynb` | Test kümesinden 20 örnek paketleme (CPU) | RSNA yarışma verisi, 03 çıktısı, 09 çıktısı | `acceptance_sample.zip` (`data/acceptance/` altına açılır, Git'e eklenmez) |

Model ağırlıkları Kaggle'da kalır; referans model 05'in çıktısındaki `models/densenet121_imagenet_384_best.pt`.
- Uygulama ve test dosyaları: `app/inference.py`, `app/checks.py`, `app/streamlit_app.py`, `.streamlit/config.toml`, `scripts/acceptance_test.py`, `requirements-app.txt`.

## 6. Model geliştirme sonuçları (tümü doğrulama kümesi)

Ortak ayarlar: DenseNet-121 + ReLU + ortalama havuzlama + tek çıkışlı doğrusal katman; ağırlıksız BCE; AdamW, öğrenme oranı 1e-4, weight decay 1e-5; etkin yığın 64; en çok 12 epoch, sabır 3; OneCycle (%10 ısınma, kosinüs); karışık hassasiyet; veri artırma ±10° döndürme, 0,9–1,1 ölçek, %5 kaydırma, ±0,05 parlaklık, 0,9–1,1 kontrast, çevirme yok.

| Deney | AUROC (%95 GA) | AP / PA | Not |
|---|---|---|---|
| 04 ImageNet 224 | 0,882 (0,867–0,896) | 0,833 / 0,871 | En iyi epoch 3, 8,3 dk |
| 04 CheXpert 224 | 0,873 (0,857–0,886) | 0,833 / 0,844 | Fark −0,009 (−0,018 ile −0,001) |
| 05 ImageNet 384 | **0,888 (0,873–0,901)** | 0,844 / 0,872 | Mikro-yığın 32 × 2; 24,4 dk; **referans model** |
| 05 ImageNet 512 | 0,885 (0,872–0,898) | 0,839 / 0,877 | Mikro-yığın 16 × 4; 42,9 dk |
| 06 Düşük öğrenme oranı (3e-5) | 0,883 | 0,840 / 0,870 | Referansa göre −0,004 (−0,009 ile −0,001) |
| 06 Dropout 0,5 + wd 1e-2 | 0,889 | 0,842 / 0,877 | +0,001 (−0,003 ile +0,005) |
| 06 Güçlü veri artırma | 0,889 (0,875–0,902) | 0,835 / 0,885 | +0,001 (−0,006 ile +0,009); aşırı öğrenmeyi geciktirdi |

- Yalnızca çekim yönüne dayanan referans: 0,695 (0,673–0,714).
- Yedi model 0,873–0,889 aralığında; doğrulama AUROC'u platoya ulaştı. En basit ayar olan 384 ImageNet modeli seçildi.
- Katmanlı AUROC (AP ve PA AUROC'unun görüntü sayısına göre ağırlıklı ortalaması), referans model için doğrulamada yaklaşık 0,859 (güven aralığı hesaplanmadı; rapora yazılmadı).

## 6b. Grad-CAM sonuçları (doğrulama)

- Pointing game 0,703 (0,658–0,741), rastgele nokta 0,118, merkez 0,107, ortalama kutu 0,592.
- IoU (t = 0,3) 0,299, ortalama kutu 0,298.
- Kutu içi enerji 0,390.
- AP pointing 0,746, PA 0,566.
- Model kaçırdığı vakalarda 0,171.
- IoU eşiği 0,3 test için sabitlendi.
- Not: 934 haritanın 45'inde en sıcak nokta görüntünün dış kenar şeridinde; bu sadece bir ipucu, akciğer maskesiyle test aşamasında ölçülecek, raporda kullanılmayacak.

## 6c. Not defteri 08 sonuçları (doğrulama)

- CLAHE 0,885 (fark −0,003; −0,008 ile +0,001) benimsenmedi.
- Ağırlıklı kayıp 0,887 (fark −0,000; −0,007 ile +0,006) benimsenmedi.
- Tohumlar 0,888 / 0,883 / 0,884, fark 0,005, B planı yok.
- Üç tohum ortalaması 0,893 (+0,005; +0,001 ile +0,009) kural gereği kullanılmadı, bilgi amaçlı.
- Katmanlı AUROC referans 0,859 (0,842–0,876).
- FİNAL MODEL: not defteri 05, 384 × 384, ImageNet, tohum 42.

## 6d. Final test (nb09)

- Model SHA-256: a0b30db880e711b962cd076c5637742ca7c9c977ee98f6f9b391b69ca6950753.
- Doğrulama yeniden üretim farkı: 0,00036.
- Test AUROC 0,869 (0,855–0,883); AUPRC 0,665.
- Duyarlılık 0,837 (0,803–0,867); özgüllük 0,731.
- AP AUROC 0,810; AP duyarlılık 0,900; AP özgüllük 0,482.
- PA AUROC 0,848; PA duyarlılık 0,578; PA özgüllük 0,890.
- Katmanlı AUROC 0,829; yalnızca çekim yönü referansından fark +0,161.
- Karmaşıklık matrisi: TP 798, FN 155, TN 2373, FP 872.
- **NFR-01 karşılandı.** NFR-02 karşılanmadı (duyarlılık 0,837 < 0,85). **TÜBİTAK İP1 karşılandı.**
- Grad-CAM pointing game 0,686; öncül 0,556; fark +0,130 (0,085–0,174).
- IoU 0,292 vs öncül 0,284; PA fark +0,043 (−0,057 ile +0,136); kaçırılan vakalarda fark −0,129.
- Model yedeği (2026-11-23): `densenet121_imagenet_384_best.pt` yerelde `models/` klasöründe (git tarafından yok sayılıyor, `.gitignore` 6. satır `*.pt`), Google Drive'da `xray-project/models/` ve Kaggle'da özel veri seti `pneumonia-densenet121-384-final`. Yerel dosyanın SHA-256 değeri not defteri 09'un kaydettiği değerle aynı. Not: Kaggle çıktıdan indirirken dosya `.zip` uzantısıyla iniyor; açılmamalı, uzantısı `.pt` yapılmalı.

## 6e. Uygulama kabul testi (2026-11-23)

- Yedi kontrolün hepsi geçti (PASS: FR-03, FR-04, FR-06, FR-07 iki kontrol, NFR-05, NFR-08).
- En büyük olasılık farkı 0,0018; piksel farkı 0; kararlar 20/20 aynı.
- 10 zatürreli görüntüde Grad-CAM tepe noktası mesafesi 0 px.
- Süreler: medyan 0,06 sn, en çok 0,10 sn; model yükleme 0,16 sn.
- Makine: Windows 11, Python 3.12.0, torch 2.15.0+cpu, 16 iş parçacığı.
- Bir boş ısı haritası (PA, zatürresiz, olasılık 0,0043); arayüzde açıklama gösterilecek.

## 6f. Streamlit arayüzü (MVP, 2026-11-23)

- Çalıştırma komutu: `.venv\Scripts\python -m streamlit run app\streamlit_app.py`
- Kapsanan gereksinimler: FR-01, FR-02, FR-03, FR-04, FR-06, FR-07, FR-08, FR-09, NFR-05, NFR-08, NFR-09 (bellekte, dosya yazılmaz).
- 1. katman kuralları: yan çekim, röntgen dışı modalite, göğüs dışı bölge, renkli, çok küçük, boş, okunamayan ve desteklenmeyen dosyalar reddedilir; 18 yaş altı, PA/AP bilgisi olmayan dosyalar ve PNG/JPEG dosyaları uyarıyla analiz edilir.
- Elle deneme (kabul testi örneğindeki gerçek test görüntüleri):
  - d57802e4 (AP, %91,6, şüpheli; dosyadaki yaş 14 olduğu için çocuk uyarısı çıktı).
  - 0cbf3284 (PA, %12,6, zatürreli ama şüpheli değil; PA notu çıktı).
  - 9a88ccc2 (PA, %0,4; ısı haritası boş ve açıklaması çıktı).
  - .txt dosyası (hata mesajı, uygulama çalışmaya devam etti).
- RSNA'da 18 yaşın altında bazı hastalar bulunuyor.

## 6g. MVP file tests (FR-01, FR-02, NFR-09)

- `scripts/file_tests.py` builds 38 test files in memory from one acceptance DICOM, runs them through the app steps and writes `results/app/file_tests.json`.
- Check results exactly as printed:
  - PASS  FR-01 accepted formats analysed (incl. warnings)
  - PASS  FR-02 bad files rejected with a message
  - PASS  no crash on any file
  - PASS  NFR-09 no file written
- results/app/file_tests.json was regenerated on 2026-12-04 after the modality message in app/checks.py was changed to list DR (commit 8e75fb1); results/app/file_tests_pc2.json keeps the message of the day it was run.

## 6h. NFR-10 second computer test

Date: 2026-12-04. The repository was downloaded as a ZIP from GitHub onto a second laptop and installed from scratch with requirements-app.txt (no files copied except the model and data/acceptance).

| Item | Main computer | Second computer |
|---|---|---|
| Computer | Game Garaj Slayer X7T-5060, 32 GB RAM | ASUS ROG Strix G16 (G614JU), 16 GB RAM |
| OS | Windows 11 Pro 10.0.26200 | Windows 11 Home Single Language 10.0.26300 |
| CPU | Intel Core i7-14650HX (CPU only, no GPU used) | Intel Core i7-13650HX (CPU only, no GPU used) |
| Python | 3.12.0 | 3.15.2 |
| torch | 2.15.0+cpu | 2.15.0+cpu |

Both laptops have a dedicated GPU; the CPU build of PyTorch was used on both, so no GPU was involved.

Results on the second computer: model SHA-256 verified; acceptance test 7/7 checks passed (max probability difference to notebook 09 = 0.0018, max pixel difference 0, 0 decision changes, peak distance 0 px, max analysis time 0.13 s); file test 38/38 files and 4/4 checks passed, probabilities identical to the main computer to 4 decimals; Streamlit interface opened and analysed a DICOM file (empty-heatmap and PA notes shown correctly).

Second Windows computer: all tests passed. macOS ve Linux henüz test edilmedi; NFR-10 kısmen karşılandı. The requirements report defines NFR-10 as "runs on Windows, macOS and Linux; pass if it runs on all three".

## 6i. NFR-06 usability test

Date: 2026-12-04. 3 people outside the team, none with medical training, all comfortable reading English. All 3 completed the task without help in 17–22 s and read the result correctly. Steps: 5, 6, 5 against a target of ≤ 3, so NFR-06 is NOT met under the counting rule written before the test (3 steps inside the app, the rest in the Windows file dialog). The image given to P1 (goruntu_1, d57802e4…) belongs to a 14-year-old patient; the application showed its under-18 warning. An adult image will be used in the repeated test.

Findings: 2/3 read the heatmap as "where the disease is"; only 1/3 said on their own that a doctor is needed, and one thought a treatment decision could be made from a high probability. Details and three improvement proposals: docs/mvp_manual_tests.md, sections A5–A6.

## 6j. Interface changes after the NFR-06 test

- The sentence "This is not a diagnosis. Only a doctor can evaluate the image; do not base any treatment decision on this result." is now inside the result box.
- A visible explanation under the heatmap says the coloured areas show what raised the score, do not mark where a disease is and can fall outside the lungs, with an extra sentence for 'not suspected' results.
- The page text and upload label mention drag and drop.
- The heatmap is still shown for every prediction (NFR-07).
- Acceptance and file tests re-run after the change, results as printed:
  - acceptance_test.py: PASS FR-03_preprocessing_matches_training, FR-04_probabilities_match, FR-06_decisions_match, FR-07_heatmap_for_every_image, FR-07_peak_matches_nb09, NFR-05_every_analysis_within_10s, NFR-08_repeat_runs_identical (7/7); max |prob diff| 0.00179, max pixel diff 0, seconds median 0.06, max 0.10.
  - file_tests.py: PASS FR-01 accepted formats analysed (incl. warnings); PASS FR-02 bad files rejected with a message; PASS no crash on any file; PASS NFR-09 no file written (4/4).
  - Only timing values differed in results/app/acceptance.json and file_tests.json, so they were restored and not committed.

## 7. TÜBİTAK 2209-A (2026, 1. dönem)

- Başvuru 6 Kasım'da gönderildi, danışman onayladı. Kurum e-imzası 16–23 Kasım (takip edilecek). Sonuçlar e-BİDEB'de, tahminen Nisan–Mayıs 2027. Proje süresi sonuçların ilanından itibaren 12 ay.
- Başlık: "Göğüs Röntgenlerinde Derin Öğrenme ile Zatürre Bulgusu Tespiti ve Model Kararlarının Açıklanabilirliğinin Nicel Değerlendirilmesi". Bütçe 12.000 TL hizmet alımı (6.000 dil modeli API kredisi + 6.000 bulut GPU; TCMB 5 Kasım kuru 50,0489).
- **Metinde verilen ve projeyi bağlayan sözler:**
  - İP1 (1–2. ay): referans model en az 3 tohumla yeniden eğitilir; eşik doğrulamada seçilir; test bir kez; hedef test AUROC ≥ 0,85; AP ve PA AUROC'unun güven aralığı alt sınırı > 0,5; katmanlı AUROC ve çekim yönü referansı raporlanır. B planı: tohumlar arası fark > 0,02 ise üç tohum ortalaması; yalnızca doğrulamada akciğere kırpma ve daha büyük mimari denenir.
  - İP2 (3–5. ay): bütün kutulu test görüntülerinde pointing game (birden çok kutuda herhangi birine düşmesi isabet) ve IoU (eşik doğrulamada seçilip sabitlenir); rastgele referans (kutu alanı oranı) ve merkez referansı; AP/PA ve doğru/yanlış tahmin ayrımı; haritaların akciğer dışına (cihaz yazıları) düşme sıklığı.
  - İP3 (6–7. ay): TBX11K; eğitim+doğrulama birleştirilip görüntü düzeyinde yeniden bölünür; yakın kopyalar algısal özetle aynı kümeye; Montgomery (138, 58 TB) ve Shenzhen (662, 336 TB) dış test; dış setlerle çakışanlar eğitimden çıkarılır.
  - İP4 (8–9. ay): test kümesinden 150 pozitif + 150 negatif (çekim yönü oranı korunur); en az 3 genel amaçlı model, her görüntü 3 kez; olasılık 0–100, varlık, konum; Fleiss kappa; Bonferroni (%98,3 GA); ret ve biçim dışı yanıt oranı raporlanır.
  - İP5 (10–12. ay): web tabanlı uygulama.
  - Bootstrap 2.000 yeniden örnekleme.
- Danışmana sorulacak: proje sürerken mezun olmanın desteğe etkisi; etik kurul muafiyet belgesi.

## 8. Uygulama planı (İP5 ve MVP)

- Streamlit, tarayıcıda açılan tek sayfa. DICOM, PNG ve JPG kabul eder.
- Bizim modelin olasılığı ve ısı haritası 10 saniyenin altında gösterilir.
- Kullanıcı isterse listeden bir dil modeli seçer; görüntü gönderilmeden önce onay penceresi çıkar.
- Görüntüler ve sonuçlar kaydedilmez; veritabanı yoktur.
- Uyarı: araştırma amaçlıdır, teşhis yerine geçmez; yalnızca önden çekilmiş yetişkin göğüs röntgenleri desteklenir.
- Sunumda raporlu gerçek bir hasta görüntüsü kullanılacak: yazılı izin, görüntü üzerindeki ve DICOM içindeki kimlik bilgilerinin silinmesi (bunun için küçük bir anonimleştirme betiği yazılacak); izin kapsamında değilse dil modellerine gönderilmez.

## 8b. Not defteri 08 karar kuralları (sonuçlar görülmeden önce yazıldı, 2026-11-16)

- CLAHE ya da ağırlıklı kayıp, ancak referansa göre eşleştirilmiş AUROC farkının %95 güven aralığının alt sınırı 0'ın üzerindeyse benimsenir. Değilse referans model kalır.
- Üç tohumun (42, 43, 44) doğrulama AUROC'ları arasındaki fark 0,02'den büyükse TÜBİTAK B planı uygulanır: test kümesinde üç tohumun ortalama olasılığı kullanılır.
- Hiçbir değişiklik benimsenmez ve tohum farkı 0,02 ya da daha küçükse, final testteki model not defteri 05'in 384 × 384 modelidir (tohum 42).
- Bir değişiklik benimsenirse, o ayarla tohum kontrolü yeni bir not defteriyle tekrarlanır.
- Bu kurallar sonuçlar görüldükten sonra değiştirilmez.

## 8c. Final test için sabitlenenler (test açılmadan önce yazıldı, 2026-11-21) — TEST KÜMESİ 2026-11-21'DE BİR KEZ KULLANILDI; BU KÜME ARTIK HİÇBİR SEÇİM İÇİN KULLANILMAMALIDIR

- Model: not defteri 05, densenet121_imagenet_384_best.pt (384 × 384, ImageNet, tohum 42). SHA-256 değeri not defteri 09'un metrics.json dosyasına yazılır; uygulama aynı dosyayı kullanır.
- Karar eşiği: doğrulama kümesinde Youden eşiği, 0,2344 (doğrulamada duyarlılık 0,881, özgüllük 0,741).
- Grad-CAM IoU eşiği: 0,3 (not defteri 07).
- Gereksinim belgesi hedefleri: NFR-01 test AUROC ≥ 0,85; NFR-02 seçilen eşikte duyarlılık ≥ 0,85, özgüllük de raporlanır; NFR-04 her ölçü %95 güven aralığıyla (2.000 bootstrap); NFR-12 tekrar çalıştırmada ±0,02 AUROC (not defteri 08'de tohum farkı 0,005 ile karşılandı).
- TÜBİTAK İP1 ölçütleri: test AUROC ≥ 0,85; AP ve PA içinde AUROC güven aralığının alt sınırı > 0,5; yalnızca çekim yönüne dayanan referansla fark, güven aralığının alt sınırı > 0.
- Hedef, nokta tahmini hedefi karşılıyorsa "karşılandı" sayılır; güven aralığının alt sınırının da karşılayıp karşılamadığı ayrıca raporlanır.
- Test sonucuna göre model, eşikler ve ön işleme değiştirilmez. Teknik bir hata nedeniyle yeniden çalıştırma gerekirse her şey aynı kalır ve neden günlüğe yazılır.

## 9. Sıradaki adımlar

1. ~~0fe4fb7 commit'inin push edildiğinin doğrulanması.~~ Tamamlandı.
2. ~~Not defteri 07'nin Kaggle'da çalıştırılması ve çıktılarının kontrolü; seçilen IoU eşiğinin (T_STAR) test için sabitlenmesi.~~ Tamamlandı (results/gradcam/).
3. ~~CLAHE ve ağırlıklı kayıp kararı (bkz. açık işler), tohum kontrolleri (en az 3 tohum). → not defteri 08~~ Tamamlandı: CLAHE ve ağırlıklı kayıp benimsenmedi, tohum farkı 0,005.
4. ~~Tek seferlik final test: AUROC, duyarlılık, özgüllük, F1, karmaşıklık matrisi, AP/PA, katmanlı AUROC, güven aralıkları.~~ Tamamlandı (results/test/).
4a. ~~Not defteri 09 (final test).~~ Tamamlandı.
5. ~~Test kümesinde Grad-CAM (sabit eşikle).~~ Tamamlandı (results/test/).
6. ~~Model dosyasını yedekle: Google Drive ve özel Kaggle veri kümesi olarak (SHA-256 a0b30db880e711b962cd076c5637742ca7c9c977ee98f6f9b391b69ca6950753).~~ Tamamlandı.
7. MVP testleri: FR-01 (bir PNG, bir JPEG, bir DICOM), FR-02 (metin, bozuk resim, desteklenmeyen format), NFR-06 (ekip dışından üç kişi, en çok üç adım), NFR-09 (oturum sonrası klasör kontrolü), NFR-10 (başka dizüstü: Windows'ta yapıldı, bkz. 6h; macOS ve Linux henüz test edilmedi; NFR-10 kısmen karşılandı). NFR-06 (ekip dışından üç kişiyle kullanılabilirlik testi): yapıldı, karşılanmadı (bkz. 6i); iyileştirmelerden sonra yeni 3 kişiyle tekrar planlanıyor; yöntemi docs/mvp_manual_tests.md, bölüm A'da. Sonra rapora uygulama bölümü.
8. İkinci Windows dizüstü: 2026-12-04'te yapıldı (bölüm 6h). macOS ve Linux henüz test edilmedi; NFR-10 kısmen karşılandı.
9. NFR-02'yi danışmanla görüşmek: duyarlılık 0,837, hedef 0,85; eşik test sonrası değiştirilmedi.
10. Çekim yönüne göre ayrı eşikler ancak başka bir değerlendirme veri kümesiyle denenebilir; mevcut test kümesi artık kullanılamaz.
11. Tüberküloz (TBX11K, dış test), dil modeli karşılaştırması.

## 10. Açık işler ve bekleyen kararlar

- ~~**CLAHE deneyi:** Raporda `TODO(result): CLAHE experiment` duruyor, deney yapılmadı. Final testten önce ya yapılacak ya da TODO kaldırılıp gerekçe yazılacak.~~ Kapatıldı: not defteri 08 ile doğrulamada denendi, AUROC farkı −0,003 (−0,008 ile +0,001), benimsenmedi; rapordaki TODO kaldırıldı.
- ~~**Sınıf dengesizliği:** Ağırlıksız BCE kullanıldı. AUROC sınıf oranından etkilenmediği için savunulabilir; raporda bir cümleyle gerekçelendirilecek ya da ağırlıklı kayıp doğrulamada denenecek.~~ Kapatıldı: not defteri 08 ile ağırlıklı kayıp (pozitif ağırlık 3,44) doğrulamada denendi, AUROC farkı −0,000 (−0,007 ile +0,006), benimsenmedi.
- **ai_usage_log:** 2026-09-30 ve 2026-10-08 satırlarında gözden geçiren alanı "TODO".
- **Akciğer dışı odak ölçümü:** Not defteri 07'de yok; test aşamasında eklenecek.
- **TÜBİTAK:** e-imza takibi; etik kurul muafiyetine önceden danışılması; fatura için TTO ile görüşme.
- **Hata analizi:** 05_explainability TODO (typical false positives/negatives) left for the error-analysis step; descriptive only, no new choices from the test split.
- **NFR-02:** Önceden kaydedilen eşikte tutmadı (0,837; GA 0,803–0,867). Danışmana sorulacak: AP ve PA için doğrulamada ayrı eşik seçilip dış bir veri setinde mi ölçülsün, yoksa RSNA testinde açıkça etiketlenmiş ek analiz olarak mı raporlansın. Test kümesi bu amaçla yeniden kullanılmayacak.
- **TÜBİTAK İP2 akciğer dışı odak sözü:** Not defteri 09 yalnızca dış %10 kenar bandını ölçtü (953 görüntüde 67). Akciğer maskesiyle ölçüm Ocak–Şubat'ta hata analiziyle birlikte yapılacak; yalnızca betimleme.
- **Girdi uygunluk kontrolü:** 1. katman (DICOM etiketleri ve basit kontroller) Aralık MVP'de. 2. katman (modelin özelliklerine dayalı uzaklık kontrolü) Ocak'ta. 3. katman (ayrı eğitilmiş uygunluk modeli; isteğe bağlı olarak AP/PA tahmini) için karar Ocak sonunda danışmanla; yapılırsa Mart başında eğitilir ve eğitimde görmediği uygunsuz türlerde sınanır.
- **Dil modeli özelliği ve İP4:** Uygulamadaki dil modeli seçeneği Ocak'ta, MVP çekirdeğinden sonra; soru kalıbı İP4 ile aynı (var/yok, 0–100 olasılık, konum). Danışmana sorulacak: İP4 karşılaştırması bitirme projesinde mi (2.700 istek) yoksa TÜBİTAK sürecinde mi yapılsın; RSNA kullanım koşulları görüntülerin üçüncü taraf API'lere gönderilmesine izin veriyor mu.

## 11. Commit geçmişi (önemli olanlar)

dcd93bb başlangıç yapısı (8 Ekim) · 1e260a9 not defteri 03 ve ağırlık kuralı · b663400 ön işleme sonuçları · 1a3eaab Preprocessing bölümü · 4edb108 not defteri 04 · 067218f 04 sonuçları · 80b7437 / 8e0eed3 not defteri 05 ve sonuçları · 8bde212 / edeb4fb not defteri 06 ve sonuçları · 0fe4fb7 not defteri 07, yapay zekâ kaydı, 06 şekil açıklaması · 16f856b not defteri 06 rapor ve günlük · c258542 Grad-CAM sonuçları, rapor bölümleri, günlük · 2c8361c Grad-CAM metin düzeltmeleri · 61951a7 not defteri 08 ve karar kuralları · 60649c0 not defteri 08 sonuçları, rapor bölümleri, günlük · c0b543d ön-test metin düzeltmesi · c063a1b not defteri 09 (final test ve test Grad-CAM) · 4e27ecb final test sonuçları, rapor bölümleri, günlük · c5fb9cb yöntemler bölümünde eşik paragrafı · 3829335 model yedeği ve açık kararlar · 1c15f53 uygulama çekirdeği ve kabul testi · b251db1 Streamlit arayüzü ve 1. katman girdi kontrolleri.

## 12. Bu dosyada henüz eksik olanlar

İlk proje analizi, 30 Eylül gereksinim belgesi, not defteri 01 ve 02'nin ayrıntıları, 13–29 Ekim arasındaki konuşmalar ve 3–6 Kasım arasındaki danışman görüşmesi henüz bu dosyaya işlenmedi. Bu dönemlerin yazışmaları gelince güncellenecek.
