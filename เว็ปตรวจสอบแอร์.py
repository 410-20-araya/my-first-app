import streamlit as st
import pandas as pd
from datetime import datetime

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="ระบบแจ้งเตือนเครื่องปรับอากาศ",
    page_icon="❄️",
    layout="centered"
)

# ตกแต่ง UI ด้วย CSS
st.markdown("""
    <style>
    .metric-green {
        background-color: #e6f4ea;
        color: #137333;
        padding: 15px;
        border-radius: 12px;
        text-align: left;
        margin-bottom: 10px;
    }
    .metric-orange {
        background-color: #fef3e8;
        color: #b06000;
        padding: 15px;
        border-radius: 12px;
        text-align: left;
        margin-bottom: 10px;
    }
    .status-off {
        background-color: #e6f4ea;
        color: #137333;
        padding: 4px 10px;
        border-radius: 15px;
        font-size: 13px;
        font-weight: bold;
    }
    .status-on {
        background-color: #fce8e6;
        color: #c5221f;
        padding: 4px 10px;
        border-radius: 15px;
        font-size: 13px;
        font-weight: bold;
    }
    .alert-box {
        background-color: #fef3e8;
        border-left: 5px solid #e37400;
        padding: 15px;
        border-radius: 8px;
        margin-bottom: 10px;
        color: #333333;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# ข้อมูลจำลองใน Session State
# ---------------------------------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_page" not in st.session_state:
    st.session_state.current_page = "home"

if "selected_room" not in st.session_state:
    st.session_state.selected_room = 0

if "is_after_class" not in st.session_state:
    st.session_state.is_after_class = True

if "acknowledged_rooms" not in st.session_state:
    st.session_state.acknowledged_rooms = set()

if "rooms" not in st.session_state:
    st.session_state.rooms = [
        {"name": "ห้อง 101", "status": "ปิด", "temp": 28, "start_time": "-", "last_check": "16:30 น."},
        {"name": "ห้อง 102", "status": "เปิด", "temp": 25, "start_time": "08:30 น.", "last_check": "16:30 น."},
        {"name": "ห้อง 103", "status": "ปิด", "temp": 27, "start_time": "-", "last_check": "16:30 น."},
        {"name": "ห้อง 104", "status": "ปิด", "temp": 28, "start_time": "-", "last_check": "16:30 น."},
        {"name": "ห้อง 105", "status": "เปิด", "temp": 24, "start_time": "09:00 น.", "last_check": "16:30 น."},
        {"name": "ห้อง 106", "status": "ปิด", "temp": 27, "start_time": "-", "last_check": "16:30 น."},
        {"name": "ห้อง 107", "status": "ปิด", "temp": 28, "start_time": "-", "last_check": "16:30 น."},
        {"name": "ห้อง 108", "status": "ปิด", "temp": 28, "start_time": "-", "last_check": "16:30 น."},
        {"name": "ห้อง 109", "status": "ปิด", "temp": 27, "start_time": "-", "last_check": "16:30 น."},
        {"name": "ห้อง 110", "status": "ปิด", "temp": 28, "start_time": "-", "last_check": "16:30 น."},
    ]

if "history" not in st.session_state:
    st.session_state.history = [
        {"วันที่": "20/12/69", "ห้องเรียน": "ห้อง 102", "สถานะ": "ดำเนินการแล้ว"},
        {"วันที่": "19/12/69", "ห้องเรียน": "ห้อง 105", "สถานะ": "ดำเนินการแล้ว"},
        {"วันที่": "18/12/69", "ห้องเรียน": "ห้อง 103", "สถานะ
