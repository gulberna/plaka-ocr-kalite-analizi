# Plaka Okuma (OCR) Sistemleri Kalite Analiz Raporu (Demo)

**Veri Kaynağı:** `sample_results.csv` (35 satırlık sentetik demo veri seti).  
**Not:** Bu rapordaki bulgular gerçek model çıktısı değil, sistem doğrulama amacıyla üretilmiş sentetik demo ölçümleridir.

## 1. Genel Performans Özeti
- **Toplam İncelenen Örnek:** 35
- **Tam Plaka Eşleşmesi (Exact-Match Accuracy):** %54.29
- **Ortalama Normalleştirilmiş Karakter Hatası:** 0.1332
- **Ortalama Çıkarım Süresi (Inference Time):** 57.05 ms

## 2. Çekim Koşullarına Göre Kırılım
- **Gündüz (`day`):** %83.33 tam eşleşme, ort. karakter hatası 0.0238. En yüksek kararlılık gündüz koşullarında elde edilmiştir.
- **Gece (`night`):** %41.67 tam eşleşme, ort. karakter hatası 0.1458. Düşük ışıkta karakter karışıklıkları ve boş tahmin gözlenmiştir.
- **Bulanık (`blur`):** %36.36 tam eşleşme, ort. karakter hatası 0.2386. Hareket bulanıklığı doğruluğu en fazla düşüren koşuldur.

## 3. Öne Çıkan Hata Örnekleri ve Kök Neden Analizi (16 Hatalı/Boş Kayıttan Seçki)
1. `img_018` (`night`): Gerçek `34TUV555` -> Tahmin `""` (Boş tahmin / Tespit kaçırma — Edit Dist: 1.0)
2. `img_026` (`blur`): Gerçek `16TUV343` -> Tahmin `""` (Boş tahmin / Bulanıklık — Edit Dist: 1.0)
3. `img_032` (`blur`): Gerçek `41LMN909` -> Tahmin `""` (Boş tahmin / Bulanıklık — Edit Dist: 1.0)
4. `img_004` (`day`): Gerçek `35IZM35` -> Tahmin `351ZM35` (Karakter karışıklığı: `I` -> `1` — Edit Dist: 0.1429)
5. `img_008` (`day`): Gerçek `41KOC41` -> Tahmin `41K0C41` (Karakter karışıklığı: `O` -> `0` — Edit Dist: 0.1429)
6. `img_016` (`night`): Gerçek `35MNO333` -> Tahmin `35MN0333` (Karakter karışıklığı: `O` -> `0` — Edit Dist: 0.125)

## 4. İyileştirme Önerileri
- `0`/`O`/`Q` ve `1`/`I` gibi benzer karakterlerin karışmasını önlemek için plaka formatına uygun **Regex tabanlı son işlem (post-processing)** kuralı eklenmelidir.
- Gece ve bulanık görüntüler için OCR öncesi kontrast iyileştirme (CLAHE) ve keskinleştirme ön işleme adımları uygulanmalıdır.