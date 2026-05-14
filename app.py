import streamlit as st
import pandas as pd
import requests
from datetime import datetime
import time

# =========================
# CONFIG PAGE
# =========================
st.set_page_config(
    page_title="J&T Tracking - PT SATUID",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# CUSTOM CSS (DARK MODE MODERN)
# =========================
st.markdown(
    """
    <style>
    /* Mengubah warna background utama menjadi gelap */
    .stApp {
        background-color: #0f172a; /* Background utama abu-abu sangat gelap/navy tua */
    }
    
    /* Mengubah warna teks default Streamlit di body */
    .stMarkdown, p, div {
        color: #e2e8f0;
    }

    /* Styling Title & Subtitle */
    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        color: #ffffff; /* Teks judul putih terang */
        margin-bottom: 0px;
        letter-spacing: -0.5px;
    }
    
    .sub-title {
        font-size: 1.1rem;
        color: #94a3b8; /* Sub-judul abu-abu terang */
        font-weight: 500;
        margin-top: 5px;
        margin-bottom: 35px;
    }
    
    .creator-badge {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 10px;
    }

    /* Styling Card Container untuk Dark Mode */
    .card {
        background: #1e293b; /* Background card sedikit lebih terang dari background utama */
        padding: 24px;
        border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -1px rgba(0, 0, 0, 0.2);
        border: 1px solid #334155; /* Border card abu-abu gelap */
        margin-bottom: 24px;
        transition: transform 0.2s ease-in-out;
    }
    .card:hover {
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.4), 0 4px 6px -2px rgba(0, 0, 0, 0.2);
    }

    /* Styling Button */
    .stButton>button {
        background-color: #3b82f6; /* Warna tombol biru agar mencolok di dark mode */
        color: white;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        border: none;
        width: 100%;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #2563eb;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
        color: #ffffff;
    }

    /* Styling Metrics (Angka Berhasil/Gagal) */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        font-weight: 800;
        color: #ffffff; /* Angka metrik warna putih */
    }
    [data-testid="stMetricLabel"] {
        font-size: 1rem;
        font-weight: 600;
        color: #94a3b8; /* Label metrik warna abu-abu terang */
    }
    
    /* Memaksa text input dan header sidebar agar lebih terbaca */
    [data-testid="stSidebar"] {
        background-color: #0b1121; /* Background sidebar lebih gelap dari main */
    }
    h1, h2, h3 {
        color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================
# HEADER
# =========================
st.markdown('<div class="creator-badge">✨ Created by Irkham</div>', unsafe_allow_html=True)
st.markdown('<p class="main-title">Aplikasi Tracking Paket J&T</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Sistem Pemantauan Pengiriman Massal Resmi - <b>PT SATUID</b></p>', unsafe_allow_html=True)

# =========================
# SIDEBAR
# =========================
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/in-transit--v1.png", width=60)
    st.title("⚙️ Panel Kontrol")
    st.markdown("---")
    
    # Masukkan API Key di sidebar agar dinamis
    api_key_input = st.text_input("🔑 API Key (BinderByte)", type="password", help="Masukkan API Key yang didapat dari akun BinderByte Anda")
    st.caption("Belum punya? [Daftar Gratis di sini](https://docs.binderbyte.com)")
    
    st.markdown("---")
    st.markdown("### 📄 Format File CSV/Excel")
    st.info("Pastikan file Anda memiliki kolom bernama 'resi dan kode ' (huruf kecil semua).")
    st.code("resi\nJT1234567890\nJT0987654321")
    
    uploaded_file = st.file_uploader("📁 Upload Data Resi", type=["xlsx", "csv"])

# =========================
# FUNCTION TRACKING
# =========================
def tracking_jnt(resi, api_key):
    url = f"https://api.binderbyte.com/v1/track?api_key={api_key}&courier=jnt&awb={resi}"
    
    try:
        response = requests.get(url, timeout=20)
        
        try:
            data = response.json()
        except ValueError:
            return "Error API", "Server API mengembalikan Error. Cek API Key/Koneksi."

        if response.status_code == 200 and data.get("status") == 200:
            history = data.get("data", {}).get("history", [])
            if history:
                desc_terakhir = history[0].get("desc", "Tidak ada deskripsi")
                waktu_terakhir = history[0].get("date", "")
                return "✅ Berhasil", f"{waktu_terakhir} - {desc_terakhir}"
            else:
                return "⏳ Menunggu", "Resi terdaftar, belum ada riwayat."
        else:
            pesan_error = data.get("message", "Resi tidak valid")
            return "❌ Gagal", pesan_error

    except Exception as e:
        return "⚠️ Error Sistem", str(e)

# =========================
# PROCESS FILE
# =========================
if uploaded_file:
    if not api_key_input:
        st.error("🔒 Akses Ditolak: Masukkan API Key di panel sebelah kiri terlebih dahulu!")
    else:
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            # Memastikan kolom 'resi' ada
            if 'resi' not in df.columns.str.lower():
                st.error("❌ Format Salah: File Excel/CSV harus memiliki kolom dengan nama 'resi'")
            else:
                # Preview Data Card
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.subheader("📋 Preview Data Masuk")
                st.dataframe(df.head(5), use_container_width=True, hide_index=True)
                st.caption(f"Total data yang siap diproses: **{len(df)} resi**")
                st.markdown('</div>', unsafe_allow_html=True)

                if st.button("🚀 Mulai Proses Tracking", use_container_width=True):
                    results = []
                    
                    # Progress Bar UI
                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    total_data = len(df)
                    start_time = datetime.now()

                    for index, row in df.iterrows():
                        resi = str(row[df.columns[df.columns.str.lower() == 'resi'][0]])
                        status_text.markdown(f"**⏳ Sedang melacak ({index+1}/{total_data}):** `{resi}`")

                        status, informasi = tracking_jnt(resi, api_key_input)

                        results.append({
                            "Nomor Resi": resi,
                            "Status": status,
                            "Informasi Terakhir": informasi
                        })

                        progress_bar.progress((index + 1) / total_data)
                        time.sleep(1) # Delay untuk keamanan limit API

                    end_time = datetime.now()
                    duration = end_time - start_time
                    result_df = pd.DataFrame(results)
                    
                    status_text.success("✨ Proses tracking selesai!")
                    st.markdown('</div>', unsafe_allow_html=True)

                    # Tampilan Metrik (Dashboard Angka)
                    st.markdown("### 📊 Ringkasan Hasil")
                    success_count = len(result_df[result_df['Status'] == '✅ Berhasil'])
                    failed_count = len(result_df[result_df['Status'] == '❌ Gagal'])
                    error_count = total_data - success_count - failed_count

                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Resi", total_data)
                    with col2:
                        st.metric("Berhasil", success_count)
                    with col3:
                        st.metric("Gagal / Tidak Valid", failed_count)
                    with col4:
                        st.metric("Waktu Proses", f"{duration.seconds} Detik")

                    # Tampilan Tabel Hasil Akhir
                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.subheader("📦 Detail Status Paket")
                    st.dataframe(result_df, use_container_width=True, hide_index=True)
                    
                    # Fitur Download
                    output_file = "Laporan_Tracking_SATUID.xlsx"
                    result_df.to_excel(output_file, index=False)

                    with open(output_file, "rb") as file:
                        st.download_button(
                            label="📥 Download Laporan (Excel)",
                            data=file,
                            file_name=f"Tracking_PT_SATUID_{datetime.now().strftime('%Y%m%d')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    st.markdown('</div>', unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Terjadi kesalahan saat membaca sistem: {e}")

# =========================
# FOOTER
# =========================
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    """
    <div style='text-align: center; color: #64748b; font-size: 0.9rem;'>
        &copy; 2026 PT SATUID. System Engineered with ❤️ by Irkham.
    </div>
    """, 
    unsafe_allow_html=True
)
