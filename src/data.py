"""Memuat hasil pipeline (data/dashboard_data.json) dan menerapkan filter global."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

FOLDER = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def muat():
    with open(FOLDER / "dashboard_data.json", encoding="utf-8") as f:
        hasil = json.load(f)
    df = pd.DataFrame(hasil["wilayah"])
    df["salah"] = df["kelompok"] != df["pred_final"]
    df["jenis_salah"] = df.apply(
        lambda r: "Benar" if not r.salah else ("Positif palsu" if r.kelompok == "Rendah" else "Negatif palsu"), axis=1)
    return hasil, df


def filter_global(df):
    """Filter di sidebar. Nilainya disimpan di session_state sehingga tetap sama di semua halaman."""
    st.sidebar.markdown("#### Filter global")
    daftar_prov = sorted(df.provinsi.unique())
    prov = st.sidebar.multiselect("Provinsi", daftar_prov, key="f_prov", placeholder="Semua provinsi")
    status = st.sidebar.multiselect("Status wilayah", ["Kabupaten", "Kota"], key="f_status", placeholder="Kabupaten & Kota")
    kelompok = st.sidebar.multiselect("Kelompok kemiskinan", ["Rendah", "Tinggi"], key="f_kel", placeholder="Rendah & Tinggi")
    cari = st.sidebar.text_input("Cari kabupaten/kota", key="f_cari", placeholder="mis. Nias")
    if st.sidebar.button("Reset filter", width="stretch"):
        for k in ["f_prov", "f_status", "f_kel", "f_cari"]:
            st.session_state.pop(k, None)
        st.rerun()

    m = pd.Series(True, index=df.index)
    if prov:
        m &= df.provinsi.isin(prov)
    if status:
        m &= df.status.isin(status)
    if kelompok:
        m &= df.kelompok.isin(kelompok)
    if cari:
        m &= df.kabkota.str.contains(cari.strip(), case=False, regex=False)
    hasil = df[m].copy()
    st.sidebar.caption(f"{len(hasil)} dari {len(df)} kab/kota ditampilkan")
    return hasil


def tabel_ekspor(df):
    kolom = {"provinsi": "Provinsi", "kabkota": "Kabupaten/Kota", "status": "Status", "P1": "P1", "P2": "P2",
             "X1": "X1", "X2": "X2", "X3": "X3", "X4_pdrb": "X4 (PDRB/kapita)", "kelompok": "Kelompok"}
    return df[list(kolom)].rename(columns=kolom)
