"""Warna, CSS, dan gaya grafik yang dipakai seluruh halaman."""
import streamlit as st

NAVY = "#13294B"
NAVY_2 = "#1E3A66"
TEAL = "#16A096"
TEAL_SOFT = "#E3F4F2"
INK = "#1F2937"
MUTED = "#6B7280"
GRID = "#E5E7EB"
BG = "#F5F7FA"

# Divalidasi dengan validator palet (CVD dE 24,6). Oranye di bawah 3:1 terhadap putih,
# jadi setiap grafik yang memakainya selalu diberi label teks atau tabel.
WARNA_KELOMPOK = {"Rendah": "#2F6DB5", "Tinggi": "#E8833A"}
WARNA_STATUS = {"Kabupaten": "#3B5BA9", "Kota": "#16A096"}
SKALA_KORELASI = [[0, "#2F6DB5"], [0.5, "#F1F3F5"], [1, "#D9622B"]]

LABEL_VAR = {
    "P1": "P1 · Indeks Kedalaman Kemiskinan",
    "P2": "P2 · Indeks Keparahan Kemiskinan",
    "X1": "X1 · % penduduk miskin berpendidikan < SMA",
    "X2": "X2 · % penduduk miskin bekerja di pertanian",
    "X3": "X3 · % penduduk miskin tidak bekerja",
    "X4_pdrb": "X4 · PDRB per kapita (juta Rp)",
    "X5": "X5 · Status kota (1 = kota)",
}


def gaya_plot(fig, tinggi=360, legend=True):
    fig.update_layout(
        height=tinggi, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, system-ui, sans-serif", color=INK, size=12),
        title_font=dict(size=14, color=NAVY),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text=""),
        hoverlabel=dict(bgcolor="white", font_size=12, bordercolor=GRID),
        bargap=0.25, separators=",.",
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID)
    return fig


def suntik_css():
    st.markdown(f"""
<style>
.stApp {{ background: {BG}; }}
section[data-testid="stSidebar"] {{ background: {NAVY}; }}
section[data-testid="stSidebar"] * {{ color: #E8EEF7 !important; }}
section[data-testid="stSidebar"] [data-baseweb="select"] *,
section[data-testid="stSidebar"] input {{ color: {INK} !important; }}
section[data-testid="stSidebar"] [data-baseweb="tag"] {{ background: {TEAL} !important; }}
section[data-testid="stSidebar"] [data-baseweb="tag"] * {{ color: white !important; }}
section[data-testid="stSidebar"] button {{ background:{TEAL} !important; border:none !important; }}
section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,.15); }}
.block-container {{ padding-top: 1.2rem; max-width: 1400px; }}
.spad-header {{ background: white; border-radius: 14px; padding: 18px 22px; border: 1px solid {GRID};
  display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom: 14px; }}
.spad-header h1 {{ font-size: 1.45rem; margin:0; color:{NAVY}; font-weight:700; }}
.spad-header p {{ margin:2px 0 0; color:{MUTED}; font-size:.9rem; }}
.spad-chip {{ background:{TEAL_SOFT}; color:#0E6E67; border-radius:999px; padding:5px 12px; font-size:.8rem; font-weight:600; margin-left:6px; }}
.kpi {{ background:white; border:1px solid {GRID}; border-radius:14px; padding:14px 16px; height:100%; }}
.kpi .lbl {{ color:{MUTED}; font-size:.78rem; text-transform:uppercase; letter-spacing:.04em; }}
.kpi .val {{ color:{NAVY}; font-size:1.8rem; font-weight:700; line-height:1.2; margin-top:4px; }}
.kpi .sub {{ color:{MUTED}; font-size:.82rem; }}
.kpi.tinggi {{ border-top: 4px solid {WARNA_KELOMPOK['Tinggi']}; }}
.kpi.rendah {{ border-top: 4px solid {WARNA_KELOMPOK['Rendah']}; }}
.kpi.netral {{ border-top: 4px solid {NAVY}; }}
.kpi.teal {{ border-top: 4px solid {TEAL}; }}
.kartu {{ background:white; border:1px solid {GRID}; border-radius:14px; padding:16px 18px; margin-bottom:12px; }}
.kartu h4 {{ margin:0 0 6px; color:{NAVY}; font-size:1rem; }}
.kartu ul {{ margin:0; padding-left:18px; }} .kartu li {{ margin-bottom:6px; color:{INK}; font-size:.92rem; }}
.badge {{ display:inline-block; border-radius:999px; padding:3px 12px; font-weight:700; font-size:.85rem; color:white; }}
.badge.Tinggi {{ background:{WARNA_KELOMPOK['Tinggi']}; }} .badge.Rendah {{ background:{WARNA_KELOMPOK['Rendah']}; }}
div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"] {{ background:white; border:1px solid {GRID}; border-radius:14px; padding:6px; }}
.catatan {{ color:{MUTED}; font-size:.82rem; }}
</style>""", unsafe_allow_html=True)


def kpi(label, nilai, sub="", kelas="netral"):
    st.markdown(f'<div class="kpi {kelas}"><div class="lbl">{label}</div>'
                f'<div class="val">{nilai}</div><div class="sub">{sub}</div></div>', unsafe_allow_html=True)


def fmt(x, k=2):
    """Format angka gaya Indonesia (koma desimal)."""
    if x is None:
        return "-"
    return f"{x:,.{k}f}".replace(",", "X").replace(".", ",").replace("X", ".")
