import matplotlib.pyplot as plt
import pandas as pd
from src.metrics import evaluate_dataframe, get_summary_metrics
import streamlit as st

st.set_page_config(page_title="Plaka OCR Kalite Analizi", layout="wide")

st.title("🚘 Plaka Okuma (OCR) Sistemleri Kalite Değerlendirme Paneli")
st.warning(
    "⚠️ **Önemli Not:** Varsayılan veri seti sentetik demo verisidir. Hesaplanan"
    " oranlar gerçek model performansını değil, değerlendirme modülünün demo"
    " ölçümlerini yansıtır."
)

# Yan Menü: Veri Yükleme ve Filtreleme
st.sidebar.header("📂 Veri Kaynağı")
uploaded_file = st.sidebar.file_uploader(
    "Tahmin CSV Dosyası Yükle (predictions.csv)", type=["csv"]
)

if uploaded_file is not None:
  raw_df = pd.read_csv(uploaded_file)
  data_source_label = "Yüklenen Model Çıktısı (predictions.csv)"
else:
  raw_df = pd.read_csv("sample_results.csv")
  data_source_label = "Varsayılan Sentetik Veri (sample_results.csv)"

st.sidebar.info(f"**Aktif Kaynak:** {data_source_label}")

# Gerekli kolon kontrolü
required_cols = {"image_id", "actual_plate", "predicted_plate", "condition"}
if not required_cols.issubset(raw_df.columns):
  st.error(
      f"Yüklenen CSV dosyasında şu kolonlar bulunmalıdır: {required_cols}"
  )
  st.stop()

# Koşul filtresi
conditions = ["Tümü"] + sorted(
    raw_df["condition"].dropna().unique().tolist()
)
selected_condition = st.sidebar.selectbox(
    "Koşul Filtresi (Condition)", conditions
)

# Hesaplamaları çalıştır
eval_df = evaluate_dataframe(raw_df)

if selected_condition != "Tümü":
  filtered_df = eval_df[eval_df["condition"] == selected_condition].copy()
else:
  filtered_df = eval_df.copy()

# 1. Üst Özet Metrik Kartları
metrics = get_summary_metrics(filtered_df)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Toplam Örnek Sayısı", f"{metrics['total']}")
col2.metric("Tam Eşleşme (Exact-Match)", f"%{metrics['exact_match_pct']}")
col3.metric(
    "Ort. Normalleştirilmiş Karakter Hatası", f"{metrics['avg_edit_dist']}"
)
col4.metric("Ort. Çalışma Süresi", f"{metrics['avg_inference_ms']} ms")

st.divider()

# 2. Kırılım Grafikleri (En az 2 grafik şartı)
st.subheader("📊 Koşullara Göre Performans Kırılımı")
chart_col1, chart_col2 = st.columns(2)

grouped = (
    eval_df.groupby("condition")
    .agg(
        exact_match_rate=("is_exact_match", lambda x: round(x.mean() * 100, 2)),
        avg_edit_dist=("norm_edit_distance", lambda x: round(x.mean(), 4)),
        avg_ms=("inference_ms", lambda x: round(x.mean(), 2)),
        count=("image_id", "count"),
    )
    .reset_index()
)

with chart_col1:
  st.markdown("**Koşula Göre Tam Eşleşme Oranı (%)**")
  fig1, ax1 = plt.subplots(figsize=(6, 4))
  bars1 = ax1.bar(
      grouped["condition"],
      grouped["exact_match_rate"],
      color=["#2ecc71", "#f39c12", "#e74c3c"],
  )
  ax1.set_ylim(0, 110)
  ax1.set_ylabel("Doğruluk (%)")
  for bar in bars1:
    yval = bar.get_height()
    ax1.text(
        bar.get_x() + bar.get_width() / 2.0,
        yval + 2,
        f"%{yval}",
        ha="center",
        va="bottom",
    )
  st.pyplot(fig1)

with chart_col2:
  st.markdown("**Koşula Göre Ortalama Karakter Hatası (Edit Distance)**")
  fig2, ax2 = plt.subplots(figsize=(6, 4))
  bars2 = ax2.bar(
      grouped["condition"],
      grouped["avg_edit_dist"],
      color=["#3498db", "#9b59b6", "#e67e22"],
  )
  ax2.set_ylim(0, max(grouped["avg_edit_dist"].max() * 1.3, 0.5))
  ax2.set_ylabel("Ort. Edit Distance (0 = En İyi)")
  for bar in bars2:
    yval = bar.get_height()
    ax2.text(
        bar.get_x() + bar.get_width() / 2.0,
        yval + 0.01,
        f"{yval}",
        ha="center",
        va="bottom",
    )
  st.pyplot(fig2)

st.divider()

# 3. Hata Analizi Tablosu (En az 5 hata örneği)
st.subheader("🔍 Hata Analizi ve Yanlış Tahmin Örnekleri")
errors_df = filtered_df[~filtered_df["is_exact_match"]].sort_values(
    by="norm_edit_distance", ascending=False
)

st.write(
    f"Seçili filtrede toplam **{len(errors_df)}** adet hatalı veya boş tahmin"
    " tespit edildi."
)
display_cols = [
    "image_id",
    "condition",
    "actual_norm",
    "predicted_norm",
    "norm_edit_distance",
    "inference_ms",
]
st.dataframe(errors_df[display_cols], use_container_width=True)

# 4. CSV Dışa Aktarımı
st.subheader("📥 Rapor ve Sonuçları Dışa Aktar")
csv_data = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Değerlendirme Sonuçlarını CSV Olarak İndir",
    data=csv_data,
    file_name="ocr_kalite_analiz_sonuclari.csv",
    mime="text/csv",
)