import streamlit as st
import pandas as pd
import numpy as np
import folium
from folium.plugins import MiniMap, Fullscreen
from streamlit_folium import st_folium
import math
from pyproj import Transformer
from shapely.geometry import Polygon

# 1. KONFIGURASI HALAMAN
st.set_page_config(page_title="SISTEM SURVEY LOT - PUO", layout="wide", page_icon="📍")

NAMA_SURVEYOR = "MOHAMAD ADAM AJMAL BIN MOHD NOR SAFUAN"
LOGO_PATH = "image_26d755.png" 

# 2. SISTEM LOGIN
if "logged_in" not in st.session_state: 
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    _, col2, _ = st.columns([1, 1.5, 1])
    with col2:
        try: st.image(LOGO_PATH, width=150)
        except: pass
        st.markdown("<h2 style='text-align:center;'>🔐 Log Masuk Surveyor</h2>", unsafe_allow_html=True)
        u_id = st.text_input("👤 ID Pengguna:", value="123admin")
        u_pw = st.text_input("🔑 Kata Laluan:", type="password", value="admin123")
        if st.button("Masuk Sistem", use_container_width=True, type="primary"):
            if u_id == "123admin" and u_pw == "admin123":
                st.session_state["logged_in"] = True
                st.rerun()
            else:
                st.error("Ralat: ID atau Kata Laluan salah!")
    st.stop()

# --- FUNGSI GEOMETRI ---
def kira_bering(e1, n1, e2, n2):
    angle = math.degrees(math.atan2(e2 - e1, n2 - n1))
    if angle < 0: angle += 360
    d = int(angle); m = int((angle % 1) * 60); s = int(((angle % 1) * 60 % 1) * 60)
    return f"{d}°{m:02d}'{s:02d}\""

# 3. SIDEBAR (PANEL KAWALAN)
with st.sidebar:
    try: st.image(LOGO_PATH, width=120)
    except: st.write("🏛️ **PUO SURVEY**")
    st.title("Panel Kawalan")
    st.markdown(f"**Surveyor:**\n{NAMA_SURVEYOR}")
    st.divider()
    
    st.subheader("🎨 Pengaturan Visual")
    pt_size = st.slider("Saiz Titik Stesen", 10, 50, 20)
    fnt_size = st.slider("Saiz Font Label", 5, 20, 9)
    theme_color = st.color_picker("Warna Tema", "#FF0000")
    
    st.divider()
    st.subheader("🗺️ Kawalan Lapisan")
    show_poly = st.checkbox("Sempadan Lot (Polygon)", value=True)
    show_points = st.checkbox("Titik Stesen (Points)", value=True)
    show_labels = st.checkbox("Label Bering & Jarak", value=True)
    
    st.divider()
    map_style = st.radio("Jenis Peta:", ["Google Satelit", "Peta Jalan", "OpenStreetMap"])
    uploaded_file = st.file_uploader("Muat naik Fail CSV (STN, E, N)", type=["csv"])
    
    if st.button("🚪 Log Keluar", use_container_width=True):
        st.session_state["logged_in"] = False
        st.rerun()

# 4. HEADER UTAMA
header_col1, header_col2, header_col3 = st.columns([1, 3, 1])
with header_col2:
    st.markdown(f"""<div style="text-align: center;"><h1>SISTEM SURVEY LOT DIGITAL</h1><p style="color:gray;">Jabatan Kejuruteraan Awam | Politeknik Ungku Omar</p></div>""", unsafe_allow_html=True)

# 5. LOGIK PETA
m = folium.Map(location=[4.1093, 102.2735], zoom_start=6, max_zoom=22)

if map_style == "Google Satelit":
    folium.TileLayer(
        tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',
        attr='Google', name='Google Satelit', max_zoom=22, max_native_zoom=18
    ).add_to(m)
elif map_style == "Peta Jalan":
    folium.TileLayer(
        tiles='https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}',
        attr='Google', name='Google Maps', max_zoom=22
    ).add_to(m)
else:
    folium.TileLayer('openstreetmap', name='OpenStreetMap', max_zoom=22).add_to(m)

if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file)
        tf = Transformer.from_crs("epsg:4390", "epsg:4326", always_xy=True)
        lons, lats = tf.transform(df['E'].values, df['N'].values)
        df['lat'], df['lon'] = lats, lons
        
        coords = df[['lat', 'lon']].values.tolist()
        poly_en = Polygon(zip(df['E'], df['N']))
        
        if show_poly:
            folium.Polygon(locations=coords, color=theme_color, weight=4, fill=True, fill_opacity=0.3).add_to(m)

        for i in range(len(df)):
            p1, p2 = df.iloc[i], df.iloc[(i + 1) % len(df)]
            if show_points:
                folium.Marker(
                    [p1['lat'], p1['lon']], 
                    icon=folium.DivIcon(html=f"""<div style="background:{theme_color}; border:2px solid black; border-radius:50%; width:{pt_size}px; height:{pt_size}px; display:flex; align-items:center; justify-content:center; font-weight:bold; color:white; font-size:{int(pt_size/2.5)}px;">{int(p1['STN'])}</div>""")
                ).add_to(m)
            
            if show_labels:
                dist = math.hypot(p2['E'] - p1['E'], p2['N'] - p1['N'])
                brg = kira_bering(p1['E'], p1['N'], p2['E'], p2['N'])
                folium.Marker(
                    [(p1['lat'] + p2['lat']) / 2, (p1['lon'] + p2['lon']) / 2], 
                    icon=folium.DivIcon(html=f"""<div style="font-size:{fnt_size}pt; color:yellow; font-weight:bold; text-shadow: 2px 2px 4px black; width:150px; text-align:center;">{brg}<br>{dist:.3f}m</div>""")
                ).add_to(m)

        m.fit_bounds(coords, padding=(30, 30))
        st_folium(m, width="100%", height=600, key="map_final")
        
        # 6. JADUAL & MUAT TURUN
        st.divider()
        col_a, col_b = st.columns([2, 1])
        with col_a:
            st.subheader("📊 Jadual Koordinat Stesen")
            st.dataframe(df[['STN', 'E', 'N']].style.format({"E": "{:.3f}", "N": "{:.3f}"}), use_container_width=True)
            
            # LINK DOWNLOAD CSV
            csv_data = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Simpan Data Hasil Survey (CSV)",
                data=csv_data,
                file_name=f'survey_lot_{NAMA_SURVEYOR.replace(" ", "_")}.csv',
                mime='text/csv',
                use_container_width=True
            )

        with col_b:
            st.subheader("📝 Ringkasan Lot")
            st.metric("Keluasan", f"{poly_en.area:.3f} m²")
            st.metric("Perimeter", f"{poly_en.length:.3f} m")
            st.info(f"Surveyor: {NAMA_SURVEYOR}")

    except Exception as e:
        st.error(f"Ralat: {e}")
else:
    st_folium(m, width="100%", height=500, key="map_initial")