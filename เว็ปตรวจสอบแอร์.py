import streamlit as st
import pandas as pd
from datetime import datetime

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="ระบบแจ้งเตือนเครื่องปรับอากาศ",
    page_icon="❄️",
    layout="centered"
)

# ตกแต่ง UI ด้วย CSS ให้คล้าย Wireframe
st.markdown("""
    <style>
    .stApp {
        background-color: #f8f9fa;
    }
    .card {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin-bottom: 15px;
    }
    .metric-green {
        background-color: #e6f4ea;
        color: #137333;
        padding: 20px;
        border-radius: 12px;
        text-align: left;
    }
    .metric-orange {
        background-color: #fef3e8;
        color: #b06000;
        padding: 20px;
        border-radius: 12px;
        text-align: left;
    }
    .status-off {
        background-color: #e6f4ea;
        color: #137333;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: bold;
    }
    .status-on {
        background-color: #fce8e6;
        color: #c5221f;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: bold;
    }
    .alert-box {
        background-color: #fef3e8;
        border-left: 5px solid #e37400;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# การจัดการข้อมูลจำลอง (Session State)
# ---------------------------------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_page" not in st.session_state:
    st.session_state.current_page = "home"

if "selected_room" not in st.session_state:
    st.session_state.selected_room = None

if "is_after_class" not in st.session_state:
    st.session_state.is_after_class = True  # จำลองเงื่อนไข "หมดเวลาเรียนหรือไม่?"

if "acknowledged_rooms" not in st.session_state:
    st.session_state.acknowledged_rooms = set() # เก็บรายชื่อห้องที่กดรับทราบแจ้งเตือนแล้ว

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
        {"วันที่": "18/12/69", "ห้องเรียน": "ห้อง 103", "สถานะ": "ดำเนินการแล้ว"},
    ]

# ---------------------------------------------------------
# 1. หน้าเข้าสู่ระบบ (Login Page)
# ---------------------------------------------------------
def login_page():
    st.markdown("<h2 style='text-align: center;'>ระบบแจ้งเตือนเครื่องปรับอากาศ</h2>", unsafe_allow_html=True)
    st.markdown("<h1 style='text
