import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.data import tabel_ekspor
from src.theme import LABEL_VAR, SKALA_KORELASI, WARNA_KELOMPOK, gaya_plot

VARS = ["P1", "P2", "X1", "X2", "X3", "X4_pdrb"]


def tampil(df):
    if df.empty:
        st.info("Tidak ada wilayah yang cocok dengan filter.")
        return
    a, b = st.columns([2, 1])
    var = a.selectbox("Variabel", VARS, format_func=lambda v: LABEL_VAR[v], key="eks_var")
    warna = b.radio("Pisahkan menurut", ["Kelompok", "Tanpa pemisah"], horizontal=True, key="eks_warna")

    c1, c2 = st.columns([3, 2])
    with c1:
        fig = go.Figure()
        if warna == "Kelompok":
            for kel in ["Rendah", "Tinggi"]:
                fig.add_histogram(x=df[df.kelompok == kel][var], name=kel, marker_color=WARNA_KELOMPOK[kel],
                                  opacity=0.9, nbinsx=20, bingroup="h", marker_line_color="white", marker_line_width=1)
            fig.update_layout(barmode="stack")
        else:
            fig.add_histogram(x=df[var], name=var, marker_color="#3B5BA9", nbinsx=20,
                              marker_line_color="white", marker_line_width=1)
        fig.update_xaxes(title=LABEL_VAR[var]); fig.update_yaxes(title="Jumlah kab/kota")
        st.plotly_chart(gaya_plot(fig, legend=warna == "Kelompok").update_layout(title=f"Histogram {var}"),
                        width="stretch")
    with c2:
        fig = go.Figure()
        for kel in ["Rendah", "Tinggi"]:
            d = df[df.kelompok == kel]
            if len(d):
                fig.add_box(y=d[var], name=kel, marker_color=WARNA_KELOMPOK[kel], boxpoints="all", jitter=0.4,
                            pointpos=0, marker_size=5, customdata=d.kabkota,
                            hovertemplate="%{customdata}: %{y:.2f}<extra></extra>")
        fig.update_yaxes(title=var)
        st.plotly_chart(gaya_plot(fig, legend=False).update_layout(title=f"Boxplot {var} per kelompok"),
                        width="stretch")

    st.markdown("##### Distribusi seluruh variabel")
    st.caption("Biru = kelompok Rendah, oranye = kelompok Tinggi (ditumpuk).")
    kol = st.columns(3)
    for i, v in enumerate(VARS):
        fig = go.Figure()
        for kel in ["Rendah", "Tinggi"]:
            fig.add_histogram(x=df[df.kelompok == kel][v], name=kel, marker_color=WARNA_KELOMPOK[kel],
                              nbinsx=15, bingroup=v, marker_line_color="white", marker_line_width=1, showlegend=False)
        fig.update_layout(barmode="stack", title=LABEL_VAR[v].split(" · ")[0] + " · " + LABEL_VAR[v].split(" · ")[1])
        with kol[i % 3]:
            st.plotly_chart(gaya_plot(fig, tinggi=240, legend=False).update_layout(title_font_size=12),
                            width="stretch")

    c1, c2 = st.columns([3, 2])
    with c1:
        sumber = st.radio("Data korelasi", ["Sebelum imputasi (seperti laporan)", "Setelah imputasi (data model)"],
                          horizontal=True, key="eks_kor")
        kolom = ["P1", "P2", "X1", "X2", "X3", "X4_pdrb", "X5"]
        d = df.copy()
        if sumber.startswith("Sebelum"):
            d["X1"], d["X2"], d["X3"] = d.X1_asli, d.X2_asli, d.X3_asli
        if len(d) < 3:
            st.info("Korelasi butuh minimal 3 wilayah.")
        else:
            k = d[kolom].astype(float).corr()
            lab = ["P1", "P2", "X1", "X2", "X3", "X4", "X5"]
            fig = go.Figure(go.Heatmap(z=k.values, x=lab, y=lab, zmin=-1, zmax=1, colorscale=SKALA_KORELASI,
                                       text=[[("" if pd.isna(v) else f"{v:.2f}".replace(".", ",")) for v in r] for r in k.values], texttemplate="%{text}", xgap=2, ygap=2,
                                       hovertemplate="%{y} vs %{x}: r = %{z:.3f}<extra></extra>"))
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(gaya_plot(fig, tinggi=430, legend=False).update_layout(
                title=f"Heatmap korelasi Pearson ({len(d)} kab/kota)"), width="stretch")
    with c2:
        st.markdown("##### Statistik deskriptif")
        des = df[VARS].describe().T[["count", "mean", "std", "min", "50%", "max"]]
        des.columns = ["n", "Rata-rata", "Simp. baku", "Min", "Median", "Maks"]
        st.dataframe(des.round(3), width="stretch")
        st.caption("X4 ditampilkan dalam satuan asli (juta Rp). Model regresi memakai ln(X4). "
                   "Nilai X1, X2, X3 sudah diimputasi untuk 12 kab/kota (Tahap B2 notebook).")

    tabel_interaktif(df)


def tabel_interaktif(df):
    st.markdown("##### Tabel kabupaten/kota")
    t = tabel_ekspor(df)
    a, b, c = st.columns([2, 1, 1])
    cari = a.text_input("Cari di tabel", key="tab_cari", placeholder="nama wilayah atau provinsi")
    if cari:
        t = t[t.apply(lambda r: cari.lower() in " ".join(map(str, r.values)).lower(), axis=1)]
    urut = b.selectbox("Urutkan", t.columns, index=0, key="tab_urut")
    arah = c.radio("Arah", ["Naik", "Turun"], horizontal=True, key="tab_arah")
    t = t.sort_values(urut, ascending=arah == "Naik")

    ukuran = 15
    hal_maks = max(1, int(np.ceil(len(t) / ukuran)))
    a, b, c = st.columns([1, 2, 1])
    hal = a.number_input("Halaman", 1, hal_maks, 1, key="tab_hal")
    b.markdown(f"<div style='padding-top:32px' class='catatan'>{len(t)} baris · halaman {hal} dari {hal_maks}</div>",
               unsafe_allow_html=True)
    c.download_button("Unduh CSV (hasil filter)", t.to_csv(index=False).encode("utf-8"),
                      "sumatera_kemiskinan_2025_filter.csv", "text/csv", width="stretch")
    potong = t.iloc[(hal - 1) * ukuran: hal * ukuran]
    st.dataframe(
        potong, width="stretch", hide_index=True,
        column_config={c: st.column_config.NumberColumn(format="%.2f") for c in
                       ["P1", "P2", "X1", "X2", "X3", "X4 (PDRB/kapita)"]})
