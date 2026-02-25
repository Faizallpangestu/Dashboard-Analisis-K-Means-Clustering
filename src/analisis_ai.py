import pandas as pd
import os
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def run_ai_clustering():
    # 1. Baca data bersih yang baru saja kita buat
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, "..", "data_audit_bersih.csv")
    
    print("⏳ Sedang memuat data audit...")
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        print("❌ File data_audit_bersih.csv tidak ditemukan!")
        return

    # 2. FEATURE ENGINEERING (Menyiapkan variabel untuk AI)
    # Karena selisih barang hilang biasanya minus (-), kita absolutkan nilainya
    df['Selisih_Absolut'] = df['Selisih'].abs()

    # Kita kelompokkan berdasarkan Nama Barang (Deskripsi)
    # Fitur 1: Berapa kali barang ini selisih (Frekuensi)
    # Fitur 2: Total unit barang yang hilang selama 3 bulan (Total Loss)
    df_grouped = df.groupby('Deskripsi').agg(
        Frekuensi_Hilang=('Selisih_Absolut', 'count'),
        Total_Unit_Hilang=('Selisih_Absolut', 'sum')
    ).reset_index()

    # 3. SCALING DATA (Wajib untuk K-Means agar adil)
    print("🧠 Memulai proses AI (K-Means Clustering)...")
    scaler = StandardScaler()
    features = df_grouped[['Frekuensi_Hilang', 'Total_Unit_Hilang']]
    features_scaled = scaler.fit_transform(features)

    # 4. TRAINING MODEL K-MEANS (Kita bagi jadi 3 kelompok risiko)
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df_grouped['Cluster_ID'] = kmeans.fit_predict(features_scaled)

    # 5. PENAMAAN CLUSTER OTOMATIS BERDASARKAN TINGKAT BAHAYA
    # Kita hitung rata-rata loss di tiap cluster untuk menentukan mana yang paling parah
    cluster_means = df_grouped.groupby('Cluster_ID')['Total_Unit_Hilang'].mean().sort_values()
    
    # Mapping label: Terendah = Low Risk, Tengah = Medium Risk, Tertinggi = High Risk
    label_map = {
        cluster_means.index[0]: 'Low Risk (Aman)',
        cluster_means.index[1]: 'Medium Risk (Waspada)',
        cluster_means.index[2]: 'High Risk (Sangat Rawan)'
    }
    df_grouped['Tingkat_Risiko'] = df_grouped['Cluster_ID'].map(label_map)

    # 6. SIMPAN HASIL DAN TAMPILKAN
    output_path = os.path.join(current_dir, "..", "hasil_clustering_ai.csv")
    
    # Mengurutkan dari yang paling parah
    df_grouped = df_grouped.sort_values(by='Total_Unit_Hilang', ascending=False)
    df_grouped.to_csv(output_path, index=False)

    print("\n✨ AI BERHASIL MENGANALISIS DATA! ✨")
    print(f"📊 Hasil disimpan di: {output_path}")
    print("\n🏆 TOP 5 BARANG PALING RAWAN HILANG/SELISIH:")
    print(df_grouped[['Deskripsi', 'Total_Unit_Hilang', 'Tingkat_Risiko']].head(5).to_string(index=False))
    
    # Ringkasan Cluster
    print("\n📈 RINGKASAN CLUSTER:")
    print(df_grouped['Tingkat_Risiko'].value_counts().to_string())

if __name__ == "__main__":
    run_ai_clustering()