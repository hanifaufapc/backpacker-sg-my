import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import folium
from streamlit_folium import st_folium

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title='Backpacker Assistant SG-MY', page_icon='🎒', layout='wide')

# Styling tombol
st.markdown('<style>.stButton>button {width: 100%; border-radius: 5px; background-color: #ff4b4b; color: white;}</style>', unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.title('⚙️ Settings & Tools')
    gemini_key = st.text_input('Google Gemini API Key', type='password', help="Masukkan API Key dari Google AI Studio")
    st.divider()
    st.subheader('💱 Currency Converter')
    base_amt = st.number_input('Amount (IDR)', value=1000000)
    try:
        # API Kurs Real-time
        rates = requests.get('https://open.er-api.com/v6/latest/IDR').json()['rates']
        st.metric('SGD (Singapore)', f"{base_amt * rates['SGD']:,.2f}")
        st.metric('MYR (Malaysia)', f"{base_amt * rates['MYR']:,.2f}")
    except: 
        st.error('Gagal mengambil kurs terbaru.')

# --- MAIN CONTENT ---
st.title('🎒 Backpacker Assistant: SG 🇸🇬 - MY 🇲🇾')
tab1, tab2, tab3 = st.tabs(['🗓️ AI Itinerary', '💰 Expenses', '📍 Map'])

with tab1:
    st.header('🤖 AI Smart Planner')
    c1, c2 = st.columns([1, 2])
    with c1:
        st.write("Rencanakan rute backpacker-mu:")
        days = st.slider('Durasi (Hari)', 1, 10, 3)
        budget = st.selectbox('Tipe Budget', ['Backpacker/Low', 'Medium', 'High'])
        req = st.text_area('Catatan Tambahan (Misal: Mau banyak jalan kaki / naik bus)')
        
        if st.button('Buat Rencana Perjalanan'):
            if not gemini_key: 
                st.warning('Tolong masukkan API Key di sidebar dulu ya!')
            else:
                with st.spinner('AI sedang berpikir...'):
                    url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}'
                    prompt = f'Buatkan itinerary {days} hari ke Singapura & Malaysia. Style: {budget}. Info tambahan: {req}. Berikan estimasi harga dalam IDR dan rute transportasi umum.'
                    try:
                        res = requests.post(url, json={'contents': [{'parts': [{'text': prompt}]}]})
                        itinerary = res.json()['candidates'][0]['content']['parts'][0]['text']
                        with c2: 
                            st.markdown("### 🗺️ Rencana Perjalanan Kamu")
                            st.markdown(itinerary)
                    except Exception as e:
                        st.error(f"Error AI: {str(e)}")

with tab2:
    st.header('💵 Budget Tracker')
    if 'exp' not in st.session_state: st.session_state.exp = []
    
    with st.expander('Tambah Pengeluaran Baru'):
        name = st.text_input('Nama Pengeluaran')
        cost = st.number_input('Biaya (Mata Uang Lokal)', min_value=0.0)
        cur = st.selectbox('Mata Uang', ['SGD', 'MYR', 'IDR'])
        if st.button('Tambah'):
            st.session_state.exp.append({'Item': name, 'Cost': cost, 'Curr': cur, 'Time': datetime.now().strftime("%H:%M")})
            st.success('Berhasil dicatat!')
            
    if st.session_state.exp: 
        st.table(pd.DataFrame(st.session_state.exp))

with tab3:
    st.header('📍 Explorer Map')
    st.write("Titik penting perjalanan (Default: Merlion & KL Tower)")
    m = folium.Map(location=[2.5, 102.5], zoom_start=7)
    folium.Marker([1.2868, 103.8545], popup='Merlion, Singapore').add_to(m)
    folium.Marker([3.1528, 101.7038], popup='KL Tower, Malaysia').add_to(m)
    st_folium(m, width="100%", height=450)
