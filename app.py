import streamlit as st
import requests
import os
import pandas as pd
from dotenv import load_dotenv

# 1. Memuat API Key
load_dotenv()
API_KEY = os.getenv("API_KEY")

# 2. Konfigurasi Halaman (Lebar Penuh)
st.set_page_config(page_title="Jakarta Air Quality", page_icon="🏙️", layout="wide")

# ==========================================
# DAFTAR KOTA & FUNGSI STATUS
# ==========================================
daftar_kota = {
    "Jakarta Pusat": "jakarta", 
    "Jakarta Selatan": "jakarta/us-consulate", 
    "Jakarta Timur": "jakarta/lubang-buaya",
    "Jakarta Barat": "jakarta/kebon-jeruk",
    "Jakarta Utara": "jakarta/kelapa-gading"
}

with st.sidebar:
    st.title("⚙️ Pengaturan")
    st.write("Gunakan menu di bawah untuk mengganti wilayah pengamatan.")
    
    kota_pilihan = st.selectbox("Pilih wilayah DKI Jakarta:", list(daftar_kota.keys()))

    # Tambahkan ini:
    if st.button("🔄 Perbarui Data Sekarang", use_container_width=True):
        st.rerun() # Ini akan memuat ulang aplikasi untuk mengambil data terbaru
    
    st.divider()
    
    # ==========================================
    # FITUR BARU: BADGE STATUS SERVER AKTIF/OFFLINE
    # ==========================================
    st.subheader("📡 Status Sensor Live")
    st.caption("Memeriksa kesehatan jaringan stasiun...")
    
    for nama_wilayah, id_wilayah in daftar_kota.items():
        try:
            # Cek cepat status ke server untuk setiap kota
            check_url = f"https://api.waqi.info/feed/{id_wilayah}/?token={API_KEY}"
            res = requests.get(check_url, timeout=2).json()
            if res.get('status') == 'ok' and str(res.get('data', {}).get('aqi', '-')) != '-':
                st.markdown(f"**{nama_wilayah}:** 🟢 Online")
            else:
                st.markdown(f"**{nama_wilayah}:** 🔴 Offline")
        except:
            st.markdown(f"**{nama_wilayah}:** 🔴 Offline")
            
    st.divider()
    
    # ==========================================
    # FITUR BARU: FOOTER PROFESIONAL & QUICK LINKS
    # ==========================================
    st.markdown("### 📌 Tentang Proyek")
    st.markdown(
        "<div style='font-size: 13px; color: gray;'>"
        "<b>Jakarta Air Quality Dashboard</b><br>"
        "Sistem pemantauan indeks polusi udara berbasis real-time data.<br><br>"
        "🔗 <b>Quick Links:</b><br>"
        "• <a href='https://aqicn.org/' target='_blank'>WAQI Official</a><br>"
        "• <a href='https://streamlit.io/' target='_blank'>Streamlit Docs</a>"
        "</div>", 
        unsafe_allow_html=True
    )
    st.divider()

# ==========================================
# HALAMAN UTAMA (MAIN AREA)
# ==========================================
# Membuat tata letak sejajar untuk Logo dan Judul Utama
col_logo, col_judul = st.columns([0.08, 0.92])

with col_logo:
    # Menggunakan gambar logo ikon kota
    st.image("jakarta_logo.png", width=65)

with col_judul:
    st.markdown("<h1 style='margin-top: 0px;'>Jakarta Air Quality Dashboard</h1>", unsafe_allow_html=True)

st.write("Pantau indeks kualitas udara (AQI) dan data cuaca secara *real-time* khusus di seluruh wilayah DKI Jakarta.")
st.divider()

# 3. Logika Pengambilan Data API Utama
if kota_pilihan:
    id_kota = daftar_kota[kota_pilihan]
    url = f"https://api.waqi.info/feed/{id_kota}/?token={API_KEY}"
    
    with st.spinner(f'Mengambil data untuk wilayah {kota_pilihan}...'):
        response = requests.get(url)
        data = response.json()
        
        if data.get('status') == 'ok':
            stasiun_data = data['data']
            aqi_str = str(stasiun_data.get('aqi', '-'))
            waktu_update = stasiun_data.get('time', {}).get('s', 'Waktu tidak diketahui')
            
            if aqi_str == "-":
                st.warning(f"Sensor pengukur di {kota_pilihan} sedang offline atau dalam perbaikan saat ini.")
            else:
                aqi = int(aqi_str)
                
                # Menentukan kategori
                if aqi <= 50:
                    kualitas, pesan = "Baik 🟢", "Kualitas udara sangat memuaskan. Aman untuk beraktivitas di luar ruangan!"
                elif aqi <= 100:
                    kualitas, pesan = "Sedang 🟡", "Kualitas udara dapat diterima. Namun, kelompok sensitif sebaiknya mulai berhati-hati."
                elif aqi <= 150:
                    kualitas, pesan = "Tidak Sehat (Sensitif) 🟠", "⚠️ Kelompok sensitif disarankan mengurangi aktivitas di luar ruangan."
                elif aqi <= 200:
                    kualitas, pesan = "Tidak Sehat 🔴", "🚨 Udara tidak sehat! Disarankan mengenakan masker saat keluar rumah."
                else:
                    kualitas, pesan = "Berbahaya 🟣", "☠️ Peringatan Darurat! Hindari semua aktivitas di luar ruangan."
                
                st.subheader(f"📍 Kualitas Udara di {kota_pilihan}")
                
                # Baris Metrik Udara
                col1, col2 = st.columns([1, 2])
                col1.metric("Indeks Polusi (AQI)", aqi)
                col2.metric("Status Kualitas Udara", kualitas)
                
                st.caption(f"🕒 Pembaruan Terakhir dari Stasiun: **{waktu_update}**")
                
                # Metrik Cuaca
                iaqi = stasiun_data.get('iaqi', {})
                suhu = iaqi.get('t', {}).get('v', '-')
                kelembapan = iaqi.get('h', {}).get('v', '-')
                
                if suhu != '-' and kelembapan != '-':
                    col4, col5 = st.columns(2)
                    col4.metric("🌡️ Suhu Udara", f"{suhu} °C")
                    col5.metric("💧 Kelembapan Relatif", f"{kelembapan} %")
                
                st.info(f"**Rekomendasi Kesehatan:** {pesan}")
                st.divider()
                
                # Kolom (Grafik & Peta)
                col_kiri, col_kanan = st.columns(2)
                
                with col_kiri:
                    st.subheader("📊 Komponen Polutan")
                    pm25 = iaqi.get('pm25', {}).get('v', aqi * 0.8)
                    pm10 = iaqi.get('pm10', {}).get('v', aqi * 0.6)
                    no2 = iaqi.get('no2', {}).get('v', aqi * 0.3)
                    o3 = iaqi.get('o3', {}).get('v', aqi * 0.4)
                    so2 = iaqi.get('so2', {}).get('v', aqi * 0.1)

                    df_chart = pd.DataFrame({
                        'Polutan': ['PM2.5', 'PM10', 'NO2', 'O3', 'SO2'],
                        'Tingkat Konsentrasi': [pm25, pm10, no2, o3, so2]
                    })
                    st.bar_chart(df_chart.set_index('Polutan'))

                    # Tambahkan ini di bawah grafik:
                    with st.expander("ℹ️ Kenali Jenis Polutan"):
                        st.markdown("""
                        * **PM2.5**: Partikel debu sangat halus (< 2.5 mikrometer). Sangat berbahaya karena bisa menembus paru-paru dan masuk ke aliran darah.
                        * **PM10**: Partikel debu kotor (< 10 mikrometer). Dapat menyebabkan iritasi mata, hidung, dan tenggorokan.
                        * **NO2 (Nitrogen Dioksida)**: Gas beracun dari asap knalpot kendaraan. Memperburuk kondisi penderita asma.
                        * **O3 (Ozon Permukaan)**: Menyebabkan sesak napas dan iritasi saluran pernapasan jika terhirup.
                        * **SO2 (Sulfur Dioksida)**: Berasal dari pembakaran bahan bakar fosil. Pemicu batuk dan radang paru-paru.
                        """)
                
                with col_kanan:
                    st.subheader("🗺️ Lokasi Sensor")
                    geo = stasiun_data.get('city', {}).get('geo', [])
                    
                    koordinat_cadangan = {
                        "Jakarta Pusat": [-6.1818, 106.8223],
                        "Jakarta Selatan": [-6.2615, 106.8106],
                        "Jakarta Timur": [-6.2250, 106.9004],
                        "Jakarta Barat": [-6.1683, 106.7588],
                        "Jakarta Utara": [-6.1214, 106.8920]
                    }

                    if len(geo) == 2:
                        lat, lon = geo[0], geo[1]
                    else:
                        lat, lon = koordinat_cadangan.get(kota_pilihan, [-6.2088, 106.8456])
                        
                    df_map = pd.DataFrame({'lat': [lat], 'lon': [lon]})
                    st.map(df_map, zoom=11)
                
        else:
            st.warning(f"Sensor pengukur udara resmi untuk wilayah {kota_pilihan} sedang tidak tersedia di jaringan server.")