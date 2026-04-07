import streamlit as st
import pandas as pd
import os
import base64

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="SI-DAMA | Dashboard", 
    layout="wide", 
    page_icon="📊"
)

# --- FUNGSI HELPER: KONVERSI GAMBAR KE BASE64 ---
def get_base64(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# --- FUNGSI HELPER: CUSTOM CSS TOMBOL ABU-ABU BOLD ---
def apply_custom_button_css():
    st.markdown("""
        <style>
        .stLinkButton > a {
            background: linear-gradient(135deg, #E2E8F0 0%, #CBD5E0 100%) !important;
            color: #4A5568 !important; 
            border: 1px solid #A0AEC0 !important;
            padding: 0.8rem 1rem !important;
            border-radius: 10px !important;
            font-weight: 800 !important; /* Teks Ekstra Bold */
            text-decoration: none !important;
            display: flex !important;
            justify-content: center !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 10px rgba(160, 174, 192, 0.3) !important;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .stLinkButton > a:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 15px rgba(160, 174, 192, 0.4) !important;
            background: linear-gradient(135deg, #CBD5E0 0%, #E2E8F0 100%) !important;
        }
        </style>
        """, unsafe_allow_html=True)

# --- CUSTOM CSS UMUM ---
st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%); }
    h1, h2, h3, h4, p, span, .stMarkdown { color: #495057 !important; }
    h1 { color: #2c3e50 !important; font-weight: 600 !important; }
    [data-testid="stMetricValue"] { color: #2c5282 !important; font-weight: 700; font-size: 1.8rem !important; }
    .stMetric { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05); border-left: 4px solid #4299e1; }
    [data-testid="stSidebar"] { background: white; border-right: 1px solid #e2e8f0; }
    .footer { text-align: center; color: #a0aec0; font-size: 0.8rem; margin-top: 2rem; }
    </style>
    """, unsafe_allow_html=True)

# --- FUNGSI LOAD LOGO DENGAN KOORDINAT ---
def display_logo(width_size=140, x_pos=0, y_pos=0):
    if os.path.exists("logosainsdata.png"):
        img_base64 = get_base64("logosainsdata.png")
        st.markdown(
            f"""
            <div style="position: relative; left: {x_pos}px; top: {y_pos}px;">
                <img src="data:image/png;base64,{img_base64}" width="{width_size}">
            </div>
            """, 
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"""
            <div style="position: relative; left: {x_pos}px; top: {y_pos}px; 
                        background:#cbd5e0; width:{width_size}px; height:{width_size}px; 
                        border-radius:15px; display:flex; align-items:center; 
                        justify-content:center; color:#4a5568; font-weight:bold;">
                SD
            </div>
            """, 
            unsafe_allow_html=True
        )

# --- HEADER ---
col_logo, col_text = st.columns([1, 4])

with col_logo:
    # GANTI x_pos DI SINI: Makin besar angkanya, makin ke kanan (misal: 60)
    display_logo(width_size=140, x_pos=60, y_pos=0)

with col_text:
    st.markdown("""
        <div style="padding-left: 50px;">
            <h1 style="margin-bottom:0;">📋 SI-DAMA</h1>
            <h3 style="margin-top:0; font-style: italic;">Sistem Informasi Data Administrasi Mahasiswa</h3>
            <p style="font-weight: bold; color: #1e3a8a !important;">📌 Program Studi Sains Data ITERA</p>
        </div>
    """, unsafe_allow_html=True)

st.divider()

# --- KONEKSI DATA ---
SHEET_ID = "1zfToe3nlb4AlkqhEtL42KRhepuTXEDlVl9V6DbF-C_Y"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(ttl=10)
def load_data(url):
    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip() 
        return df
    except Exception as e:
        return None

df_raw = load_data(URL)

if df_raw is not None:
    # 1. Deteksi Kolom Status
    cols = df_raw.columns.tolist()
    status_col_actual = next((c for c in cols if 'status' in c.lower()), None)
    
    if status_col_actual:
        df_raw = df_raw.rename(columns={status_col_actual: "Status"})
        status_col = "Status"
    else:
        st.error("⚠️ Kolom 'Status' tidak ditemukan!")
        st.stop()

    # 2. Data Cleaning
    cols_to_drop = [c for c in df_raw.columns if 'timestamp' in c.lower()]
    df_clean = df_raw.drop(columns=cols_to_drop) if cols_to_drop else df_raw.copy()
    df_clean[status_col] = df_clean[status_col].fillna('Belum Diproses')

    # 3. Sidebar & Filter
    with st.sidebar:
        st.markdown("### 📊 **Panel Kontrol**")
        display_logo(80, x_pos=0, y_pos=0)
        st.divider()
        st.markdown("### 🔍 Filter Data")
        
        jenis_col = "Jenis Surat"
        df_display = df_clean.copy()
        
        if jenis_col in df_clean.columns:
            df_clean[jenis_col] = df_clean[jenis_col].fillna('Tidak Diketahui')
            semua_jenis = sorted(df_clean[jenis_col].unique())
            pilihan = st.multiselect("Pilih Kategori Surat:", options=semua_jenis, default=semua_jenis)
            if pilihan:
                df_display = df_clean[df_clean[jenis_col].isin(pilihan)]
        
        search_term = st.text_input("🔎 Cari Nama/NIM:", placeholder="Ketik keyword...")
        if search_term:
            mask = df_display.astype(str).apply(lambda x: x.str.contains(search_term, case=False, na=False)).any(axis=1)
            df_display = df_display[mask]

    # 4. Metrik (Diletakkan setelah filter agar sinkron)
    total = len(df_display)
    selesai = len(df_display[df_display[status_col].astype(str).str.contains('^Selesai$|^Diterima$', case=False, na=False, regex=True)])
    proses = len(df_display[df_display[status_col].astype(str).str.contains('Belum|Proses', case=False, na=False)])
    ditolak = len(df_display[df_display[status_col].astype(str).str.contains('Ditolak', case=False, na=False)])
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📋 Total Tampil", total)
    m2.metric("✅ Selesai", selesai)
    m3.metric("⏳ Proses", proses)
    m4.metric("❌ Ditolak", ditolak)

    st.divider()

    # 5. Tombol Pengajuan (Warna Abu Muda Bold)
    st.markdown("<br>", unsafe_allow_html=True)
    apply_custom_button_css()
    st.link_button(
        "✨ BUAT PENGAJUAN BARU (KLIK DI SINI) ✨", 
        "https://forms.gle/Uakf34AifyZGvmW69", 
        use_container_width=True
    )

    st.divider()
    st.subheader("📋 **Detail Status Administrasi**")

    # Styling Status di Tabel
    def highlight_status(val):
        val_low = str(val).lower()
        if 'selesai' in val_low or 'diterima' in val_low: return 'background-color: #e6f7e6; color: #1e4620;'
        if 'proses' in val_low or 'belum' in val_low: return 'background-color: #fff3e0; color: #855d00;'
        if 'ditolak' in val_low: return 'background-color: #ffe6e6; color: #a80000;'
        return ''

    if not df_display.empty:
        # Gunakan .map() untuk menghindari AttributeError
        styled_df = df_display.style.map(highlight_status, subset=[status_col])
        st.dataframe(styled_df, use_container_width=True, hide_index=True)
    else:
        st.warning("⚠️ Data tidak ditemukan.")

# --- FOOTER ---
st.divider()
c1, c2, c3 = st.columns([2, 1, 2])
with c2:
    if st.button('🔄 Refresh Data', use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.markdown(f'<div class="footer">© 2026 Program Studi Sains Data ITERA | Update: {pd.Timestamp.now().strftime("%d/%m/%Y %H:%M")}</div>', unsafe_allow_html=True)