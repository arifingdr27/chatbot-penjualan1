from supabase import create_client, Client
import pandas as pd
import time

# URL dan Service Role Key Supabase kamu
url = "https://zcsptltedwepwoyzfbru.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inpjc3B0bHRlZHdlcHdveXpmYnJ1Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc0ODgzMjkwMiwiZXhwIjoyMDY0NDA4OTAyfQ.nvGuY_x8CJdTLemLSiehIqvKGZtQP_-7G1rbqT9jxQI"

supabase: Client = create_client(url, key)

# Nama file CSV kamu
csv_file = "data_penjualan.csv"

print("Membaca file CSV...")
df = pd.read_csv(csv_file)

# Bersihkan nama kolom (hilangkan spasi, tanda kutip)
df.columns = [col.strip().replace(" ", "_").replace('"', '') for col in df.columns]

# Parsing kolom tanggal supaya sesuai tipe di Supabase dan convert ke string ISO
df['Periode'] = pd.to_datetime(df['Periode'], errors='coerce')
df['Created_On_Talend'] = pd.to_datetime(df['Created_On_Talend'], errors='coerce')

df['Periode'] = df['Periode'].dt.strftime('%Y-%m-%d')
df['Created_On_Talend'] = df['Created_On_Talend'].dt.strftime('%Y-%m-%d %H:%M:%S')

# Ganti NaN di numeric kolom dengan 0 supaya tidak error JSON
numeric_cols = [
    'Volume_SO', 'Volume_SI', 'Value_SO', 'Value_SI', 'ASP_SO'
]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# Konversi kolom integer juga (isi NaN diisi 0 lalu cast ke int)
int_cols = ['Tahun', 'Bulan', 'Hari']
for col in int_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

print(f"Jumlah baris data: {len(df)}")
print("Memulai upload batch ke Supabase...")

batch_size = 500
for i in range(0, len(df), batch_size):
    batch = df.iloc[i:i+batch_size].to_dict(orient="records")
    try:
        res = supabase.table("data_penjualan").insert(batch).execute()
        if res.status_code != 201:
            print(f"🔥 Gagal insert batch {i}-{i+batch_size}: {res.json()}")
        else:
            print(f"✔️ Berhasil upload batch {i}-{i+batch_size}")
    except Exception as e:
        print(f"🔥 Exception batch {i}-{i+batch_size}: {e}")
    time.sleep(0.5)

print("Upload selesai.")
