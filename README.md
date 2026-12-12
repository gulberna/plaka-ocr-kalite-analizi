# 🚘 Plaka Okuma (OCR) Sonuçlarında Kalite Analizi ve Değerlendirme Paneli

Bu proje, **TEKNOFEST 2026 "5G & Yapay Zekâ ile Akıllı Yol Güvenliği Yarışması"** teknik şartnamesinin (özellikle **4.4, 4.5 ve 5. bölümler**) ilgili gereksinimleri kapsamında geliştirilmiş takım içi **kalite değerlendirme ve hata analiz modülüdür**.

Projenin temel amacı sıfırdan bir OCR modeli eğitmek değil; yapay zekâ ekibi tarafından üretilen plaka tahmin çıktılarının (`predicted_plate`) referans etiketlerle (`actual_plate`) karşılaştırılarak güvenilirliğini ölçmek, hangi çekim koşullarında (`day`, `night`, `blur`) hata yapıldığını tespit etmek ve sonuçları otomatik olarak raporlamaktır.

> ⚠️ **Önemli Veri Kaynağı ve Demo Uyarısı:**  
> Depoda varsayılan olarak sunulan `sample_results.csv` dosyası **35 satırlık sentetik demo verisidir**. Bu veri üzerinden hesaplanan doğruluk ve hata oranları gerçek bir yapay zekâ modelinin sahadaki performansını değil, değerlendirme panelinin ve hesaplama motorunun demo ölçümlerini temsil eder.

---

## 🎯 Projenin Temel Özellikleri ve Mühendislik Yaklaşımı

- **Standart Karakter Normalizasyonu:** Gerçek plaka ve model tahmini karşılaştırılmadan önce her iki metne de birebir aynı ön işleme (baş/son boşlukları temizleme, tire ve iç boşlukları kaldırma, tüm karakterleri büyük harfe çevirme) uygulanır.
- **Boş ve Hatalı Tahminlerin Korunması:** Modelin hiç okuyamadığı (`NaN` veya boş string) veya eksik/yanlış okuduğu kayıtlar veri setinden silinmez. Boş tahminler `1.0` (%100 karakter hatası) ceza puanı ile genel ve koşul bazlı ortalamalara dahil edilir.
- **Çok Boyutlu Metrik Hesaplama (`src/metrics.py`):**
  - **Exact-Match Accuracy (%):** Normalize edilmiş gerçek ve tahmin plakalarının birebir eşleşme oranı.
  - **Normalleştirilmiş Levenshtein Edit Distance:** İki metin arasındaki karakter düzeyinde düzenleme mesafesinin maksimum karakter uzunluğuna oranı (`0.0` kusursuz eşleşme, `1.0` tamamen hatalı/boş tahmin).
  - **Ortalama Çıkarım Süresi (`inference_ms`):** Görüntü başına ortalama işlem süresi.
- **Koşul Bazlı Performans Kırılımı:** Gündüz (`day`), gece (`night`) ve bulanık (`blur`) çekim senaryolarına göre doğruluk ve karakter hatası dağılımlarını iki ayrı grafikte görselleştirir.
- **Hata İnceleme ve Kök Neden Tablosu:** Hatalı ve boş tahminleri en yüksek karakter hatasından en düşüğe doğru sıralayarak `image_id` bazında inceleme imkânı sunar.
- **Esnek Veri Girişi ve Dışa Aktarım:** Yapay zekâ ekibinin ürettiği `predictions.csv` dosyası sol menüden yüklenerek anında analiz edilebilir; filtrelenmiş değerlendirme sonuçları tek tıkla CSV olarak indirilebilir.

---

## 📂 Proje Klasör ve Dosya Yapısı

```text
ocr-kalite-analizi/
├── src/
│   ├── __init__.py          # Python modül tanım dosyası
│   └── metrics.py           # Normalizasyon, Levenshtein mesafesi ve özet metrik fonksiyonları
├── figures/                 # Koşul kırılım grafiklerinin PNG çıktıları
│   ├── kosul_dogruluk.png
│   └── kosul_karakter_hatasi.png
├── app.py                   # Streamlit tabanlı interaktif kalite değerlendirme paneli
├── test_metrics.py          # Pytest birim testleri (normalizasyon, boş tahmin ve kısmi hata testleri)
├── sample_results.csv       # 35 satırlık sentetik demo veri seti
├── RAPOR.md                 # Demo veri seti üzerinden üretilmiş örnek kalite analiz raporu
├── requirements.txt         # Proje bağımlılıkları
└── README.md                # Kurulum, çalıştırma ve kullanım dokümantasyonu
```

---

## 📋 Veri Şeması (`CSV` Formatı)

Sisteme yüklenen veya varsayılan olarak okunan CSV dosyaları aşağıdaki 5 kolonu içermelidir:

| Kolon Adı | Açıklama | Örnek Değer |
| :--- | :--- | :--- |
| `image_id` | Görüntünün benzersiz kimliği | `img_001` |
| `actual_plate` | İnsan tarafından doğrulanmış gerçek (referans) plaka | `34ABC123` |
| `predicted_plate` | OCR modelinin ürettiği tahmin (boş olabilir) | `34A8C123` |
| `condition` | Çekim koşulu etiketi (`day`, `night`, `blur`) | `night` |
| `inference_ms` | Modelin bu kareyi işleme süresi (milisaniye) | `58.4` |

---

## 🚀 Kurulum ve Çalıştırma Adımları

Projeyi yerel bilgisayarınızda çalıştırmak için aşağıdaki adımları sırasıyla uygulayın.

### 1. Depoyu Klonlayın ve Proje Klasörüne Girin
```bash
git clone [https://github.com/gulberna/plaka-ocr-kalite-analizi.git](https://github.com/gulberna/plaka-ocr-kalite-analizi.git)
cd plaka-ocr-kalite-analizi
```

### 2. Sanal Ortam (`.venv`) Oluşturun ve Aktif Edin
**Windows (PowerShell / CMD) için:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux için:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Gerekli Kütüphaneleri Kurun
```bash
pip install -r requirements.txt
```

### 4. Birim Testlerini Çalıştırarak Hesaplamaları Doğrulayın
```bash
pytest
```
*(Tüm testlerin `passed` olarak geçtiğini doğrulayın.)*

### 5. Streamlit Değerlendirme Panelini Başlatın
Uygulamayı tarayıcıda açmak için terminalde aşağıdaki komutu çalıştırın:
```bash
streamlit run app.py
```
Komut çalıştırıldıktan sonra uygulama varsayılan olarak **`http://localhost:8501`** adresinde otomatik olarak açılacaktır.

---

## 📊 Demo Veri Seti (`sample_results.csv`) Örnek Bulguları

Varsayılan 35 satırlık sentetik veri seti üzerinde elde edilen özet ölçüm sonuçları:
- **Toplam İncelenen Örnek:** 35
- **Genel Tam Eşleşme (Exact-Match):** %54.29
- **Ortalama Normalleştirilmiş Karakter Hatası:** 0.1332
- **Ortalama Çıkarım Süresi:** 57.05 ms
- **Koşul Kırılımı:** Gündüz (`day`) koşullarında **%83.33** olan tam eşleşme oranı, gece (`night`) çekimlerinde **%41.67**'ye, bulanık (`blur`) çekimlerde ise **%36.36**'ya düşmektedir. Karakter düzeyinde en sık `0`/`O`/`Q` ve `1`/`I` karışıklıkları ile aşırı bulanıklıkta boş tahmin üretimi gözlemlenmiştir.