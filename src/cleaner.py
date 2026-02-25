import pandas as pd
import glob
import os

def clean_excel_auto_target(file_path):
    try:
        # Coba baca sebagai Excel
        # Jika file sebenarnya CSV yang di-save sebagai XLS, kita tangani juga
        try:
            df = pd.read_excel(file_path, header=None)
            if df.shape[1] < 3: # Kalau kolom kurang dari 3, berarti ini CSV berkedok XLS
                df = pd.read_csv(file_path, header=None, encoding='latin1', sep=',', on_bad_lines='skip')
        except:
            df = pd.read_csv(file_path, header=None, encoding='latin1', sep=',', on_bad_lines='skip')
            
        # 1. RADAR DESKRIPSI: Cari kolom yang paling banyak mengandung teks ' - '
        deskripsi_idx = -1
        max_dash = 0
        for col in range(df.shape[1]):
            dash_count = df[col].astype(str).str.contains(' - ', na=False).sum()
            if dash_count > max_dash:
                max_dash = dash_count
                deskripsi_idx = col
                
        if deskripsi_idx == -1 or max_dash < 5:
            print(f"   ⚠️ Gagal menemukan kolom 'Deskripsi' di file ini.")
            return pd.DataFrame()
            
        # 2. RADAR SELISIH: Cari kolom setelah Deskripsi yang memuat kata 'SELISIH' atau 'QTY'
        selisih_idx = -1
        for i in range(min(20, len(df))): # Cari di 20 baris pertama
            for j in range(deskripsi_idx + 1, df.shape[1]):
                isi_sel = str(df.iloc[i, j]).upper()
                if 'SELISIH' in isi_sel or 'QTY' in isi_sel:
                    selisih_idx = j
                    break
            if selisih_idx != -1:
                break
                
        # Jika kata SELISIH tidak ketemu, asumsikan jaraknya 4 kolom dari Deskripsi (seperti bulan Desember)
        if selisih_idx == -1:
            selisih_idx = deskripsi_idx + 4 if (deskripsi_idx + 4) < df.shape[1] else df.shape[1] - 1

        # 3. KUNCI TARGET DAN BERSIHKAN
        df_target = df.iloc[:, [deskripsi_idx, selisih_idx]].copy()
        df_target.columns = ['Deskripsi', 'Selisih']
        
        # Bersihkan data
        df_target = df_target[df_target['Deskripsi'].astype(str).str.contains(' - ', na=False)]
        df_target = df_target[~df_target['Deskripsi'].astype(str).str.contains('SUB TOTAL', na=False)]
        
        df_target['Selisih'] = pd.to_numeric(df_target['Selisih'], errors='coerce')
        df_final = df_target[df_target['Selisih'] != 0].dropna()
        
        return df_final
        
    except Exception as e:
        print(f"   ⚠️ Error terduga: {e}")
        return pd.DataFrame()

# --- EKSEKUSI ---
current_dir = os.path.dirname(os.path.abspath(__file__))
# Pastikan mencari di folder data
files = glob.glob(os.path.join(current_dir, "..", "data", "AUDIT*.xls"))

all_results = []
for f in files:
    print(f"🔄 Memindai: {os.path.basename(f)}")
    cleaned = clean_excel_auto_target(f)
    if not cleaned.empty:
        bulan = os.path.basename(f).replace(".xls", "").split(' ')[1]
        cleaned['Bulan'] = bulan
        all_results.append(cleaned)
        print(f"   ✅ Sukses menyedot {len(cleaned)} data.")

if all_results:
    final_df = pd.concat(all_results, ignore_index=True)
    output_path = os.path.join(current_dir, "..", "data_audit_bersih.csv")
    final_df.to_csv(output_path, index=False)
    print(f"\n✨ DONE! File 'data_audit_bersih.csv' diperbarui.")
    print(f"📊 Total Database AI: {len(final_df)} baris (Gabungan semua bulan).")
else:
    print("\n🧐 Gagal total. Semua file tidak valid.")