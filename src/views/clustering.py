import plotly.graph_objects as go
import streamlit as st

from src.theme import NAVY, WARNA_KELOMPOK, fmt, gaya_plot, kpi


def tampil(df, df_semua, hasil):
    cl = hasil["clustering"]
    st.markdown("Pengelompokan memakai **Agglomerative Hierarchical Clustering metode Ward** pada P1 dan P2 yang "
                "distandardisasi Z-score, dipotong pada **K = 2**. Label Tinggi diberikan ke cluster dengan rata-rata "
                "P1 + P2 terbesar.")
    c = st.columns(4)
    with c[0]:
        kpi("Kelompok Rendah", "98 wilayah", "63,64% dari 154 kab/kota", "rendah")
    with c[1]:
        kpi("Kelompok Tinggi", "56 wilayah", "36,36% dari 154 kab/kota", "tinggi")
    with c[2]:
        kpi("Silhouette K = 2", fmt(cl["silhouette"][0]["silhouette"], 4), "tertinggi untuk K = 2 sampai 7")
    with c[3]:
        j = cl["jarak_merge_terakhir"]
        kpi("Jarak Ward 2→1", fmt(j[0], 2), f"vs {fmt(j[1], 2)} pada 3→2", "teal")

    st.write("")
    a, b = st.columns([3, 2])
    with a:
        fig = go.Figure()
        for kel in ["Rendah", "Tinggi"]:
            d = df[df.kelompok == kel]
            fig.add_scatter(x=d.P1, y=d.P2, mode="markers", name=f"{kel} ({len(d)})",
                            marker=dict(color=WARNA_KELOMPOK[kel], size=9, line=dict(color="white", width=1.5)),
                            customdata=d[["kabkota", "provinsi"]].values,
                            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}"
                                          "<br>P1 %{x:.2f} · P2 %{y:.2f}<extra></extra>")
        fig.add_hline(y=0.295, line_dash="dot", line_color="#9CA3AF",
                      annotation_text="batas P2 ≈ 0,29 | 0,30", annotation_font_color="#6B7280")
        fig.update_xaxes(title="P1 · Indeks Kedalaman Kemiskinan")
        fig.update_yaxes(title="P2 · Indeks Keparahan Kemiskinan")
        st.plotly_chart(gaya_plot(fig, tinggi=440).update_layout(title="Scatter P1 vs P2 hasil AHC Ward"),
                        width="stretch")
    with b:
        s = cl["silhouette"]
        fig = go.Figure(go.Scatter(x=[r["K"] for r in s], y=[r["silhouette"] for r in s], mode="lines+markers+text",
                                   line=dict(color=NAVY, width=2), marker=dict(size=9, color=NAVY),
                                   text=[fmt(r["silhouette"], 3) for r in s], textposition="top center",
                                   customdata=[str(r["ukuran"]) for r in s],
                                   hovertemplate="K = %{x}: %{y:.4f}<br>ukuran %{customdata}<extra></extra>"))
        fig.update_xaxes(title="Jumlah cluster (K)", dtick=1)
        fig.update_yaxes(title="Silhouette", range=[0.4, 0.63])
        st.plotly_chart(gaya_plot(fig, tinggi=440, legend=False).update_layout(title="Evaluasi jumlah cluster"),
                        width="stretch")

    prof = df_semua.groupby("kelompok").agg(
        n=("id", "size"), P1_mean=("P1", "mean"), P1_min=("P1", "min"), P1_max=("P1", "max"),
        P2_mean=("P2", "mean"), P2_min=("P2", "min"), P2_max=("P2", "max"), X1=("X1", "mean"),
        X2=("X2", "mean"), X4=("X4_pdrb", "median"), kota=("X5", "sum"))
    a, b = st.columns(2)
    for kol, kel, teks in [
        (a, "Rendah", "Padat pada P1 di bawah ±1,4 dan P2 di bawah 0,30. Termasuk Kota Batam dan seluruh Kepulauan Riau."),
        (b, "Tinggi", "Menyebar lebar sampai P1 4,00 dan P2 1,15 (Nias Utara). Aceh menyumbang 19 anggota, disusul "
                      "Sumatera Utara 10 dan Bengkulu 8."),
    ]:
        p = prof.loc[kel]
        kol.markdown(f"""<div class="kartu"><h4><span class="badge {kel}">{kel}</span> &nbsp;{int(p.n)} kab/kota</h4>
        <ul><li>P1 rata-rata <b>{fmt(p.P1_mean, 4)}</b> (rentang {fmt(p.P1_min)} sampai {fmt(p.P1_max)})</li>
        <li>P2 rata-rata <b>{fmt(p.P2_mean, 4)}</b> (rentang {fmt(p.P2_min)} sampai {fmt(p.P2_max)})</li>
        <li>Rata-rata X1 {fmt(p.X1, 1)}% · X2 {fmt(p.X2, 1)}% · median PDRB/kapita {fmt(p.X4, 1)} juta Rp · {int(p.kota)} kota</li>
        <li>{teks}</li></ul></div>""", unsafe_allow_html=True)

    st.markdown("##### Daftar anggota kelompok (mengikuti filter)")
    t1, t2 = st.tabs([f"Rendah ({(df.kelompok == 'Rendah').sum()})", f"Tinggi ({(df.kelompok == 'Tinggi').sum()})"])
    for tab, kel in [(t1, "Rendah"), (t2, "Tinggi")]:
        d = df[df.kelompok == kel][["provinsi", "kabkota", "status", "P1", "P2"]].sort_values(["provinsi", "P1"])
        tab.dataframe(d.rename(columns={"provinsi": "Provinsi", "kabkota": "Kabupaten/Kota", "status": "Status"}),
                      width="stretch", hide_index=True, height=360)
