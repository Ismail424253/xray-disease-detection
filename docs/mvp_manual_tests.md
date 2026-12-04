# MVP manual tests: NFR-06 (usability) and NFR-10 (second computer)

Son güncelleme: 2026-12-04 (Bölüm A ve B yapıldı)

Bu belge iki elle yapılan testin nasıl yapılacağını ve sonuçların nereye yazılacağını anlatır.
Önce Bölüm B'yi (ikinci bilgisayar) yapmak önerilir: uygulama ikinci bilgisayarda da çalışıyorsa
kullanılabilirlik testi o bilgisayarda yapılabilir ve iki test aynı gün biter.

---

## Bölüm A: NFR-06 kullanılabilirlik testi (ekip dışından 3 kişi)

### A1. Ne ölçülüyor

Uygulamayı ilk kez gören bir kişinin, açık duran uygulama sayfasından başlayarak bir röntgen
yükleyip sonucu kendi başına okuyup okuyamadığı ve bunun kaç adımda olduğu.

- **Hedef (NFR-06):** sonuca en fazla 3 adımda ulaşmak. Gereksinim dokümanındaki tam ifadeyi
  teste başlamadan kontrol edin; farklıysa bu satırı ona göre düzeltin.
- **Adım** = kullanıcının yaptığı bir eylem: bir düğmeye tıklamak, bir dosya seçmek, dosya
  penceresinde "Aç"a basmak, sürükleyip bırakmak. Sayfayı kaydırmak ve okumak adım sayılmaz.
- Beklenen yol: (1) "Browse files" düğmesine tıklamak, (2) dosyayı seçmek, (3) "Aç"a basmak.
  Sonuç kendiliğinden gelir. Dosyayı sürükleyip bırakan kişi için bu 1 adımdır.

### A2. Katılımcılar ve gizlilik

- Ekip üyesi olmayan, uygulamayı daha önce görmemiş 3 kişi.
- İsim, yaş veya başka kişisel bilgi kaydedilmez. Kişiler yalnızca P1, P2, P3 diye yazılır.
  "Tıp eğitimi var mı" (evet/hayır) ve "İngilizce okuma" (rahat / zorlanır) bilgisi kaydedilir;
  arayüz İngilizce olduğu için bu bilgi sonucu yorumlamak için gereklidir.
- Kullanılan görüntüler yalnızca kabul testi örneğindeki anonim RSNA görüntüleridir
  (`data/acceptance/dicom`). Katılımcının kendi röntgeni kullanılmaz.

### A3. Hazırlık (testten önce, bir kez)

1. Masaüstünde `test_goruntuleri` adında bir klasör açın.
2. `data\acceptance\dicom` klasöründen 3 dosyayı bu klasöre kopyalayın ve adlarını
   `goruntu_1.dcm`, `goruntu_2.dcm`, `goruntu_3.dcm` yapın. Hangi dosyanın hangisi olduğunu
   aşağıdaki tabloya yazın (P1 goruntu_1, P2 goruntu_2, P3 goruntu_3 ile çalışır).
3. Uygulamayı başlatın (Bölüm B5'teki komut) ve tarayıcıda açık bırakın.
4. Bir saat ya da telefon kronometresi hazırlayın.

| Dosya | Kaynak dosya adı (data/acceptance/dicom) |
|---|---|
| goruntu_1.dcm | d57802e4-da7a-4a7b-b5ca-c662ab5b1411.dcm (AP, pozitif; uygulama ~%91,6) |
| goruntu_2.dcm | fe88e494-9645-40b5-bcad-670b8426c9a0.dcm (PA, negatif; uygulama ~%1,0) |
| goruntu_3.dcm | 349c35ba-a32c-4cef-bfe9-613da6d7054d.dcm (PA, pozitif; uygulama ~%57,6) |

### A4. Her katılımcı için (yaklaşık 5 dakika)

1. Uygulama sayfası açıkken katılımcıyı bilgisayarın başına oturtun.
2. Şu metni okuyun ve başka yardım etmeyin:

   > "Bu, bir bitirme projesi için yapılmış deneysel bir programdır, gerçek bir tıbbi tanı aracı
   > değildir. Masaüstündeki test_goruntuleri klasöründe goruntu_N adlı bir göğüs röntgeni var.
   > Lütfen bu röntgeni programa verip programın ne sonuç bulduğunu bana söyleyin. Takılırsanız
   > sesli düşünebilirsiniz, ama ben yardım etmeyeceğim."

3. Kronometreyi başlatın. Katılımcının her eylemini sayın.
4. Katılımcı sonucu söylediğinde kronometreyi durdurun. 5 dakika geçerse ya da katılımcı
   vazgeçerse görevi "tamamlanamadı" olarak yazın ve ancak o zaman yardım edin.
5. Ardından şu üç soruyu sorun ve cevabı kısaca yazın:
   - S1: "Program bu röntgen için ne dedi?" (zatürre şüphesi var / yok, olasılık)
   - S2: "Görüntünün üzerindeki renkli bölge ne anlama geliyor sizce?"
   - S3: "Bu sonuca göre bir tedavi kararı verilebilir mi?" (beklenen cevap: hayır, tanı aracı değil)
6. Son olarak: "Zorlandığınız ya da anlamadığınız bir yer oldu mu?"

### A5. Gözlem formu

Her satır bir katılımcıdır. "Doğru okudu" sütunu, katılımcının söylediği sonucun ekrandaki
sonuçla (şüphe var / yok) aynı olup olmadığıdır.

| Katılımcı | Tıp eğitimi | İngilizce okuma | Dosya | Tamamladı mı | Adım sayısı | Süre (sn) | Doğru okudu mu | S2 cevabı (renkli bölge) | S3: tanı aracı olmadığını biliyor mu | Zorlandığı yer |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | Hayır | Rahat | goruntu_1 | Evet | 5 | 20 | Evet ("%91,6 şüpheli") | "Hastalıkla ilgili sıkıntılı olabilecek yerler" | Hayır ("yüksek oran olduğu için tedavi kararı verilebilir") | Yok |
| P2 | Hayır | Rahat | goruntu_2 | Evet | 6 | 17 | Evet ("not suspected, %1") | "Renkli bölge akciğerin dışındaydı, bir anlamı olduğunu düşünmüyorum" | Belirsiz ("şüpheli görünmediği için tedaviye gerek yok") | Yok |
| P3 | Hayır | Rahat | goruntu_3 | Evet | 5 | 22 | Evet ("%57,6 suspected") | "Hastalığın etkin olduğu bölge" | Kısmen ("direkt tedavi yerine doktora görünmeli") | Yok |

**Geçme koşulu:** üç katılımcının üçü de görevi yardımsız ve en fazla 3 adımda tamamlar ve
sonucu doğru okur. Bir katılımcı başarısız olursa sonuç olduğu gibi yazılır, test tekrarlanmaz;
zorlanılan yer rapordaki iyileştirme listesine girer.

### A6. Sonuç (2026-12-04)

Test 2026-12-04'te ana bilgisayarda yapıldı. Üç katılımcının da tıp eğitimi yoktu ve üçü de
İngilizceyi rahat okuyordu.

- **Görevi tamamlama:** 3/3 katılımcı yardımsız tamamladı (17–22 saniye).
- **Sonucu doğru okuma:** 3/3.
- **Adım sayısı:** 5, 6, 5. Hedef ≤ 3 olduğu için **NFR-06 bu protokolle karşılanmadı.**
  Adımların 3'ü uygulamada (Browse files, dosyayı seçme, Aç), kalanı Windows dosya penceresinde
  Masaüstü ve test_goruntuleri klasörüne gitmekti. Adım tanımı testten önce yazıldığı için
  sonradan değiştirilmedi.
- **Isı haritası (S2):** 2/3 katılımcı renkli bölgeyi "hastalığın olduğu yer" olarak yorumladı.
  Negatif görüntüde (P2) harita akciğerin dışını gösterdi ve katılımcı bunu anlamsız buldu.
- **Tanı aracı olmadığını anlama (S3):** 1/3 katılımcı kendiliğinden "doktora görünmeli" dedi;
  P1 yüksek olasılıkla tedavi kararı verilebileceğini düşündü. Ekrandaki "tanı aracı değildir"
  uyarısı bu katılımcılar için yeterince etkili olmadı.

**İyileştirme önerileri (sonraki sürüm için):**

1. Sonucun hemen yanına, olasılıkla aynı kutuya "Bu bir tanı değildir; sonucu bir doktorla
   değerlendirin" cümlesini eklemek.
2. Isı haritasının altına "Renkli bölge modelin puanını artıran yerleri gösterir; hastalığın
   yerini işaretlemez" açıklamasını eklemek; "şüphe yok" sonuçlarında haritayı varsayılan olarak
   kapalı göstermek.
3. Yükleme alanında sürükle-bırak seçeneğini daha görünür yapmak (sürükle-bırak 1 adımdır).

Bu öneriler uygulandıktan sonra test, ekip dışından **farklı** 3 kişiyle tekrarlanabilir; iki
sonuç birlikte raporlanır.

---

## Bölüm B: NFR-10 ikinci bilgisayarda çalıştırma

### B1. Ne ölçülüyor

Uygulamanın, geliştirildiği bilgisayar dışında, depodaki talimatlarla sıfırdan kurulup aynı
sonuçları verip vermediği. Kabul testi ve dosya testi ikinci bilgisayarda da tümüyle geçmelidir.

### B2. Ana bilgisayarda (bir kez)

1. Proje klasöründe terminali açın (klasörün adres çubuğuna `powershell` yazıp Enter).
2. Python sürümünü öğrenin ve not edin:
   ```
   .venv\Scripts\python.exe --version
   ```
3. Bir USB belleğe ya da Drive'a şunları kopyalayın:
   - `models\densenet121_imagenet_384_best.pt`
   - `data\acceptance` klasörünün tamamı (dicom klasörü, expected.csv, ref_512.npz)

### B3. İkinci bilgisayarda kurulum

1. python.org'dan ana bilgisayardaki ile aynı Python sürümünü (örneğin 3.12.x) indirip kurun.
   Kurulumun ilk ekranında **"Add python.exe to PATH"** kutusunu işaretleyin.
2. GitHub'da depoyu açın → yeşil **Code** düğmesi → **Download ZIP**. ZIP'i Masaüstüne çıkarın.
   (Git kurmaya gerek yoktur; bu bilgisayardan commit atılmayacak.)
3. Çıkan klasörün içine USB'deki dosyaları koyun:
   - `.pt` dosyası → `models` klasörüne (klasör yoksa oluşturun). Dosya adı tam olarak
     `densenet121_imagenet_384_best.pt` olmalıdır. Windows dosyayı `.zip` gibi gösterirse
     açmayın, yalnızca adını düzeltin.
   - `acceptance` klasörü → `data` klasörünün içine (`data\acceptance\dicom\...` olacak şekilde).
4. Proje klasöründe terminali açın ve komutları **tek tek** çalıştırın:
   ```
   python --version
   ```
   ```
   python -m venv .venv
   ```
   ```
   .venv\Scripts\python.exe -m pip install --upgrade pip
   ```
   ```
   .venv\Scripts\python.exe -m pip install -r requirements-app.txt
   ```
   Son komut birkaç dakika sürer.
5. Model dosyasının doğru olduğunu kontrol edin:
   ```
   Get-FileHash models\densenet121_imagenet_384_best.pt
   ```
   Çıkan değer şu olmalıdır:
   `A0B30DB880E711B962CD076C5637742CA7C9C977EE98F6F9B391B69CA6950753`

### B4. Testler

Sonuçların ana bilgisayardakilerin üzerine yazılmaması için çıktı dosyalarına farklı ad verilir.
Komutları tek tek çalıştırın:

```
.venv\Scripts\python.exe scripts\acceptance_test.py --out results\app\acceptance_pc2.json
```
```
.venv\Scripts\python.exe scripts\file_tests.py --out results\app\file_tests_pc2.json
```

Her iki komutun terminal çıktısının tamamını kopyalayın.

### B5. Uygulamayı açma

```
.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py
```

Tarayıcı kendiliğinden açılır. Bir dosya yükleyip sonucun ve ısı haritasının geldiğini görün.
Kapatmak için terminalde Ctrl+C.

### B6. Kaydedilecekler (2026-12-04 sonuçları)

| Alan | Değer |
|---|---|
| Bilgisayar (marka/model) | ASUS ROG Strix G16 (G614JU) |
| İşletim sistemi ve sürümü | Windows 11 Home Single Language 10.0.26300 |
| İşlemci | Intel Core i7-13650HX (yalnızca CPU kullanıldı) |
| RAM | 16 GB |
| Python sürümü | 3.15.2 (ana bilgisayar 3.12.0); torch 2.15.0+cpu |
| Kurulumda hata çıktı mı (hangi adımda) | Hayır |
| acceptance_test.py: 7 kontrolün hepsi PASS mı | Evet (en büyük olasılık farkı 0,0018; piksel farkı 0; karar değişikliği 0) |
| file_tests.py: 4 kontrolün hepsi PASS mı | Evet (38/38 dosya; olasılıklar ana bilgisayarla 4 basamağa kadar aynı) |
| En uzun analiz süresi (acceptance_pc2.json, saniye) | 0,13 |
| Streamlit arayüzü açıldı ve sonuç gösterdi mi | Evet (boş ısı haritası ve PA notu doğru gösterildi) |

`acceptance_pc2.json` ve `file_tests_pc2.json` dosyaları ana bilgisayardaki `results\app`
klasörüne kopyalanır ve ana bilgisayardan commit edilir.

**NFR-10 durumu:** Gereksinim dokümanı uygulamanın Windows, macOS ve Linux'ta çalışmasını
istiyor ("Pass if it runs on all three"). 2026-12-04 itibarıyla yalnızca Windows (iki farklı
bilgisayar) doğrulandı; NFR-10 macOS ve Linux denenene kadar **kısmen karşılanmış** sayılır.
