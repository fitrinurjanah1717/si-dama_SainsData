import streamlit as st
import pandas as pd
import os

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="SI-DAMA | Dashboard", 
    layout="wide", 
    page_icon="📊"
)

# --- CUSTOM CSS dengan warna soft ---
st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%); }
    h1, h2, h3, h4, p, span, .stMarkdown { color: #495057 !important; }
    h1 { color: #2c3e50 !important; font-weight: 600 !important; }
    h3 { color: #4a5568 !important; font-weight: 500 !important; }
    .st-caption { color: #6c757d !important; }
    [data-testid="stMetricValue"] { color: #2c5282 !important; font-weight: 600; font-size: 1.8rem !important; }
    [data-testid="stMetricLabel"] { color: #4a5568 !important; font-weight: 500; }
    .stMetric { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05); border-left: 4px solid #4299e1; transition: transform 0.2s; }
    .stMetric:hover { transform: translateY(-2px); box-shadow: 0 6px 12px rgba(0, 0, 0, 0.1); }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%); border-right: 1px solid #e2e8f0; }
    div.stButton > button:first-child { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; font-weight: 500; border: none; border-radius: 8px; padding: 0.5rem 2rem; transition: all 0.3s; box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1); }
    .stLinkButton > button { background: linear-gradient(135deg, #48bb78 0%, #38a169 100%) !important; color: white !important; border: none !important; font-weight: 500 !important; border-radius: 8px !important; }
    hr { border: none; height: 2px; background: linear-gradient(90deg, #e2e8f0 0%, #cbd5e0 50%, #e2e8f0 100%); }
    .stDataFrame { background: white; border-radius: 12px; padding: 1rem; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05); }
    .footer { text-align: center; color: #a0aec0; font-size: 0.8rem; margin-top: 2rem; }
    </style>
    """, unsafe_allow_html=True)

# --- FUNGSI LOAD LOGO ---
def display_logo(width_size=140):
    if os.path.exists("logosainsdata.png"):
        st.image("logosainsdata.png", width=width_size)
    else:
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        width: {width_size}px; height: {width_size}px; border-radius: 20px; 
                        display: flex; align-items: center; justify-content: center;
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin: 10px 0;">
                <span style="color: white; font-size: {width_size//4}px; font-weight: bold;">SD</span>
            </div>
        """, unsafe_allow_html=True)

# --- HEADER ---
col_logo, col_text = st.columns([1, 4])
with col_logo:
    display_logo(120)
with col_text:
    st.title("📋 SI-DAMA")
    st.markdown("### *Sistem Informasi Data Administrasi Mahasiswa*")
    st.markdown("📌 **Program Studi Sains Data ITERA**")
    st.caption("🔄 Monitoring real-time status pengajuan surat")

st.divider()

# --- KONEKSI DATA ---
SHEET_ID = "1zfToe3nlb4AlkqhEtL42KRhepuTXEDlVl9V6DbF-C_Y"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(ttl=10)
def load_data(url):
    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip() # Bersihkan spasi di nama kolom
        return df
    except Exception as e:
        st.error(f"⚠️ Gagal memuat data: {str(e)}")
        return None

df_raw = load_data(URL)

if df_raw is not None:
    # AUTO-DETECT KOLOM STATUS
    cols = df_raw.columns.tolist()
    status_col_actual = next((c for c in cols if 'status' in c.lower()), None)
    
    if status_col_actual:
        df_raw = df_raw.rename(columns={status_col_actual: "Status"})
        status_col = "Status"
    else:
        st.error("⚠️ Kolom 'Status' tidak ditemukan di Google Sheets!")
        st.stop()

    # Bersihkan kolom Timestamp untuk tampilan
    cols_to_drop = [c for c in df_raw.columns if 'timestamp' in c.lower()]
    df_clean = df_raw.drop(columns=cols_to_drop) if cols_to_drop else df_raw.copy()
    
    # Isi data kosong
    df_clean[status_col] = df_clean[status_col].fillna('Belum Diproses')

    # --- METRIK ---
    total = len(df_clean)
    selesai = len(df_clean[df_clean[status_col].astype(str).str.contains('Selesai|Diterima', case=False, na=False)])
    proses = len(df_clean[df_clean[status_col].astype(str).str.contains('Proses|Belum', case=False, na=False)])
    ditolak = len(df_clean[df_clean[status_col].astype(str).str.contains('Ditolak', case=False, na=False)])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📋 Total Pengajuan", total)
    col2.metric("✅ Selesai", selesai, f"{((selesai/total)*100):.1f}%" if total > 0 else "0%")
    col3.metric("⏳ Dalam Proses", proses, f"{((proses/total)*100):.1f}%" if total > 0 else "0%")
    col4.metric("❌ Ditolak", ditolak, f"{((ditolak/total)*100):.1f}%" if total > 0 else "0%")

    st.divider()

    # --- SIDEBAR ---
    with st.sidebar:
        st.markdown("### 📊 **Panel Kontrol**")
        display_logo(80)
        st.markdown("---")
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

    # --- BAGIAN UTAMA ---
    st.markdown("### 📝 **Formulir Pengajuan**")
    st.link_button(
        "✨ Buat Pengajuan Baru (Klik di Sini)", 
        "https://forms.gle/Uakf34AifyZGvmW69", 
        use_container_width=True
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📋 **Detail Status Administrasi**")
    
    def highlight_status(val):
        if pd.isna(val): return ''
        val_low = str(val).lower()
        if 'selesai' in val_low or 'diterima' in val_low: return 'background-color: #e6f7e6'
        elif 'proses' in val_low or 'belum' in val_low: return 'background-color: #fff3e0'
        elif 'ditolak' in val_low: return 'background-color: #ffe6e6'
        return ''

    if not df_display.empty:
        styled_df = df_display.style.applymap(highlight_status, subset=[status_col])
        st.dataframe(styled_df, use_container_width=True, hide_index=True)
    else:
        st.warning("⚠️ Tidak ada data yang sesuai.")

# --- FOOTER ---
st.divider()
c1, c2, c3 = st.columns([2, 1, 2])
with c2:
    if st.button('🔄 Refresh Data', use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.markdown(f'<div class="footer">© 2026 Program Studi Sains Data ITERA | SI-DAMA v2.1<br>Update: {pd.Timestamp.now().strftime("%d/%m/%Y %H:%M")}</div>', unsafe_allow_html=True)