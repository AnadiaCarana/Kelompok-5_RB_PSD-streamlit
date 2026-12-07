import plotly.graph_objects as go
import streamlit as st

from src.theme import WARNA_KELOMPOK, WARNA_STATUS, fmt, gaya_plot, kpi


def tampil(df, hasil):
    n = len(df)
    nr = int((df.kelompok == "Rendah").sum())
    nt = n - nr
    pr = nr / n * 100 if n else 0
    pt = nt / n * 100 if n else 0

    c = st.columns(4)
    with c[0]:
        kpi("Kab/kota dianalisis", n, f"{(df.status == 'Kabupaten').sum()} kabupaten · {(df.status == 'Kota').sum()} kota")
    with c[1]:
        kpi("Kelompok Rendah", nr, f"{fmt(pr, 1)}% dari wilayah terpilih", "rendah")
    with c[2]:
        kpi("Kelompok Tinggi", nt, f"{fmt(pt, 1)}% dari wilayah terpilih", "tinggi")
    with c[3]:
        kpi("Provinsi tercakup", df.provinsi.nunique(), f"dari {hasil['meta']['n_provinsi']} provinsi Sumatera", "teal")

    if n == 0:
        st.info("Tidak ada wilayah yang cocok dengan filter.")
        return

    st.write("")
    a, b = st.columns(2)
    with a:
        hit = df.kelompok.value_counts().reindex(["Rendah", "Tinggi"]).fillna(0)
        fig = go.Figure(go.Bar(
            x=hit.index, y=hit.values, marker_color=[WARNA_KELOMPOK[k] for k in hit.index],
            text=[f"{int(v)} ({fmt(v / n * 100, 1)}%)" for v in hit.values], textposition="outside",
            hovertemplate="%{x}: %{y} kab/kota<extra></extra>", width=0.5))
        fig.update_yaxes(title="Jumlah kab/kota", range=[0, hit.max() * 1.2])
        st.plotly_chart(gaya_plot(fig, legend=False).update_layout(title="Jumlah wilayah per kelompok kemiskinan"),
                        width="stretch")
    with b:
        fig = go.Figure()
        for kel in ["Rendah", "Tinggi"]:
            s = df[df.kelompok == kel].status.value_counts().reindex(["Kabupaten", "Kota"]).fillna(0)
            fig.add_bar(name=kel, x=s.index, y=s.values, marker_color=WARNA_KELOMPOK[kel],
                        text=s.values.astype(int), textposition="inside", textangle=0, insidetextanchor="middle",
                        hovertemplate=f"{kel} · %{{x}}: %{{y}}<extra></extra>")
        fig.update_layout(barmode="stack", title="Komposisi kabupaten dan kota")
        fig.update_traces(marker_line_color="white", marker_line_width=2)
        st.plotly_chart(gaya_plot(fig), width="stretch")

    prov = (df.groupby("provinsi").agg(n=("Y", "size"), tinggi=("Y", "sum")).assign(
        persen=lambda d: d.tinggi / d.n * 100).sort_values("persen"))
    fig = go.Figure(go.Bar(
        y=prov.index, x=prov.persen, orientation="h", marker_color=WARNA_KELOMPOK["Tinggi"],
        text=[f"{fmt(p, 1)}% ({t}/{m})" for p, t, m in zip(prov.persen, prov.tinggi, prov.n)],
        textposition="outside", hovertemplate="%{y}: %{x:.1f}% Tinggi<extra></extra>"))
    fig.update_xaxes(title="% kab/kota kelompok Tinggi", range=[0, 105])
    st.plotly_chart(gaya_plot(fig, tinggi=380, legend=False).update_layout(
        title="Proporsi kelompok Tinggi per provinsi"), width="stretch")

    mf, ma = hasil["model_final"], hasil["model_awal"]
    ekstrem = df.sort_values("P1", ascending=False).iloc[0]
    st.markdown(f"""
<div class="kartu"><h4>Insight utama</h4><ul>
<li>AHC Ward memisahkan 154 kab/kota menjadi <b>98 Rendah</b> dan <b>56 Tinggi</b> (silhouette 0,5897, tertinggi di antara K = 2 sampai 7). Rata-rata P1 kelompok Tinggi 1,97, sekitar 2,5 kali kelompok Rendah (0,77).</li>
<li>Batas kedua kelompok paling tegas pada P2: maksimum Rendah 0,29 dan minimum Tinggi 0,30. Rentang P1 justru tumpang tindih (1,06 sampai 1,36), jadi keparahan lebih menentukan daripada kedalaman.</li>
<li>Ketimpangan antarprovinsi tajam: Aceh 19 dari 23 dan Bengkulu 8 dari 10 masuk Tinggi, sementara Kepulauan Riau tidak punya satu pun.</li>
<li>Regresi logistik Firth dengan kontrol provinsi menaikkan AUC LOOCV dari {fmt(ma['auc'], 4)} menjadi <b>{fmt(mf['auc'], 4)}</b>. Di antara X1 sampai X5, hanya X1 (pendidikan &lt; SMA) yang signifikan: odds naik sekitar 5,7% per 1 poin persen.</li>
<li>Pada data terfilter, P1 tertinggi ada di <b>{ekstrem.kabkota}</b> ({ekstrem.provinsi}) dengan P1 {fmt(ekstrem.P1)} dan P2 {fmt(ekstrem.P2)}.</li>
</ul></div>""", unsafe_allow_html=True)
