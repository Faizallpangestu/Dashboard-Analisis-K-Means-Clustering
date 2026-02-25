import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Konfigurasi Halaman
st.set_page_config(page_title="Dashboard Audit Indomaret", layout="wide")

# Path file
current_dir = os.path.dirname(os.path.abspath(__file__))
file_ai = os.path.join(current_dir, "..", "hasil_clustering_ai.csv")
file_tren = os.path.join(current_dir, "..", "data_audit_bersih.csv")

st.title("Analisis Pola Kehilangan Stok Barang Menggunakan Teknik Data Mining Clustering untuk Optimalisasi Pengawasan Inventaris pada Indomaret FRESH MEKARSARI RAYA CAB.PURWAKARTA")
st.markdown("Integrasi Data Audit dengan Algoritma **K-Means Clustering**")

if os.path.exists(file_ai) and os.path.exists(file_tren):
    # Load Data
    df = pd.read_csv(file_ai)
    df_raw = pd.read_csv(file_tren)

    # --- SIDEBAR (Filter) ---
    st.sidebar.header("Filter Navigasi")
    risiko = st.sidebar.multiselect("Pilih Tingkat Risiko:", 
                                     options=df['Tingkat_Risiko'].unique(),
                                     default=df['Tingkat_Risiko'].unique())
    df_filtered = df[df['Tingkat_Risiko'].isin(risiko)]

    # --- ROW 1: Metrik Utama ---
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Jenis Barang", len(df_filtered))
    col2.metric("Total Unit Selisih", f"{int(df_filtered['Total_Unit_Hilang'].sum()):,}")
    col3.metric("Barang High Risk", len(df[df['Tingkat_Risiko'] == 'High Risk (Sangat Rawan)']))
    col4.metric("Rata-rata Selisih", f"{int(df_filtered['Total_Unit_Hilang'].mean()):,}")

    st.divider()

    # --- ROW 2: Pie Chart & Tren ---
    col_pie, col_trend = st.columns(2)

    with col_pie:
        st.subheader("🍩 Proporsi Nilai Kerugian (Unit)")
        fig_pie = px.pie(df_filtered, values='Total_Unit_Hilang', names='Tingkat_Risiko',
                         hole=0.4,
                         color='Tingkat_Risiko',
                         color_discrete_map={
                             'High Risk (Sangat Rawan)': 'red',
                             'Medium Risk (Waspada)': 'orange',
                             'Low Risk (Aman)': 'green'
                         })
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_trend:
        st.subheader("📈 Tren Selisih per Bulan")
        # Mengurutkan bulan secara manual agar rapi
        urutan_bulan = ['NOVEMBER', 'DESEMBER', 'JANUARI']
        df_raw['Bulan'] = pd.Categorical(df_raw['Bulan'], categories=urutan_bulan, ordered=True)
        df_monthly = df_raw.groupby('Bulan')['Selisih'].sum().abs().reset_index()
        
        fig_line = px.line(df_monthly, x='Bulan', y='Selisih', markers=True,
                           labels={'Selisih': 'Total Unit Hilang'})
        fig_line.update_traces(line_color='#1f77b4', line_width=3)
        st.plotly_chart(fig_line, use_container_width=True)

    st.divider()

    # --- ROW 3: Scatter Plot & Bar Chart ---
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("🎯 Sebaran Cluster K-Means")
        fig_scatter = px.scatter(df_filtered, x='Frekuensi_Hilang', y='Total_Unit_Hilang',
                                 color='Tingkat_Risiko', hover_name='Deskripsi',
                                 size='Total_Unit_Hilang', # Ukuran titik berdasarkan jumlah hilang
                                 color_discrete_map={
                                     'High Risk (Sangat Rawan)': 'red',
                                     'Medium Risk (Waspada)': 'orange',
                                     'Low Risk (Aman)': 'green'
                                 })
        st.plotly_chart(fig_scatter, use_container_width=True)

    with col_right:
        st.subheader("🏆 Top 10 Barang Paling Rawan")
        top_10 = df_filtered.nlargest(10, 'Total_Unit_Hilang')
        fig_bar = px.bar(top_10, x='Total_Unit_Hilang', y='Deskripsi', 
                         color='Tingkat_Risiko', orientation='h',
                         color_discrete_map={'High Risk (Sangat Rawan)': 'red', 'Medium Risk (Waspada)': 'orange'})
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    # --- ROW 4: Tabel Data ---
    st.divider()
    st.subheader("📋 Tabel Detail Hasil Analisis")
    st.dataframe(df_filtered.sort_values(by='Total_Unit_Hilang', ascending=False), use_container_width=True)
    st.markdown("Berdasarkan hasil pemrosesan AI, teridentifikasi bahwa produk dengan kode 00-64-60 dan 00-43-20 menempati posisi risiko tertinggi (High Risk) dengan total selisih unit mencapai lebih dari 400.000 unit. Angka ini menunjukkan adanya anomali besar yang perlu segera ditelusuri melalui audit administratif.")
    st.markdown("Sementara itu, barang-barang kebutuhan sehari-hari seperti Wardah Lightening Powder, Facial Tissue Indomaret, dan Larisst Adult Diapers masuk ke dalam kategori Medium Risk. Meskipun jumlah selisih per item tidak sebesar kategori High Risk, barang-barang ini memiliki frekuensi kehilangan yang konsisten, yang menandakan perlunya pengetatan pengawasan pada area rak penjualan produk tersebut.")

else:
    st.error("Data tidak ditemukan! Pastikan anda sudah menjalankan 'cleaner.py' dan 'analisis_ai.py' lebih dahulu.")
    
# Simulasi perhitungan Rupiah (Total Unit x Harga Estimasi)
df_filtered['Total_Rupiah'] = df_filtered['Total_Unit_Hilang'] * 15000 

# Tambahkan Treemap di dashboard
st.subheader("🗺️ Peta Kerugian Rupiah (Estimasi)")
fig_tree = px.treemap(df_filtered, 
                      path=['Tingkat_Risiko', 'Deskripsi'], 
                      values='Total_Rupiah',
                      color='Total_Rupiah',
                      color_continuous_scale='RdBu')
st.plotly_chart(fig_tree, use_container_width=True)

# --- PERBAIKAN FITUR CEK OTOMATIS BARANG ---
st.divider()
st.header("🔍 Cek Detail Barang (Input Kode/Nama)")

search_query = st.text_input("Masukkan Kode Barang atau Nama Barang:", placeholder="Contoh: 00-64-60 atau Wardah")

if search_query:
    # Kita cari hanya di kolom 'Deskripsi' karena 'PLU' tidak ditemukan di dataframe
    search_results = df[df['Deskripsi'].str.contains(search_query, case=False, na=False)]
    
    if not search_results.empty:
        st.write(f"Ditemukan {len(search_results)} data yang cocok:")
        st.dataframe(search_results[['Deskripsi', 'Tingkat_Risiko', 'Total_Unit_Hilang', 'Frekuensi_Hilang']], use_container_width=True)
        
        # Logika Alert
        for index, row in search_results.iterrows():
            if "00-64-60" in row['Deskripsi'] or "00-43-20" in row['Deskripsi']:
                st.error(f"🚨 **TEMUAN PENTING:** Item {row['Deskripsi']} terdeteksi sebagai anomali administratif masif (>400rb unit). Segera lakukan audit faktur!")
    else:
        st.info("Data tidak ditemukan. Coba masukkan potongan nama atau kode lainnya.")