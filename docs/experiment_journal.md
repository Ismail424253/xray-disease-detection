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

### 2026-10-08 · Muhammed · Proje deposu kuruldu
- Ne denendi: Depo yapısı, ajan kuralları (AGENTS.md), rapor iskeleti ve ilk keşif notebook'u oluşturuldu.
- Sonuç: Notebook 01 Kaggle'da çalıştırıldı. Çıktılar results/eda/ klasöründe. Toplam 26.684 görüntü var ve pozitif oran %22,5. AP çekimlerde pozitif oran %38,3, PA çekimlerde %9,3. Bu fark kısayol öğrenme riski oluşturuyor.
- Sonraki adım: RSNA görüntülerinin NIH hasta kimlikleriyle eşlenip eşlenemeyeceğini araştırmak (hasta bazlı bölme için). Bölme yapılırken çekim yönü (AP/PA) dağılımı korunacak ve metrikler AP ve PA için ayrı raporlanacak.
