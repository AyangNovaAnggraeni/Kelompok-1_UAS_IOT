
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# 1. KONFIGURASI DASHBOARD
# ==========================================

st.set_page_config(
    page_title="DHT22 Sensor Comparison",
    page_icon="🌡️",
    layout="wide"
)

# ==========================================
# UI CUSTOMIZATION
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F8FAFC;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Main title */
h1 {
    color: #0F172A;
    font-weight: 750;
    letter-spacing: -1px;
}

/* Section headings */
h2, h3 {
    color: #1E293B;
    font-weight: 650;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 2px 5px rgba(15, 23, 42, 0.04);
}

/* Metric labels */
div[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 500;
}

/* Metric values */
div[data-testid="stMetricValue"] {
    color: #0F172A;
    font-weight: 700;
}

/* Dataframe */
div[data-testid="stDataFrame"] {
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    overflow: hidden;
}

/* Expander */
div[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #F1F5F9;
}

/* Divider */
hr {
    border-color: #E2E8F0;
}

/* Download button */
div.stDownloadButton > button {
    border-radius: 8px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "sensor_readings_final_processed.csv"

# Nama kolom dataset
COL_A_HUMIDITY = "sensor/dhtA/kelembaban"
COL_A_TEMP = "sensor/dhtA/suhu"
COL_B_HUMIDITY = "sensor/dhtB/kelembaban"
COL_B_TEMP = "sensor/dhtB/suhu"

NUMERIC_COLUMNS = [
    COL_A_HUMIDITY,
    COL_A_TEMP,
    COL_B_HUMIDITY,
    COL_B_TEMP
]


# ==========================================
# 2. LOAD DATASET
# ==========================================

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Hanya menggunakan baris dengan timestamp
    # dan empat parameter yang lengkap
    df = df.dropna(
        subset=["timestamp"] + NUMERIC_COLUMNS
    )

    df = df.sort_values(
        "timestamp"
    ).reset_index(drop=True)

    return df


st.title("🌡️ DHT22 Sensor Comparison Dashboard")

st.markdown(
    """
    Dashboard analisis perbandingan hasil pembacaan
    sensor DHT22-A (Dinding) dan DHT22-B (Referensi).
    """
)

st.markdown("#### Penempatan dan Fungsi Sensor")

col_a, col_b = st.columns(2, gap="small")

with col_a:
    st.markdown("""
    <div style="
        background-color: #EFF6FF;
        padding: 10px 14px;
        border-radius: 8px;
        border-left: 4px solid #2563EB;
        min-height: 105px;
    ">
        <h5 style="color: #1D4ED8; margin: 0 0 6px 0;">
            DHT22-A (Dinding)
        </h5>
        <p style="color: #1E3A8A; font-size: 12px; margin: 0;">
            Mengukur suhu dan kelembapan relatif (RH)
            di area dinding berjamur yang berbatasan
            dengan kamar mandi.
        </p>
    </div>
    """, unsafe_allow_html=True)

with col_b:
    st.markdown("""
    <div style="
        background-color: #FFF7ED;
        padding: 10px 14px;
        border-radius: 8px;
        border-left: 4px solid #EA580C;
        min-height: 105px;
    ">
        <h5 style="color: #C2410C; margin: 0 0 6px 0;">
            DHT22-B (Referensi) 
        </h5>
        <p style="color: #7C2D12; font-size: 12px; margin: 0;">
            Mengukur suhu dan kelembapan relatif (RH)
            udara umum di tengah kamar sebagai pembanding.
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("")

st.divider()

if not DATA_PATH.exists():
    st.error(
        f"Dataset tidak ditemukan: {DATA_PATH}\n\n"
        "Pastikan file CSV berada di dalam folder data."
    )
    st.stop()

df = load_data(DATA_PATH)

if df.empty:
    st.error("Dataset tidak memiliki data valid untuk dianalisis.")
    st.stop()


# ==========================================
# 3. SIDEBAR FILTER
# ==========================================

st.sidebar.header("Filter Data")

min_time = df["timestamp"].min().to_pydatetime()
max_time = df["timestamp"].max().to_pydatetime()

if min_time == max_time:
    selected_range = (min_time, max_time)
    st.sidebar.info("Dataset hanya memiliki satu timestamp.")
else:
    selected_range = st.sidebar.slider(
        "Rentang Waktu",
        min_value=min_time,
        max_value=max_time,
        value=(min_time, max_time),
        format="YYYY-MM-DD HH:mm",
        help="Pilih rentang waktu pembacaan sensor yang ingin dianalisis."
    )

filtered_df = df[
    (df["timestamp"] >= pd.Timestamp(selected_range[0])) &
    (df["timestamp"] <= pd.Timestamp(selected_range[1]))
].copy()

if filtered_df.empty:
    st.warning("Tidak ada data pada rentang waktu tersebut.")
    st.stop()


# ==========================================
# 4. PERHITUNGAN STATISTIK
# ==========================================

mean_temp_a = filtered_df[COL_A_TEMP].mean()
mean_temp_b = filtered_df[COL_B_TEMP].mean()

mean_humidity_a = filtered_df[COL_A_HUMIDITY].mean()
mean_humidity_b = filtered_df[COL_B_HUMIDITY].mean()

diff_temp = mean_temp_a - mean_temp_b
diff_humidity = mean_humidity_a - mean_humidity_b


# Selisih pada setiap timestamp
filtered_df["selisih_suhu"] = (
    filtered_df[COL_A_TEMP] - filtered_df[COL_B_TEMP]
)

filtered_df["selisih_kelembapan"] = (
    filtered_df[COL_A_HUMIDITY] - filtered_df[COL_B_HUMIDITY]
)


# ==========================================
# 5. KPI SUMMARY
# ==========================================

st.subheader("Ringkasan Perbandingan Sensor")

st.caption(
    f"Menampilkan {len(filtered_df):,} timestamp "
    f"dari {len(df):,} baris data valid."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Rata-rata Suhu DHT22-A (Dinding)",
        f"{mean_temp_a:.2f} °C",
        help=(
            "Mean atau rata-rata seluruh pembacaan suhu "
            "DHT22-A (Dinding) pada rentang waktu yang dipilih."
        )
    )

with col2:
    st.metric(
        "Rata-rata Suhu DHT22-B (Referensi)",
        f"{mean_temp_b:.2f} °C",
        help=(
            "Mean atau rata-rata seluruh pembacaan suhu "
            "DHT22-B (Referensi) pada rentang waktu yang dipilih."
        )
    )

with col3:
    st.metric(
        "Selisih Rata-rata Suhu (A - B)",
        f"{diff_temp:+.2f} °C",
        help=(
            "Rata-rata suhu DHT22-A (Dinding) dikurangi rata-rata "
            "suhu DHT22-B (Referensi). Nilai positif berarti rata-rata "
            "pembacaan A lebih tinggi daripada B."
        )
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Rata-rata Kelembapan DHT22-A (Dinding)",
        f"{mean_humidity_a:.2f} %RH",
        help=(
            "Mean atau rata-rata seluruh pembacaan "
            "kelembapan relatif DHT22-A (Dinding)."
        )
    )

with col5:
    st.metric(
        "Rata-rata Kelembapan DHT22-B (Referensi)",
        f"{mean_humidity_b:.2f} %RH",
        help=(
            "Mean atau rata-rata seluruh pembacaan "
            "kelembapan relatif DHT22-B (Referensi)."
        )
    )

with col6:
    st.metric(
        "Selisih Rata-rata Kelembapan (A - B)",
        f"{diff_humidity:+.2f} %RH",
        help=(
            "Rata-rata kelembapan DHT22-A (Dinding) dikurangi "
            "rata-rata kelembapan DHT22-B (Referensi). Nilai positif "
            "berarti rata-rata pembacaan A lebih tinggi."
        )
    )

st.caption(
    "Arah selisih menggunakan rumus DHT22-A (Dinding) dikurangi DHT22-B (Referensi). "
    "Satuan selisih kelembapan adalah percentage points (%RH)."
)

st.divider()


# ==========================================
# 6. LINE CHART SUHU
# ==========================================

st.subheader("Perbandingan Suhu")

st.caption(
    "Grafik menunjukkan perubahan pembacaan suhu kedua sensor "
    "berdasarkan timestamp."
)

temp_chart = filtered_df[
    ["timestamp", COL_A_TEMP, COL_B_TEMP]
].melt(
    id_vars="timestamp",
    var_name="Sensor",
    value_name="Suhu (°C)"
)

temp_chart["Sensor"] = temp_chart["Sensor"].map({
    COL_A_TEMP: "DHT22-A (Dinding)",
    COL_B_TEMP: "DHT22-B (Referensi)"
})

fig_temp = px.line(
    temp_chart,
    x="timestamp",
    y="Suhu (°C)",
    color="Sensor",
    markers=False,
    labels={
        "timestamp": "Waktu",
        "Suhu (°C)": "Suhu (°C)",
        "Sensor": "Sensor"
    },
    title="Perubahan Suhu DHT22-A (Dinding) dan DHT22-B (Referensi) terhadap Waktu",
    color_discrete_map={
        "DHT22-A (Dinding)": "#2563EB",
        "DHT22-B (Referensi)": "#EA580C"
   }
)

fig_temp.update_layout(
    hovermode="x unified",
    legend_title="Sensor",
    xaxis_title="Waktu",
    yaxis_title="Suhu (°C)"
)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)


# ==========================================
# 7. LINE CHART KELEMBAPAN
# ==========================================

st.subheader("Perbandingan Kelembapan")

st.caption(
    "Grafik menunjukkan perubahan kelembapan relatif "
    "kedua sensor berdasarkan timestamp."
)

humidity_chart = filtered_df[
    ["timestamp", COL_A_HUMIDITY, COL_B_HUMIDITY]
].melt(
    id_vars="timestamp",
    var_name="Sensor",
    value_name="Kelembapan (%RH)"
)

humidity_chart["Sensor"] = humidity_chart["Sensor"].map({
    COL_A_HUMIDITY: "DHT22-A (Dinding)",
    COL_B_HUMIDITY: "DHT22-B (Referensi)"
})

fig_humidity = px.line(
    humidity_chart,
    x="timestamp",
    y="Kelembapan (%RH)",
    color="Sensor",
    markers=False,
    labels={
        "timestamp": "Waktu",
        "Kelembapan (%RH)": "Kelembapan (%RH)",
        "Sensor": "Sensor"
    },
    title="Perubahan Kelembapan DHT22-A (Dinding) dan DHT22-B (Referensi) terhadap Waktu",
    color_discrete_map={
            "DHT22-A (Dinding)": "#2563EB",
            "DHT22-B (Referensi)": "#EA580C"
    }
)

fig_humidity.update_layout(
    hovermode="x unified",
    legend_title="Sensor",
    xaxis_title="Waktu",
    yaxis_title="Kelembapan (%RH)"
)

st.plotly_chart(
    fig_humidity,
    use_container_width=True
)

st.divider()


# ==========================================
# 8. VISUALISASI TAMBAHAN:
#    DIFFERENCE LINE CHART
# ==========================================

st.subheader("Analisis Selisih Pembacaan Sensor")

st.markdown(
    """
    Grafik berikut memperlihatkan selisih pembacaan pada setiap
    timestamp dengan rumus **DHT22-A (Dinding) − DHT22-B (Referensi)**.
    Garis nol digunakan sebagai titik acuan perbandingan.
    """
)

# Difference chart suhu
st.markdown("**Selisih Suhu (A − B)**")

fig_diff_temp = go.Figure()

fig_diff_temp.add_trace(
    go.Scatter(
        x=filtered_df["timestamp"],
        y=filtered_df["selisih_suhu"],
        mode="lines",
        name="Selisih Suhu",
        hovertemplate=(
            "Waktu: %{x}<br>"
            "Selisih: %{y:.2f} °C"
            "<extra></extra>"
        )
    )
)

fig_diff_temp.add_hline(
    y=0,
    line_dash="dash",
    line_color="gray",
    annotation_text="Garis nol",
    annotation_position="top left"
)

fig_diff_temp.update_layout(
    title="Selisih Pembacaan Suhu DHT22-A (Dinding) dan DHT22-B (Referensi)",
    xaxis_title="Waktu",
    yaxis_title="Selisih Suhu (°C)",
    hovermode="x unified"
)

st.plotly_chart(
    fig_diff_temp,
    use_container_width=True
)

st.caption(
    "Nilai di atas nol menunjukkan pembacaan suhu A lebih tinggi. "
    "Nilai di bawah nol menunjukkan pembacaan suhu B lebih tinggi."
)

# Difference chart kelembapan
st.markdown("**Selisih Kelembapan (A − B)**")

fig_diff_humidity = go.Figure()

fig_diff_humidity.add_trace(
    go.Scatter(
        x=filtered_df["timestamp"],
        y=filtered_df["selisih_kelembapan"],
        mode="lines",
        name="Selisih Kelembapan",
        hovertemplate=(
            "Waktu: %{x}<br>"
            "Selisih: %{y:.2f} %RH"
            "<extra></extra>"
        )
    )
)

fig_diff_humidity.add_hline(
    y=0,
    line_dash="dash",
    line_color="gray",
    annotation_text="Garis nol",
    annotation_position="top left"
)

fig_diff_humidity.update_layout(
    title="Selisih Pembacaan Kelembapan DHT22-A (Dinding) dan DHT22-B (Referensi)",
    xaxis_title="Waktu",
    yaxis_title="Selisih Kelembapan (%RH)",
    hovermode="x unified"
)

st.plotly_chart(
    fig_diff_humidity,
    use_container_width=True
)

st.caption(
    "Nilai di atas nol menunjukkan pembacaan kelembapan A lebih tinggi. "
    "Nilai di bawah nol menunjukkan pembacaan kelembapan B lebih tinggi."
)

st.divider()


# ==========================================
# 9. VISUALISASI TAMBAHAN:
#    GROUPED BAR CHART RATA-RATA
# ==========================================

st.subheader("Perbandingan Rata-rata Pembacaan")

st.markdown(
    """
    Grafik batang berikut membandingkan nilai rata-rata
    pembacaan DHT22-A (Dinding) dan DHT22-B (Referensi) secara langsung.
    """
)

bar_col1, bar_col2 = st.columns(2)

with bar_col1:
    mean_temp_data = pd.DataFrame({
        "Sensor": ["DHT22-A (Dinding)", "DHT22-B (Referensi)"],
        "Rata-rata Suhu (°C)": [
            mean_temp_a,
            mean_temp_b
        ]
    })

    fig_mean_temp = px.bar(
        mean_temp_data,
        x="Sensor",
        y="Rata-rata Suhu (°C)",
        color="Sensor",
        text_auto=".2f",
        title="Rata-rata Suhu",
        color_discrete_map={
            "DHT22-A (Dinding)": "#1B5DEC",
            "DHT22-B (Referensi)": "#EA580C"
        }
    )

    fig_mean_temp.update_layout(
        yaxis_title="Suhu (°C)",
        xaxis_title="Sensor",
        showlegend=False
    )

    st.plotly_chart(
        fig_mean_temp,
        use_container_width=True
    )

with bar_col2:
    mean_humidity_data = pd.DataFrame({
        "Sensor": ["DHT22-A (Dinding)", "DHT22-B (Referensi)"],
        "Rata-rata Kelembapan (%RH)": [
            mean_humidity_a,
            mean_humidity_b
        ]
    })

    fig_mean_humidity = px.bar(
        mean_humidity_data,
        x="Sensor",
        y="Rata-rata Kelembapan (%RH)",
        color="Sensor",
        text_auto=".2f",
        title="Rata-rata Kelembapan",
        color_discrete_map={
            "DHT22-A (Dinding)": "#1F61F0",
            "DHT22-B (Referensi)": "#EA580C"
        }
    )

    fig_mean_humidity.update_layout(
        yaxis_title="Kelembapan (%RH)",
        xaxis_title="Sensor",
        showlegend=False
    )

    st.plotly_chart(
        fig_mean_humidity,
        use_container_width=True
    )

st.divider()


# ==========================================
# 10. TABEL STATISTIK DESKRIPTIF
# ==========================================

st.subheader("Statistik Deskriptif")

st.caption(
    "Statistik deskriptif digunakan untuk menggambarkan "
    "karakteristik pembacaan masing-masing sensor."
)

statistics = pd.DataFrame({
    "Parameter": [
        "Suhu DHT22-A (Dinding)",
        "Suhu DHT22-B (Referensi)",
        "Kelembapan DHT22-A (Dinding)",
        "Kelembapan DHT22-B (Referensi)"
    ],
    "Mean": [
        filtered_df[COL_A_TEMP].mean(),
        filtered_df[COL_B_TEMP].mean(),
        filtered_df[COL_A_HUMIDITY].mean(),
        filtered_df[COL_B_HUMIDITY].mean()
    ],
    "Standard Deviation": [
        filtered_df[COL_A_TEMP].std(),
        filtered_df[COL_B_TEMP].std(),
        filtered_df[COL_A_HUMIDITY].std(),
        filtered_df[COL_B_HUMIDITY].std()
    ],
    "Minimum": [
        filtered_df[COL_A_TEMP].min(),
        filtered_df[COL_B_TEMP].min(),
        filtered_df[COL_A_HUMIDITY].min(),
        filtered_df[COL_B_HUMIDITY].min()
    ],
    "Maximum": [
        filtered_df[COL_A_TEMP].max(),
        filtered_df[COL_B_TEMP].max(),
        filtered_df[COL_A_HUMIDITY].max(),
        filtered_df[COL_B_HUMIDITY].max()
    ]
})

st.dataframe(
    statistics.round(2),
    use_container_width=True,
    hide_index=True,
    column_config={
        "Parameter": st.column_config.TextColumn(
            "Parameter",
            help="Variabel pengukuran dan sensor yang dianalisis."
        ),
        "Mean": st.column_config.NumberColumn(
            "Mean",
            help="Rata-rata seluruh pembacaan.",
            format="%.2f"
        ),
        "Standard Deviation": st.column_config.NumberColumn(
            "Standard Deviation",
            help="Tingkat penyebaran nilai pembacaan terhadap rata-rata.",
            format="%.2f"
        ),
        "Minimum": st.column_config.NumberColumn(
            "Minimum",
            help="Nilai pembacaan terendah.",
            format="%.2f"
        ),
        "Maximum": st.column_config.NumberColumn(
            "Maximum",
            help="Nilai pembacaan tertinggi.",
            format="%.2f"
        )
    }
)

# Tabel ringkasan selisih rata-rata
st.markdown("**Ringkasan Selisih Rata-rata**")

comparison_summary = pd.DataFrame({
    "Parameter": ["Suhu", "Kelembapan"],
    "Rata-rata DHT22-A (Dinding)": [
        mean_temp_a,
        mean_humidity_a
    ],
    "Rata-rata DHT22-B (Referensi)": [
        mean_temp_b,
        mean_humidity_b
    ],
    "Selisih (A - B)": [
        diff_temp,
        diff_humidity
    ],
    "Satuan": ["°C", "%RH"]
})

st.dataframe(
    comparison_summary.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()


# ==========================================
# 11. CATATAN METODOLOGI
# ==========================================

st.subheader("Catatan Metodologi")

with st.expander(
    "ℹ️ Lihat metodologi, definisi variabel, dan batasan analisis"
):

    st.markdown(
        """
        ### 1. Sumber Data

        Data diperoleh dari dua sensor DHT22, yaitu DHT22-A
        dan DHT22-B. Kedua sensor digunakan untuk membaca
        suhu dan kelembapan relatif, kemudian data dikirim
        melalui ESP32 menggunakan komunikasi MQTT.

        ### 2. Preprocessing Data

        Tahapan preprocessing yang diterapkan meliputi:

        - Penggabungan pembacaan sensor berdasarkan timestamp.
        - Perataan pembacaan berulang pada timestamp dan
          parameter yang sama.
        - Pengeluaran nilai nol yang terindikasi sebagai
          anomali dari analisis.
        - Penggunaan timestamp dengan empat parameter
          pengukuran yang lengkap.

        Nilai nol dikeluarkan karena terindikasi sebagai
        anomali pada data. Namun, penyebab munculnya nilai
        tersebut tidak dapat dipastikan dari data yang tersedia.

        ### 3. Jumlah Data Analisis

        Analisis utama menggunakan timestamp yang memiliki
        pembacaan lengkap dari kedua sensor, yaitu suhu dan
        kelembapan DHT22-A serta DHT22-B.

        Jumlah data dapat berubah mengikuti rentang waktu
        yang dipilih melalui filter dashboard.

        ### 4. Definisi Variabel

        | Variabel | Definisi |
        |---|---|
        | Suhu | Hasil pembacaan temperatur oleh sensor DHT22, dalam °C. |
        | Kelembapan | Hasil pembacaan kelembapan relatif, dalam %RH. |
        | Timestamp | Waktu pencatatan/penerimaan data oleh Node-RED. |
        | Mean | Nilai rata-rata pembacaan. |
        | Standard Deviation | Ukuran penyebaran nilai terhadap rata-rata. |
        | Minimum | Nilai terendah dalam data. |
        | Maximum | Nilai tertinggi dalam data. |

        ### 5. Perhitungan Selisih

        Selisih rata-rata dihitung dengan rumus:

        **Selisih = Mean DHT22-A − Mean DHT22-B**

        - Nilai positif: rata-rata pembacaan DHT22-A lebih tinggi.
        - Nilai negatif: rata-rata pembacaan DHT22-B lebih tinggi.
        - Nilai nol: kedua sensor memiliki rata-rata yang sama.

        Selisih kelembapan dinyatakan dalam percentage points
        (%RH), bukan persentase relatif.

        ### 6. Batasan Analisis

        Analisis ini bertujuan membandingkan hasil pembacaan
        dua sensor, bukan menentukan sensor mana yang lebih akurat.

        Penentuan akurasi memerlukan alat ukur referensi
        atau sensor yang telah dikalibrasi.

        Selain itu, timestamp yang digunakan merupakan waktu
        pencatatan/penerimaan data oleh Node-RED, bukan
        timestamp pengukuran langsung dari ESP32.
        """
    )

st.divider()


# ==========================================
# 12. DATASET DAN DOWNLOAD
# ==========================================

st.subheader("Data Hasil Preprocessing")

st.caption(
    f"Menampilkan {len(filtered_df):,} baris data "
    "sesuai rentang waktu yang dipilih."
)

# Kolom tambahan selisih tidak ditampilkan di tabel utama
display_columns = [
    "timestamp",
    COL_A_HUMIDITY,
    COL_A_TEMP,
    COL_B_HUMIDITY,
    COL_B_TEMP
]

st.dataframe(
    filtered_df[display_columns],
    use_container_width=True,
    hide_index=True,
    column_config={
        "timestamp": st.column_config.DatetimeColumn(
            "Timestamp",
            format="YYYY-MM-DD HH:mm:ss",
            help="Waktu pencatatan/penerimaan data."
        ),
        COL_A_HUMIDITY: st.column_config.NumberColumn(
            "DHT-A Kelembapan (%RH)",
            format="%.2f",
            help="Pembacaan kelembapan relatif sensor DHT22-A."
        ),
        COL_A_TEMP: st.column_config.NumberColumn(
            "DHT-A Suhu (°C)",
            format="%.2f",
            help="Pembacaan suhu sensor DHT22-A."
        ),
        COL_B_HUMIDITY: st.column_config.NumberColumn(
            "DHT-B Kelembapan (%RH)",
            format="%.2f",
            help="Pembacaan kelembapan relatif sensor DHT22-B."
        ),
        COL_B_TEMP: st.column_config.NumberColumn(
            "DHT-B Suhu (°C)",
            format="%.2f",
            help="Pembacaan suhu sensor DHT22-B."
        )
    }
)

csv_data = filtered_df[display_columns].to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Data CSV",
    data=csv_data,
    file_name="sensor_readings_filtered.csv",
    mime="text/csv",
    help="Unduh data hasil preprocessing sesuai filter waktu."
)


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "DHT22 Sensor Comparison Dashboard | "
    "Analisis perbandingan pembacaan sensor suhu dan kelembapan."
)
