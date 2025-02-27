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
    df_rfm = pd.read_csv('df_rfm.csv')
    all_data = pd.read_csv('all_data.csv')
    return df_rfm, all_data


# Memuat data
df_rfm, all_data = load_data()

# Menambahkan kolom waktu untuk analisis bulanan
all_data['timestamp'] = pd.to_datetime(all_data[['year', 'month', 'day', 'hour']])
all_data['month'] = all_data['timestamp'].dt.month


# **1. Korelasi Antar Variabel Numerik**
st.header("1. Korelasi Antar Variabel Numerik")
correlation_matrix = all_data[['PM2.5', 'PM10', 'SO2', 'NO2', 'CO', 'O3', 'TEMP', 'PRES', 'DEWP', 'RAIN', 'WSPM']].corr()
plt.figure(figsize=(12, 8))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt='.2f', linewidths=0.5)
plt.title('Korelasi Antar Variabel')
st.pyplot(plt)

# **2. Analisis PM2.5 Bulanan**
st.header("2. Analisis PM2.5 Bulanan")
monthly_avg_pm25 = all_data.groupby('month')['PM2.5'].mean()
plt.figure(figsize=(10, 6))
monthly_avg_pm25.plot(kind='bar', color='skyblue')
plt.title('Rata-Rata PM2.5 per Bulan')
plt.xlabel('Bulan')
plt.ylabel('PM2.5 (µg/m³)')
plt.xticks(rotation=45)
st.pyplot(plt)

# **3. Pengaruh Faktor Lingkungan**
st.header("3. Pengaruh Faktor Lingkungan terhadap Kualitas Udara")

# Korelasi antara PM2.5 dan Suhu
st.subheader("Hubungan antara PM2.5 dan Suhu")
plt.figure(figsize=(10, 6))
sns.scatterplot(x='TEMP', y='PM2.5', data=all_data, color='orange')
plt.title('Hubungan antara PM2.5 dan Suhu')
plt.xlabel('Suhu (TEMP) - C°')
plt.ylabel('PM2.5 (µg/m³)')
st.pyplot(plt)

# Korelasi antara PM2.5 dan Kelembapan
st.subheader("Hubungan antara PM2.5 dan Kelembapan")
plt.figure(figsize=(10, 6))
sns.scatterplot(x='DEWP', y='PM2.5', data=all_data, color='blue')
plt.title('Hubungan antara PM2.5 dan Kelembapan')
plt.xlabel('Kelembapan (DEWP) - C°')
plt.ylabel('PM2.5 (µg/m³)')
st.pyplot(plt)

# **4. Visualisasi Geospasial**
st.header("4. Visualisasi Geospasial Kualitas Udara")

# Koordinat dummy untuk setiap stasiun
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

# Dummy average PM2.5 values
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

# **5. Clustering dengan Binning**
st.header("5. Clustering dengan Binning")

# Tentukan batas bin PM2.5
bins = [0, 50, 150, 500]
labels = ['Rendah', 'Sedang', 'Tinggi']

# Membuat kategori berdasarkan binning
all_data['PM2.5_Category'] = pd.cut(all_data['PM2.5'], bins=bins, labels=labels)

# Visualisasi kategori
st.subheader("Distribusi Kategori PM2.5")
category_counts = all_data['PM2.5_Category'].value_counts()

plt.figure(figsize=(10, 6))
category_counts.plot(kind='bar', color='purple')
plt.title('Distribusi Kategori PM2.5')
plt.xlabel('Kategori')
plt.ylabel('Jumlah Stasiun')
plt.tight_layout()
st.pyplot(plt)

# **6. RFM Analisis**
st.header("6. RFM untuk Analisis Cuaca")

# Menampilkan tabel RFM
st.subheader("Tabel RFM")
st.dataframe(df_rfm)

# Visualisasi Frequency
st.subheader("Distribusi Frequency")
plt.figure(figsize=(10, 6))
sns.histplot(df_rfm['Frequency'], kde=True, bins=20, color='blue')
plt.title("Distribusi Frequency")
st.pyplot(plt)

# Visualisasi Monetary
st.subheader("Distribusi Monetary (PM2.5)")
plt.figure(figsize=(10, 6))
sns.histplot(df_rfm['Monetary'], kde=True, bins=20, color='green')
plt.title("Distribusi Monetary (PM2.5)")
st.pyplot(plt)
