import plotly.graph_objects as go
import streamlit as st

from src.theme import WARNA_KELOMPOK, fmt, gaya_plot, kpi

NAMA = {"X1": "X1 · Pendidikan < SMA", "X2": "X2 · Bekerja di pertanian", "X3": "X3 · Tidak bekerja",
        "X4": "X4 · ln PDRB per kapita", "X5": "X5 · Status kota", "Provinsi": "Efek provinsi"}


def tampil(df, df_semua, hasil):
    mf = hasil["model_final"]
    ambang = hasil["meta"]["ambang_prevalensi"]
    sumber = df if len(df) else df_semua
    a, b = st.columns(2)
    prov = a.selectbox("Provinsi", sorted(sumber.provinsi.unique()), key="pred_prov")
    daftar = sumber[sumber.provinsi == prov].sort_values("kabkota")
    nama = b.selectbox("Kabupaten/Kota", daftar.kabkota, key="pred_kab")
    w = daftar[daftar.kabkota == nama].iloc[0]

    st.write("")
    c = st.columns(4)
    with c[0]:
        kpi("Probabilitas Tinggi (LOOCV)", f"{fmt(w.prob_loocv * 100, 1)}%",
            f"ambang prevalensi {fmt(ambang, 4)}", "tinggi" if w.pred_final == "Tinggi" else "rendah")
    with c[1]:
        kpi("Klasifikasi model", w.pred_final, f"pada ambang 0,5: {w.pred_final_05}",
            "tinggi" if w.pred_final == "Tinggi" else "rendah")
    with c[2]:
        kpi("Kelompok aktual (AHC)", w.kelompok, f"P1 {fmt(w.P1)} · P2 {fmt(w.P2)}",
            "tinggi" if w.kelompok == "Tinggi" else "rendah")
    with c[3]:
        cocok = w.pred_final == w.kelompok
        kpi("Kecocokan", "Tepat" if cocok else "Meleset",
            "prediksi = status AHC" if cocok else ("positif palsu" if w.kelompok == "Rendah" else "negatif palsu"),
            "teal" if cocok else "netral")

    st.write("")
    a, b = st.columns([2, 3])
    with a:
        imp = set(w.imputasi)
        tanda = lambda v: " *" if v in imp else ""
        st.markdown(f"""<div class="kartu"><h4>Karakteristik {w.kabkota}</h4><ul>
        <li>Provinsi {w.provinsi} · {w.status}</li>
        <li>X1 pendidikan &lt; SMA: <b>{fmt(w.X1)}%</b>{tanda('X1')}</li>
        <li>X2 bekerja di pertanian: <b>{fmt(w.X2)}%</b>{tanda('X2')}</li>
        <li>X3 tidak bekerja: <b>{fmt(w.X3)}%</b>{tanda('X3')}</li>
        <li>X4 PDRB per kapita: <b>{fmt(w.X4_pdrb)} juta Rp</b> (ln = {fmt(w.X4_ln, 3)})</li>
        <li>Probabilitas model awal (tanpa provinsi): {fmt(w.prob_loocv_awal * 100, 1)}% → {w.pred_awal}</li>
        </ul>{'<p class="catatan">* nilai hasil imputasi</p>' if imp else ''}</div>""", unsafe_allow_html=True)
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=w.prob_loocv * 100, number=dict(suffix="%", valueformat=".1f"),
            gauge=dict(axis=dict(range=[0, 100]), bar=dict(color=WARNA_KELOMPOK[w.pred_final], thickness=0.3),
                       threshold=dict(line=dict(color="#13294B", width=3), value=ambang * 100),
                       steps=[dict(range=[0, ambang * 100], color="#EAF1FA"),
                              dict(range=[ambang * 100, 100], color="#FDF0E6")])))
        st.plotly_chart(gaya_plot(fig, tinggi=230, legend=False).update_layout(
            title="Peluang masuk kelompok Tinggi", margin=dict(t=50, b=0)), width="stretch")
    with b:
        k = w.kontribusi
        urut = sorted(k, key=lambda v: k[v])
        fig = go.Figure(go.Bar(
            y=[NAMA[v] for v in urut], x=[k[v] for v in urut], orientation="h",
            marker_color=[WARNA_KELOMPOK["Tinggi"] if k[v] > 0 else WARNA_KELOMPOK["Rendah"] for v in urut],
            text=[f"{k[v]:+.2f}".replace(".", ",") for v in urut], textposition="outside",
            hovertemplate="%{y}: %{x:+.3f} log-odds<extra></extra>"))
        fig.add_vline(x=0, line_color="#9CA3AF")
        lim = max(abs(v) for v in k.values()) * 1.3 + 0.1
        fig.update_xaxes(title="Kontribusi log-odds (oranye ↑ peluang Tinggi, biru ↓)",
                         range=[-lim, lim])
        st.plotly_chart(gaya_plot(fig, tinggi=330, legend=False).update_layout(
            title=f"Kontribusi variabel untuk {w.kabkota}"), width="stretch")
        st.caption("Kontribusi X = B × (nilai wilayah − rata-rata 154 kab/kota), dari koefisien Firth pada seluruh data. "
                   f"Efek provinsi = koefisien dummy relatif terhadap {hasil['meta']['provinsi_acuan']}. "
                   "Probabilitas yang ditampilkan berasal dari LOOCV, yaitu model yang dilatih tanpa wilayah ini.")

    st.markdown("##### Prediktor model final: regresi logistik Firth")
    st.markdown("Model memakai **X1** (% penduduk miskin usia 15+ berpendidikan < SMA), **X2** (% bekerja di sektor "
                "pertanian), **X3** (% tidak bekerja), **X4** (ln PDRB per kapita), **X5** (status kota), dan "
                f"**9 dummy provinsi** dengan acuan {hasil['meta']['provinsi_acuan']}. Firth dipakai karena Kepulauan "
                "Riau tidak punya anggota Tinggi (pemisahan sempurna), sehingga MLE biasa tidak konvergen.")
    rows = [r for r in mf["koefisien"] if r["variabel"] != "const"]
    fig = go.Figure()
    for r in rows:
        sig = r["p_PLR"] < 0.05
        warna = (WARNA_KELOMPOK["Tinggi"] if r["ExpB"] > 1 else WARNA_KELOMPOK["Rendah"]) if sig else "#9CA3AF"
        fig.add_scatter(x=[r["CI_bawah"], r["CI_atas"]], y=[r["variabel"]] * 2, mode="lines",
                        line=dict(color=warna, width=2), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=[r["ExpB"]], y=[r["variabel"]], mode="markers", showlegend=False,
                        marker=dict(color=warna, size=10, line=dict(color="white", width=1.5)),
                        hovertemplate=f"{r['variabel']}<br>Exp(B) {r['ExpB']:.4f}<br>CI 95% {r['CI_bawah']:.4f} – "
                                      f"{r['CI_atas']:.4f}<br>p PLR {r['p_PLR']:.4f}<extra></extra>")
    fig.add_vline(x=1, line_dash="dot", line_color="#6B7280")
    fig.update_xaxes(type="log", range=[-3.2, 2.4], title="Odds ratio Exp(B), skala log · CI 95% profile likelihood")
    fig.update_yaxes(autorange="reversed")
    a, b = st.columns([3, 2])
    a.plotly_chart(gaya_plot(fig, tinggi=440, legend=False).update_layout(
        title="Arah dan besar pengaruh (berwarna = signifikan, abu-abu = tidak)"), width="stretch")
    import pandas as pd
    t = pd.DataFrame(rows)[["variabel", "B", "ExpB", "CI_bawah", "CI_atas", "p_PLR"]]
    t["Arah"] = t.apply(lambda r: ("↑ Tinggi" if r.B > 0 else "↓ Tinggi") + (" (sig.)" if r.p_PLR < 0.05 else ""), axis=1)
    b.dataframe(t.rename(columns={"variabel": "Variabel", "ExpB": "Exp(B)", "CI_bawah": "CI bawah",
                                  "CI_atas": "CI atas", "p_PLR": "p (PLR)"}).round(4),
                width="stretch", hide_index=True, height=440)
