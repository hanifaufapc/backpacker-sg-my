import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import folium
from streamlit_folium import st_folium
from folium.plugins import LocateControl, MousePosition

# --- CONFIG & THEME ---
st.set_page_config(
    page_title="IDN Global Explorer - SG/MY",
    page_icon="✈️",
    layout="wide"
)

# Modern UI Custom CSS
st.markdown("""
    <style>
    .stApp { background-color: #f8f9fa; }
    .main-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }
    .stButton>button {
        border-radius: 8px;
        background: linear-gradient(45deg, #2e3192, #1bffff);
        color: white;
        border: none;
        transition: 0.3s;
    }
    .stButton>button:hover { transform: scale(1.02); }
    </style>
    """, unsafe_allow_html=True)

# --- APP LOGIC ---
with st.sidebar:
    st.image("https://www.idn.sch.id/wp-content/uploads/2021/04/Logo-IDN.png", width=100)
    st.title("🛡️ Command Center")
    gemini_key = st.text_input("Gemini AI Key", type="password")
    
    st.divider()
    st.subheader("📊 Info Perjalanan")
    st.info("📅 **24 - 30 Juni 2026**\n\n📍 **SG | MY**\n\n💰 **Est: Rp 9-16 Juta**")
    
    if st.button("Download PDF Panduan"):
        st.toast("Menyiapkan dokumen...")

# --- MAIN TABS ---
t_home, t_map, t_ai, t_budget = st.tabs([
    "🏠 Dashboard", "🗺️ Smart Map & Tracking", "🤖 AI Consultant", "💰 Finance"
])

with t_home:
    st.markdown("## ✈️ Perjalanan Studi Politeknik IDN 2026")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="main-card">📋 <b>Status Dokumen</b><br>Paspor & Tiket: 100%</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="main-card">🏨 <b>Penginapan Next</b><br>Kuala Lumpur Central</div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="main-card">🕒 <b>Waktu Lokal</b><br>'+datetime.now().strftime("%H:%M")+' (SGP/MYS)</div>', unsafe_allow_html=True)

with t_map:
    st.header("🗺️ Interactive Explorer & Member Tracking")
    
    col_m1, col_m2 = st.columns([4, 1])
    
    with col_m2:
        st.subheader("Filter Peta")
        show_masjid = st.checkbox("🕌 Masjid Terdekat", value=True)
        show_halal = st.checkbox("🍲 Makan Halal", value=True)
        show_mrt = st.checkbox("🚆 Transportasi Umum", value=True)
        show_members = st.checkbox("👥 Lacak Anggota", value=True)
        
    with col_m1:
        # Lokasi awal (Tengah antara SG & KL)
        m = folium.Map(location=[2.5, 102.2], zoom_start=7, tiles="cartodbpositron")
        
        # Contoh Data Marker (Berdasarkan PDF: Google SG & INTI University)
        points = [
            {"loc": [1.2764, 103.8490], "name": "Google Singapura (Kunjungan)", "icon": "briefcase", "color": "blue"},
            {"loc": [2.8124, 101.7651], "name": "INTI International University", "icon": "education", "color": "purple"},
            {"loc": [1.3032, 103.8524], "name": "Masjid Sultan SG", "icon": "home", "color": "green", "type": "masjid"},
            {"loc": [3.1571, 101.7116], "name": "Suria KLCC Halal Food", "icon": "cutlery", "color": "orange", "type": "halal"}
        ]
        
        for p in points:
            if p.get("type") == "masjid" and not show_masjid: continue
            if p.get("type") == "halal" and not show_halal: continue
            folium.Marker(p["loc"], popup=p["name"], icon=folium.Icon(color=p["color"], icon=p["icon"])).add_to(m)

        # Simulasi Live Tracking Anggota
        if show_members:
            members = [
                {"loc": [1.2868, 103.8545], "name": "Hanif (Ketua)"},
                {"loc": [1.2816, 103.8636], "name": "Kelompok A"},
                {"loc": [3.1466, 101.7115], "name": "Kelompok B"}
            ]
            for mem in members:
                folium.CircleMarker(mem["loc"], radius=10, color="red", fill=True, popup=mem["name"]).add_to(m)

        st_folium(m, width="100%", height=500)

with t_ai:
    st.header("🤖 AI Travel Consultant")
    st.write("Tanyakan apa saja seputar tips perjalanan, etika, atau panduan transportasi.")
    
    chat_input = st.text_input("Contoh: Berapa tarif bus dari Singapura ke Melaka?")
    if st.button("Tanya AI"):
        if gemini_key:
            with st.spinner("Mencari info terbaik..."):
                url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}'
                prompt = f"Berdasarkan rencana studi Politeknik IDN ke Singapura & Malaysia, berikan tips/jawaban untuk: {chat_input}. Fokus pada efisiensi backpacker dan kemudahan transportasi."
                res = requests.post(url, json={'contents': [{'parts': [{'text': prompt}]}]})
                st.markdown(res.json()['candidates'][0]['content']['parts'][0]['text'])
        else:
            st.error("Silakan masukkan API Key di sidebar.")

with t_budget:
    st.header("💰 Expense Monitoring")
    # Logika budget tracker sebelumnya dengan peningkatan UI
    st.success("Total Saldo Terkelola: Rp 12.500.000")
    st.info("Ingat: Laporan Pertanggungjawaban (LPJ) harus diserahkan H+14 setelah kepulangan.")
