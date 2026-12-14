
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================
# KONFIGURASI
# =========================
st.set_page_config(
    page_title="Retail BI Dashboard",
    page_icon="📊",
    layout="wide"
)

DATA_DIR = Path("data")

st.title("📊 Retail Business Intelligence Dashboard")
st.caption(
    "Analisis Pola Pembelian Produk Menggunakan "
    "Association Rule Mining – Online Retail"
)

# =========================
# MEMUAT DATA
# =========================
@st.cache_data
def load_data():
    files = {
        "transaksi": "detail_transaksi.csv",
        "produk": "produk_terlaris.csv",
        "bulanan": "tren_bulanan.csv",
        "rules": "seluruh_association_rules.csv",
        "prioritas": "aturan_prioritas.csv",
        "itemsets": "frequent_itemsets.csv"
    }

    data = {}

    for key, filename in files.items():
        path = DATA_DIR / filename

        if not path.exists():
            raise FileNotFoundError(
                f"File tidak ditemukan: {path}"
            )

        data[key] = pd.read_csv(path)

    return data


try:
    data = load_data()
except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.info(
        "Pastikan seluruh file CSV berada di dalam folder data."
    )
    st.stop()

transaksi = data["transaksi"]
produk = data["produk"]
bulanan = data["bulanan"]
rules = data["rules"]
prioritas = data["prioritas"]

# =========================
# SIDEBAR
# =========================
st.sidebar.title("Navigasi Dashboard")

halaman = st.sidebar.radio(
    "Pilih Halaman",
    [
        "Dashboard Overview",
        "Product Analysis",
        "Association Rule Analysis"
    ]
)

# =========================
# DASHBOARD OVERVIEW
# =========================
if halaman == "Dashboard Overview":

    st.header("Dashboard Overview")

    total_transaksi = transaksi["InvoiceNo"].nunique()
    total_produk = transaksi["Quantity"].sum()
    total_pendapatan = transaksi["Revenue"].sum()
    total_pelanggan = transaksi["CustomerID"].nunique()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Transaksi",
        f"{total_transaksi:,.0f}"
    )

    col2.metric(
        "Produk Terjual",
        f"{total_produk:,.0f}"
    )

    col3.metric(
        "Total Pendapatan",
        f"£{total_pendapatan:,.2f}"
    )

    col4.metric(
        "Jumlah Pelanggan",
        f"{total_pelanggan:,.0f}"
    )

    st.divider()

    st.subheader("Tren Transaksi Bulanan")

    if "Bulan" in bulanan.columns:
        fig = px.line(
            bulanan,
            x="Bulan",
            y="Jumlah Transaksi",
            markers=True,
            title="Jumlah Transaksi per Bulan"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Kolom Bulan tidak ditemukan.")

    st.subheader("10 Produk Terlaris")

    if "Description" in produk.columns:
        fig = px.bar(
            produk.head(10).sort_values(
                "Total Terjual"
            ),
            x="Total Terjual",
            y="Description",
            orientation="h",
            title="Top 10 Produk Berdasarkan Jumlah Penjualan"
        )

        st.plotly_chart(fig, use_container_width=True)


# =========================
# PRODUCT ANALYSIS
# =========================
elif halaman == "Product Analysis":

    st.header("Analisis Produk")

    st.subheader("Daftar Produk Terlaris")

    if "Description" in produk.columns:
        kolom = [
            c for c in [
                "Description",
                "Total Terjual",
                "Revenue",
                "Jumlah Transaksi"
            ]
            if c in produk.columns
        ]

        st.dataframe(
            produk[kolom],
            use_container_width=True,
            hide_index=True
        )

        if "Revenue" in produk.columns:
            fig = px.bar(
                produk.nlargest(10, "Revenue"),
                x="Revenue",
                y="Description",
                orientation="h",
                title="10 Produk dengan Pendapatan Tertinggi"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# =========================
# ASSOCIATION RULE ANALYSIS
# =========================
elif halaman == "Association Rule Analysis":

    st.header("Association Rule Analysis")

    st.write(
        "Halaman ini menampilkan pola hubungan pembelian "
        "antarproduk menggunakan algoritma FP-Growth."
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Jumlah Association Rules",
        f"{len(rules):,}"
    )

    col2.metric(
        "Aturan Prioritas",
        f"{len(prioritas):,}"
    )

    st.divider()

    st.subheader("Tabel Aturan Asosiasi")

    st.dataframe(
        prioritas,
        use_container_width=True,
        hide_index=True
    )

    # Visualisasi berdasarkan Lift
    if "lift" in prioritas.columns:
        top_rules = prioritas.nlargest(10, "lift").copy()

        if "Produk_A" in top_rules.columns and \
           "Produk_B" in top_rules.columns:

            top_rules["Aturan"] = (
                top_rules["Produk_A"].astype(str)
                + " → "
                + top_rules["Produk_B"].astype(str)
            )

            fig = px.bar(
                top_rules.sort_values("lift"),
                x="lift",
                y="Aturan",
                orientation="h",
                title="10 Aturan Asosiasi dengan Lift Tertinggi"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # Scatter Support dan Confidence
    if {"support", "confidence"}.issubset(prioritas.columns):

        fig = px.scatter(
            prioritas,
            x="support",
            y="confidence",
            color="lift" if "lift" in prioritas.columns else None,
            hover_data=[
                c for c in ["Produk_A", "Produk_B"]
                if c in prioritas.columns
            ],
            title="Hubungan Support dan Confidence"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

st.sidebar.divider()
st.sidebar.caption("Business Intelligence – Online Retail")
