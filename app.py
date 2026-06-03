import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Dashboard Data Gempa", page_icon="🌍", layout="wide")

st.title("🌍 Dashboard Analisis Data Gempa (2025-2026)")
st.markdown("Dashboard ini menampilkan visualisasi data gempa bumi berdasarkan file data excel yang diunggah.")

@st.cache_data
def load_data():
    try:
        df = pd.read_excel('data_gempa_2025_2026_final.xlsx')
        return df
    except Exception as e:
        st.error(f"Gagal memuat data: {e}")
        return None

df = load_data()

if df is not None:
    st.sidebar.header("Opsi Filter & Pengaturan")
    st.sidebar.info("Gunakan sidebar ini untuk menambahkan filter di masa mendatang jika diperlukan.")

    # Menampilkan Data Mentah
    st.subheader("📋 Data Mentah")
    with st.expander("Klik untuk melihat data tabel"):
        st.dataframe(df)

    # Identifikasi kolom yang mungkin (karena format data belum diketahui secara pasti)
    # Kami mencoba mencocokkan beberapa nama kolom umum
    cols = [c.lower() for c in df.columns]
    
    # Mencari kolom Magnitudo
    mag_col = None
    for c in df.columns:
        if any(keyword in c.lower() for keyword in ['mag', 'magnitudo']):
            mag_col = c
            break
            
    # Mencari kolom Kedalaman
    depth_col = None
    for c in df.columns:
        if any(keyword in c.lower() for keyword in ['kedalaman', 'depth']):
            depth_col = c
            break

    # KPI Metrics
    st.markdown("---")
    st.subheader("📊 Indikator Utama")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Gempa", f"{len(df)} Kejadian")
        
    with col2:
        if mag_col:
            st.metric("Magnitudo Maksimum", f"{df[mag_col].max()}")
        else:
            st.metric("Magnitudo Maksimum", "N/A")
            
    with col3:
        if depth_col:
            st.metric("Kedalaman Rata-rata", f"{df[depth_col].mean():.2f} km")
        else:
            st.metric("Kedalaman Rata-rata", "N/A")

    st.markdown("---")
    st.subheader("🗺️ Peta Persebaran Gempa")
    
    # Mencari Lintang dan Bujur
    lat_col = next((c for c in df.columns if any(k in c.lower() for k in ['lat', 'lintang'])), None)
    lon_col = next((c for c in df.columns if any(k in c.lower() for k in ['lon', 'bujur'])), None)
    
    if lat_col and lon_col:
        # Menggunakan Plotly untuk peta
        try:
            fig_map = px.scatter_mapbox(
                df, 
                lat=lat_col, 
                lon=lon_col, 
                hover_name=df.columns[0],
                color=mag_col if mag_col else None,
                size=mag_col if mag_col else None,
                color_continuous_scale=px.colors.cyclical.IceFire, 
                size_max=15, 
                zoom=3,
                mapbox_style="carto-positron",
                title="Peta Titik Gempa"
            )
            st.plotly_chart(fig_map, use_container_width=True)
        except Exception as e:
            st.warning(f"Gagal memuat peta interaktif: {e}")
            st.map(df.rename(columns={lat_col: 'latitude', lon_col: 'longitude'}))
    else:
        st.info("Tidak dapat menemukan kolom koordinat (Lintang/Bujur) di dataset untuk membuat peta.")

    st.markdown("---")
    st.subheader("📈 Analisis Grafik")
    
    if mag_col:
        fig_hist = px.histogram(df, x=mag_col, nbins=20, title="Distribusi Magnitudo Gempa", color_discrete_sequence=['#ef553b'])
        st.plotly_chart(fig_hist, use_container_width=True)
    else:
        st.info("Tidak dapat menemukan kolom Magnitudo untuk grafik distribusi.")
        
else:
    st.warning("Data tidak tersedia atau file tidak ditemukan.")
