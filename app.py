"""Sumatera Poverty Analytics Dashboard (versi Streamlit).

Jalankan lokal:  streamlit run app.py
Semua angka berasal dari data/dashboard_data.json, hasil pipeline/build_data.py
yang menjalankan ulang notebook Kel_5_RB_Projek_PSD.ipynb.
"""
import streamlit as st

st.set_page_config(page_title="Sumatera Poverty Analytics Dashboard", page_icon="📊", layout="wide",
                   initial_sidebar_state="expanded")

from src.data import filter_global, muat  # noqa: E402
from src.theme import suntik_css  # noqa: E402
from src.views import clustering, eksplorasi, evaluasi, overview, prediksi  # noqa: E402

HALAMAN = ["Overview", "Eksplorasi Data", "Hasil Clustering", "Prediksi Model", "Evaluasi Model"]
IKON = ["🏠", "📈", "🧩", "🎯", "✅"]

suntik_css()
hasil, df_semua = muat()

st.sidebar.markdown("### Sumatera Poverty Analytics")
st.sidebar.caption("Kelompok 5 · RB · PSD")
hal = st.sidebar.radio("Navigasi", HALAMAN, format_func=lambda h: f"{IKON[HALAMAN.index(h)]}  {h}",
                       key="halaman", label_visibility="collapsed")
st.sidebar.markdown("---")
df = filter_global(df_semua)

st.markdown(f"""<div class="spad-header"><div><h1>Sumatera Poverty Analytics Dashboard</h1>
<p>{hal} · Analisis kemiskinan kabupaten/kota dengan AHC Ward dan regresi logistik Firth</p></div>
<div><span class="spad-chip">Periode data 2025</span><span class="spad-chip">154 kab/kota · 10 provinsi Pulau Sumatera</span></div>
</div>""", unsafe_allow_html=True)

if hal == "Overview":
    overview.tampil(df, hasil)
elif hal == "Eksplorasi Data":
    eksplorasi.tampil(df)
elif hal == "Hasil Clustering":
    clustering.tampil(df, df_semua, hasil)
elif hal == "Prediksi Model":
    prediksi.tampil(df, df_semua, hasil)
else:
    evaluasi.tampil(df, hasil)

st.markdown(f"<p class='catatan' style='margin-top:24px'>Sumber: {hasil['meta']['sumber']}.</p>",
            unsafe_allow_html=True)
