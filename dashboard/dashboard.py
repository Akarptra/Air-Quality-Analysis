import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import folium
from streamlit_folium import st_folium

# Judul Dashboard
st.title("Dashboard Analisis Kualitas Udara")
st.subheader("© 2025 Dashboard Analisis Kualitas Udara. Dibuat oleh Raka Putra Pratidina.")

# Fungsi untuk memuat data menggunakan st.cache_data
@st.cache_data
def load_data():
    df_rfm = pd.read_csv('dashboard/df_rfm.csv')
    all_data = pd.read_csv('dashboard/all_data.csv')
    all_data['timestamp'] = pd.to_datetime(all_data[['year', 'month', 'day', 'hour']])
    return df_rfm, all_data

# Memuat data
df_rfm, all_data = load_data()

# Sidebar untuk Filter Interaktif
st.sidebar.header("🔍 Filter Data")
start_date = st.sidebar.date_input("Pilih Tanggal Awal", all_data['timestamp'].min().date())
end_date = st.sidebar.date_input("Pilih Tanggal Akhir", all_data['timestamp'].max().date())

# Pilihan Stasiun
stations = all_data['station'].unique()
selected_stations = st.sidebar.multiselect("Pilih Stasiun", stations, default=stations)



# Terapkan filter
filtered_data = all_data[
    (all_data['timestamp'].dt.date >= start_date) &
    (all_data['timestamp'].dt.date <= end_date) &
    (all_data['station'].isin(selected_stations))
]


# **2. Analisis PM2.5 Bulanan**

# Dropdown untuk memilih polutan
selected_polutant = st.selectbox(
    "Pilih polutan untuk analisis bulanan:",
    ['PM2.5', 'PM10', 'SO2', 'NO2', 'CO', 'O3']
)

# Filter data berdasarkan polutan yang dipilih
st.header(f"📅 1. Analisis {selected_polutant} Bulanan")

# Agregasi rata-rata per bulan
monthly_avg = filtered_data.groupby(filtered_data['timestamp'].dt.month)[selected_polutant].mean()

# Visualisasi
plt.figure(figsize=(10, 6))
monthly_avg.plot(kind='bar', color='skyblue')
plt.title(f'Rata-Rata {selected_polutant} per Bulan')
plt.xlabel('Bulan')
plt.ylabel(f'{selected_polutant} (µg/m³)')
plt.xticks(rotation=45)
st.pyplot(plt)


# **3. Pengaruh Faktor Lingkungan**
st.header("🌡️ 2. Pengaruh Faktor Lingkungan terhadap Kualitas Udara")

# Pilihan variabel lingkungan dengan key unik
environment_vars = ['TEMP', 'DEWP', 'PRES', 'RAIN', 'WSPM']
selected_env_var = st.selectbox("Pilih Faktor Lingkungan", environment_vars, index=0, key="env_var_select")

# Pilihan jenis polutan dengan key unik
polutants = ['PM2.5', 'PM10', 'SO2', 'NO2', 'CO', 'O3']
selected_polutant = st.selectbox("Pilih Polutan", polutants, index=0, key="polutant_select")

# Scatter plot interaktif
st.subheader(f"Hubungan antara {selected_polutant} dan {selected_env_var}")
plt.figure(figsize=(10, 6))
sns.scatterplot(x=selected_env_var, y=selected_polutant, data=filtered_data)
plt.title(f'Hubungan antara {selected_polutant} dan {selected_env_var}')
plt.xlabel(f'{selected_env_var} (satuan masing-masing)')
plt.ylabel(f'{selected_polutant} (µg/m³)')
st.pyplot(plt)



# **4. Visualisasi Geospasial**
st.header("4. Visualisasi Geospasial Kualitas Udara")

# Pilihan Stasiun
stations = all_data['station'].unique()
# selected_stations = st.sidebar.multiselect("Pilih Stasiun", stations, default=stations)

# Filter data berdasarkan stasiun yang dipilih
filtered_data_geo = all_data[all_data['station'].isin(selected_stations)]

# Koordinat untuk setiap stasiun
coordinates = {
    'Changping': [39.92, 116.34],
    'Guanyuan': [39.92, 116.45],
    'Tiantan': [39.88, 116.40],
    'Wanliu': [39.98, 116.35],
    'Wanshouxigong': [39.85, 116.39],
    'Aotizhongxin': [39.97, 116.33],
    'Dingling': [40.0, 116.34],
    'Dongsi': [39.93, 116.43],
    'Gucheng': [39.95, 116.42],
    'Huairou': [40.3, 116.6],
    'Nongzhanguan': [40.1, 116.4],
    'Shunyi': [40.13, 116.67]
}

average_pm25_cleaned = {
    'Changping': 70.74,
    'Guanyuan': 82.44,
    'Tiantan': 81.64,
    'Wanliu': 83.06,
    'Wanshouxigong': 84.42,
    'Aotizhongxin': 82.04,
    'Dingling': 65.74,
    'Dongsi': 85.52,
    'Gucheng': 83.32,
    'Huairou': 69.22,
    'Nongzhanguan': 84.30,
    'Shunyi': 78.85
}

# Menghitung rata-rata PM2.5 untuk setiap stasiun yang dipilih
average_pm25 = filtered_data_geo.groupby('station')['PM2.5'].mean().to_dict()

# Membuat peta
m = folium.Map(location=[39.9, 116.4], zoom_start=12, tiles='CartoDB positron')

# Fungsi untuk menentukan warna berdasarkan PM2.5
def get_pm25_color(pm25):
    if pm25 <= 12:
        return 'green'
    elif pm25 <= 35.4:
        return 'blue'
    elif pm25 <= 55.4:
        return 'orange'
    elif pm25 <= 75:
        return 'red'
    elif pm25 <= 100:
        return 'purple'
    else:
        return 'darkred'

# Menambahkan marker untuk setiap stasiun yang dipilih
for station in selected_stations:
    if station in coordinates:
        avg_pm25 = average_pm25.get(station, 0)  # Menggunakan hasil rata-rata yang dihitung dari dataset
        color = get_pm25_color(avg_pm25)
        folium.Marker(
            location=coordinates[station],
            popup=f'{station}\nRata-rata PM2.5: {avg_pm25:.2f} µg/m³',
            icon=folium.Icon(color=color)
        ).add_to(m)



# Fungsi untuk menentukan warna berdasarkan PM2.5
def get_pm25_color(pm25):
    if pm25 <= 12:
        return 'green'
    elif pm25 <= 35.4:
        return 'blue'
    elif pm25 <= 55.4:
        return 'orange'
    elif pm25 <= 75:
        return 'red'
    elif pm25 <= 100:
        return 'purple'
    else:
        return 'darkred'

# Menambahkan marker untuk setiap stasiun
for station, coords in coordinates.items():
    avg_pm25 = average_pm25_cleaned.get(station, 0)
    color = get_pm25_color(avg_pm25)
    folium.Marker(
        location=coords,
        popup=f'{station}\nRata-rata PM2.5: {avg_pm25:.2f} µg/m³',
        icon=folium.Icon(color=color)
    ).add_to(m)

# Menampilkan peta
st_folium(m, width=700, height=500)


# **6. Clustering dengan Binning**
st.header("🔬 5. Clustering dengan Binning")

bins = [0, 50, 150, 500]
labels = ['Rendah', 'Sedang', 'Tinggi']
filtered_data['PM2.5_Category'] = pd.cut(filtered_data['PM2.5'], bins=bins, labels=labels)

st.subheader("Distribusi Kategori PM2.5")
category_counts = filtered_data['PM2.5_Category'].value_counts()
plt.figure(figsize=(10, 6))
category_counts.plot(kind='bar', color='purple')
plt.title('Distribusi Kategori PM2.5')
plt.xlabel('Kategori')
plt.ylabel('Jumlah Stasiun')
plt.tight_layout()
st.pyplot(plt)

# **6. RFM Analisis**
st.header("📈 6. RFM untuk Analisis Cuaca di Districs")

# Menambahkan Select Box untuk memilih stasiun
selected_station_rfm = st.selectbox("Pilih Stasiun untuk Analisis RFM:", df_rfm['station'].unique())

# Filter data berdasarkan stasiun yang dipilih
df_rfm_filtered = df_rfm[df_rfm['station'] == selected_station_rfm]

st.subheader("Tabel RFM")
st.dataframe(df_rfm_filtered)

st.subheader("Distribusi Frequency")
plt.figure(figsize=(10, 6))
sns.histplot(df_rfm_filtered['Frequency'], kde=True, bins=20, color='blue')
plt.title(f"Distribusi Frequency - {selected_station_rfm}")
st.pyplot(plt)

st.subheader("Distribusi Monetary (PM2.5)")
plt.figure(figsize=(10, 6))
sns.histplot(df_rfm_filtered['Monetary'], kde=True, bins=20, color='green')
plt.title(f"Distribusi Monetary (PM2.5) - {selected_station_rfm}")
st.pyplot(plt)
