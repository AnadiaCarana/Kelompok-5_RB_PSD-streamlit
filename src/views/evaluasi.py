import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.theme import NAVY, WARNA_KELOMPOK, fmt, gaya_plot, kpi


def tampil(df, hasil):
    mf, ma = hasil["model_final"], hasil["model_awal"]
    pilihan = st.radio("Ambang klasifikasi", ["Prevalensi (0,3636)", "Standar 0,5"], horizontal=True, key="ev_amb")
    kunci = "metrik_prevalensi" if pilihan.startswith("Prev") else "metrik_05"
    m, m0 = mf[kunci], ma[kunci]

    c = st.columns(5)
    with c[0]:
        kpi("ROC-AUC (LOOCV)", fmt(mf["auc"], 4), f"CI95 {fmt(mf['auc_ci'][0], 4)} – {fmt(mf['auc_ci'][1], 4)}", "teal")
    for i, (lbl, k) in enumerate([("Accuracy", "akurasi"), ("Sensitivity", "sensitivitas"),
                                  ("Specificity", "spesifisitas"), ("Balanced accuracy", "balanced_accuracy")], 1):
        with c[i]:
            d = m[k] - m0[k]
            kpi(lbl, fmt(m[k], 4), f"model awal {fmt(m0[k], 4)} ({'+' if d >= 0 else ''}{fmt(d, 4)})")
    st.caption("Seluruh metrik dihitung dari probabilitas LOOCV 154 iterasi pada seluruh data (tidak terpengaruh filter).")

    a, b = st.columns(2)
    with a:
        z = [[m["TN"], m["FP"]], [m["FN"], m["TP"]]]
        teks = [[f"TN<br><b>{m['TN']}</b>", f"FP<br><b>{m['FP']}</b>"], [f"FN<br><b>{m['FN']}</b>", f"TP<br><b>{m['TP']}</b>"]]
        fig = go.Figure(go.Heatmap(z=z, x=["Prediksi Rendah", "Prediksi Tinggi"], y=["Aktual Rendah", "Aktual Tinggi"],
                                   colorscale=[[0, "#EEF3FA"], [1, "#2F6DB5"]], showscale=False, text=teks,
                                   texttemplate="%{text}", textfont=dict(size=15), xgap=3, ygap=3,
                                   hovertemplate="%{y} · %{x}: %{z}<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(gaya_plot(fig, tinggi=380, legend=False).update_layout(
            title=f"Confusion matrix model final · ambang {fmt(m['ambang'], 4)}"), width="stretch")
    with b:
        fig = go.Figure()
        fig.add_scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color="#9CA3AF", dash="dash", width=1),
                        name="Acak", hoverinfo="skip")
        fig.add_scatter(x=ma["roc"]["fpr"], y=ma["roc"]["tpr"], mode="lines", line=dict(color="#9CA3AF", width=2),
                        name=f"Model awal (AUC {fmt(ma['auc'], 4)})")
        fig.add_scatter(x=mf["roc"]["fpr"], y=mf["roc"]["tpr"], mode="lines", line=dict(color=NAVY, width=2.5),
                        name=f"Model final Firth (AUC {fmt(mf['auc'], 4)})")
        for nama, mm, simbol in [("Prevalensi", mf["metrik_prevalensi"], "circle"), ("0,5", mf["metrik_05"], "diamond")]:
            fig.add_scatter(x=[1 - mm["spesifisitas"]], y=[mm["sensitivitas"]], mode="markers",
                            marker=dict(size=11, color=WARNA_KELOMPOK["Tinggi"], symbol=simbol,
                                        line=dict(color="white", width=1.5)), name=f"Ambang {nama}")
        fig.update_xaxes(title="1 − Specificity (FPR)", range=[0, 1])
        fig.update_yaxes(title="Sensitivity (TPR)", range=[0, 1.02])
        gaya_plot(fig, tinggi=380)
        fig.update_layout(title="Kurva ROC hasil LOOCV",
                          legend=dict(orientation="v", x=0.98, xanchor="right", y=0.04, yanchor="bottom",
                                      bgcolor="rgba(255,255,255,.9)"))
        st.plotly_chart(fig, width="stretch")

    st.markdown("##### Model awal vs model final")
    baris = [("Spesifikasi", "Logit MLE, X1–X5", "Firth, X1–X5 + 9 dummy provinsi"),
             ("R² McFadden", fmt(ma["r2_mcfadden"], 4), fmt(mf["r2"]["mcfadden"], 4)),
             ("ROC-AUC LOOCV", fmt(ma["auc"], 4), fmt(mf["auc"], 4))]
    for lbl, k in [("Accuracy", "akurasi"), ("Sensitivity", "sensitivitas"), ("Specificity", "spesifisitas"),
                   ("Balanced accuracy", "balanced_accuracy"), ("Indeks Youden", "youden"), ("Presisi", "presisi")]:
        baris.append((lbl, fmt(m0[k], 4), fmt(m[k], 4)))
    baris.append(("Total salah klasifikasi", f"{m0['FP'] + m0['FN']} (FP {m0['FP']}, FN {m0['FN']})",
                  f"{m['FP'] + m['FN']} (FP {m['FP']}, FN {m['FN']})"))
    a, b = st.columns([3, 2])
    a.dataframe(pd.DataFrame(baris, columns=["Ukuran", "Model awal", "Model final"]), width="stretch",
                hide_index=True, height=420)
    with b:
        met = ["akurasi", "sensitivitas", "spesifisitas", "balanced_accuracy"]
        lab = ["Accuracy", "Sensitivity", "Specificity", "Balanced acc."]
        fig = go.Figure()
        fig.add_bar(name="Model awal", x=lab, y=[m0[k] for k in met], marker_color="#B8C2D1",
                    text=[fmt(m0[k], 3) for k in met], textposition="outside")
        fig.add_bar(name="Model final", x=lab, y=[m[k] for k in met], marker_color=NAVY,
                    text=[fmt(m[k], 3) for k in met], textposition="outside")
        fig.update_yaxes(range=[0, 1.05])
        st.plotly_chart(gaya_plot(fig, tinggi=420).update_layout(barmode="group", title="Perbandingan kinerja"),
                        width="stretch")
    st.markdown(f"""<div class="kartu"><h4>Uji model final</h4><ul>
    <li>Uji simultan PLR: χ² = {fmt(mf['uji_simultan']['chi2'], 4)}, df = 14, p &lt; 0,0001. Blok dummy provinsi χ² = {fmt(mf['uji_blok_prov']['chi2'], 4)} (p &lt; 0,0001); blok X1–X5 χ² = {fmt(mf['uji_blok_x']['chi2'], 4)} (p = {fmt(mf['uji_blok_x']['p'], 4)}).</li>
    <li>Hosmer–Lemeshow: χ² = {fmt(mf['hosmer_lemeshow']['chi2'], 4)}, df = 8, p = {fmt(mf['hosmer_lemeshow']['p'], 4)}, jadi kalibrasi layak.</li>
    <li>Pseudo R²: McFadden {fmt(mf['r2']['mcfadden'], 4)} · Cox–Snell {fmt(mf['r2']['cox_snell'], 4)} · Nagelkerke {fmt(mf['r2']['nagelkerke'], 4)}.</li>
    </ul></div>""", unsafe_allow_html=True)

    st.markdown("##### Sebaran kesalahan klasifikasi per provinsi (ambang prevalensi, mengikuti filter)")
    salah = df[df.salah]
    if salah.empty:
        st.info("Tidak ada salah klasifikasi pada wilayah terfilter.")
        return
    tab = salah.groupby(["provinsi", "jenis_salah"]).size().unstack(fill_value=0)
    for k in ["Positif palsu", "Negatif palsu"]:
        if k not in tab:
            tab[k] = 0
    tab = tab.assign(total=lambda d: d.sum(axis=1)).sort_values("total")
    fig = go.Figure()
    for k, warna, ket in [("Positif palsu", WARNA_KELOMPOK["Rendah"], "aktual Rendah, diprediksi Tinggi"),
                          ("Negatif palsu", WARNA_KELOMPOK["Tinggi"], "aktual Tinggi, diprediksi Rendah")]:
        fig.add_bar(y=tab.index, x=tab[k], orientation="h", name=f"{k} ({ket})", marker_color=warna,
                    text=[v if v else "" for v in tab[k]], textposition="inside", insidetextfont=dict(color="white"),
                    marker_line_color="white", marker_line_width=2)
    fig.add_scatter(y=tab.index, x=tab.total, mode="text", text=[f"  Total {t}" for t in tab.total],
                    textposition="middle right", showlegend=False, hoverinfo="skip")
    fig.update_xaxes(title="Jumlah kab/kota", dtick=1, range=[0, tab.total.max() + 2.5])
    fig.update_layout(legend_traceorder="normal")
    a, b = st.columns([3, 2])
    a.plotly_chart(gaya_plot(fig, tinggi=420).update_layout(barmode="stack"), width="stretch")
    b.dataframe(salah[["provinsi", "kabkota", "kelompok", "pred_final", "prob_loocv"]].sort_values(
        ["provinsi", "prob_loocv"]).rename(columns={"provinsi": "Provinsi", "kabkota": "Kab/Kota", "kelompok": "Aktual",
                                                    "pred_final": "Prediksi", "prob_loocv": "Prob."}).round(4),
                width="stretch", hide_index=True, height=420)
