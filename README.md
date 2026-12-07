# Sumatera Poverty Analytics Dashboard · versi Streamlit

Lima halaman: Overview, Eksplorasi Data, Hasil Clustering, Prediksi Model, Evaluasi Model.
Semua angka dibaca dari `data/dashboard_data.json`, hasil menjalankan ulang notebook
`Kel_5_RB_Projek_PSD.ipynb` pada `Dataset_Sumatera_V5.xlsx` (angka identik dengan notebook).

## Jalankan lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Upload isi folder ini ke repo GitHub baru (file `app.py` berada di root repo).
2. Buka share.streamlit.io → **Create app** → pilih repo dan branch.
3. **Main file path**: `app.py` → **Deploy**.

## Struktur
```
app.py              navigasi, header, routing halaman
src/data.py         muat JSON, filter global (provinsi, status, kelompok, pencarian)
src/theme.py        warna, CSS, gaya grafik
src/views/*.py      satu modul per halaman
data/               dashboard_data.json
.streamlit/         tema
```
