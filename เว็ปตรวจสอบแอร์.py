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
# การจัดการข้อมูลจำลอง (Session State) แทนฐานข้อมูล
# ---------------------------------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_page" not in st.session_state:
    st.session_state.current_page = "home"

if "selected_room" not in st.session_state:
    st.session_state.selected_room = None

if "is_after_class" not in st.session_state:
    st.session_state.is_after_class = True  # จำลองเงื่อนไข "หมดเวลาเรียนหรือไม่?"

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
    st.markdown("<h1 style='text-align: center;'>❄️</h1>", unsafe_allow_html=True)
    
    with st.container():
        st.subheader("เข้าสู่ระบบ")
        username = st.text_input("ชื่อผู้ใช้งาน", placeholder="admin")
        password = st.text_input("รหัสผ่าน", type="password", placeholder="1234")
        
        if st.button("เข้าสู่ระบบ", type="primary", use_container_width=True):
            # ตรวจสอบชื่อผู้ใช้ (ตั้งค่าจำลองให้เข้าได้เลยหรือใช้ admin / 1234)
            if username == "admin" and password == "1234":
                st.session_state.logged_in = True
                st.session_state.current_page = "home"
                st.rerun()
            elif username != "" and password != "":
                st.session_state.logged_in = True
                st.session_state.current_page = "home"
                st.rerun()
            else:
                st.error("กรุณากรอกชื่อผู้ใช้งานและรหัสผ่าน (เช่น admin / 1234)")
                
    st.markdown("<p style='text-align: center; color: gray; font-size: 12px;'>ระบบตรวจสอบและแจ้งเตือนการเปิดเครื่องปรับอากาศ</p>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. หน้าหลัก (Home Dashboard)
# ---------------------------------------------------------
def home_page():
    col_title, col_bell = st.columns([8, 2])
    with col_title:
        st.markdown("### หน้าหลัก")
    with col_bell:
        if st.button("🔔 แจ้งเตือน", use_container_width=True):
            st.session_state.current_page = "notifications"
            st.rerun()

    st.markdown("## สวัสดีผู้ใช้งาน")
    st.caption("ภาพรวมสถานะเครื่องปรับอากาศ")

    # คำนวณจำนวนห้องที่เปิดและปิด
    off_count = sum(1 for r in st.session_state.rooms if r["status"] == "ปิด")
    on_count = sum(1 for r in st.session_state.rooms if r["status"] == "เปิด")

    # การ์ดสรุปผล
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
            <div class="metric-green">
                <div>⏻</div>
                <h1 style="margin:0; color:#137333;">{off_count}</h1>
                <div style="color:#333;">ห้องที่ปิดเครื่องแล้ว</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class="metric-orange">
                <div>⚠️</div>
                <h1 style="margin:0; color:#b06000;">{on_count}</h1>
                <div style="color:#333;">ห้องที่ยังเปิดเครื่อง</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("สถานะห้องเรียน")

    # รายการห้องเรียน
    for idx, room in enumerate(st.session_state.rooms):
        c1, c2, c3 = st.columns([5, 3, 2])
        with c1:
            st.markdown(f"**{room['name']}**")
        with c2:
            if room["status"] == "ปิด":
                st.markdown('<span class="status-off">ปิดเครื่องแล้ว</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="status-on">กำลังเปิดใช้งาน</span>', unsafe_allow_html=True)
        with c3:
            if st.button("ดูข้อมูล", key=f"btn_{idx}", use_container_width=True):
                st.session_state.selected_room = idx
                st.session_state.current_page = "detail"
                st.rerun()
        st.divider()

# ---------------------------------------------------------
# 3. หน้ารายละเอียดห้องเรียน (Room Detail)
# ---------------------------------------------------------
def detail_page():
    idx = st.session_state.selected_room
    room = st.session_state.rooms[idx]

    if st.button("← กลับหน้าหลัก"):
        st.session_state.current_page = "home"
        st.rerun()

    st.markdown("### รายละเอียดห้องเรียน")
    st.markdown(f"## {room['name']}")

    if room["status"] == "เปิด":
        st.markdown("<h2 style='text-align: center; color: #0288d1;'>❄️ เปิดใช้งาน</h2>", unsafe_allow_html=True)
    else:
        st.markdown("<h2 style='text-align: center; color: #137333;'>✅ ปิดเครื่องแล้ว</h2>", unsafe_allow_html=True)

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    cols = st.columns(2)
    cols[0].write("สถานะเครื่องปรับอากาศ")
    cols[1].markdown(f"<p style='text-align:right; font-weight:bold;'>{room['status']}</p>", unsafe_allow_html=True)
    
    cols = st.columns(2)
    cols[0].write("อุณหภูมิ")
    cols[1].markdown(f"<p style='text-align:right; font-weight:bold;'>{room['temp']}°C</p>", unsafe_allow_html=True)

    cols = st.columns(2)
    cols[0].write("เวลาเริ่มใช้งาน")
    cols[1].markdown(f"<p style='text-align:right; font-weight:bold;'>{room['start_time']}</p>", unsafe_allow_html=True)

    cols = st.columns(2)
    cols[0].write("เวลาตรวจสอบล่าสุด")
    cols[1].markdown(f"<p style='text-align:right; font-weight:bold;'>{room['last_check']}</p>", unsafe_allow_html=True)

    if room["status"] == "เปิด":
        st.markdown('<span class="status-on">กรุณาตรวจสอบก่อนออกจากห้อง</span>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ปุ่มควบคุมจำลองการปิด/เปิดเครื่อง
    if room["status"] == "เปิด":
        if st.button("ดำเนินการปิดเครื่องปรับอากาศ", type="primary", use_container_width=True):
            st.session_state.rooms[idx]["status"] = "ปิด"
            st.session_state.rooms[idx]["last_check"] = datetime.now().strftime("%H:%M น.")
            # บันทึกประวัติ
            today_th = f"{datetime.now().day:02d}/{datetime.now().month:02d}/{(datetime.now().year + 543) % 100}"
            st.session_state.history.insert(0, {
                "วันที่": today_th,
                "ห้องเรียน": room["name"],
                "สถานะ": "ดำเนินการแล้ว"
            })
            st.success(f"บันทึกสถานะปิดเครื่องปรับอากาศ {room['name']} เรียบร้อยแล้ว")
            st.rerun()
    else:
        if st.button("จำลองการเปิดเครื่องปรับอากาศ", use_container_width=True):
            st.session_state.rooms[idx]["status"] = "เปิด"
            st.session_state.rooms[idx]["start_time"] = datetime.now().strftime("%H:%M น.")
            st.rerun()

# ---------------------------------------------------------
# 4. หน้าการแจ้งเตือน และประวัติ (Notifications & History)
# ---------------------------------------------------------
def notifications_page():
    st.markdown("### 🔔 การแจ้งเตือน")

    # จำลองเงื่อนไข Flowchart: หมดเวลาเรียนหรือไม่?
    st.session_state.is_after_class = st.toggle("จำลองสถานะ: หมดเวลาเรียนแล้ว (17:00 น.)", value=st.session_state.is_after_class)

    open_rooms = [r for r in st.session_state.rooms if r["status"] == "เปิด"]

    if not st.session_state.is_after_class:
        st.info("ยังไม่หมดเวลาเรียน ระบบกำลังตรวจสอบสถานะเครื่องปรับอากาศต่อไป...")
    elif len(open_rooms) == 0:
        st.success("✅ หมดเวลาเรียนแล้ว และเครื่องปรับอากาศทุกห้องปิดเครื่องเรียบร้อยแล้ว")
    else:
        for r in open_rooms:
            room_idx = st.session_state.rooms.index(r)
            st.markdown(f"""
                <div class="alert-box">
                    <span class="status-on">แจ้งเตือนสำคัญ</span>
                    <h4 style="margin-top:8px; margin-bottom:4px;">พบเครื่องปรับอากาศยังเปิดใช้งาน</h4>
                    <p style="font-weight:bold; font-size:18px; margin:0;">{r['name']}</p>
                    <p style="margin:4px 0;">เครื่องปรับอากาศยังเปิดอยู่หลังเลิกใช้งาน กรุณาตรวจสอบและดำเนินการปิดเครื่อง</p>
                    <small style="color:gray;">เวลาแจ้งเตือน 17:00 น.</small>
                </div>
            """, unsafe_allow_html=True)
            if st.button(f"รับทราบและบันทึกการปิดเครื่อง ({r['name']})", key=f"ack_{r['name']}", type="primary", use_container_width=True):
                st.session_state.rooms[room_idx]["status"] = "ปิด"
                st.session_state.rooms[room_idx]["last_check"] = datetime.now().strftime("%H:%M น.")
                today_th = f"{datetime.now().day:02d}/{datetime.now().month:02d}/{(datetime.now().year + 543) % 100}"
                st.session_state.history.insert(0, {
                    "วันที่": today_th,
                    "ห้องเรียน": r["name"],
                    "สถานะ": "ดำเนินการแล้ว"
                })
                st.success(f"ปิดเครื่องและบันทึกประวัติสำหรับ {r['name']} แล้ว")
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("ประวัติการแจ้งเตือน")
    df_history = pd.DataFrame(st.session_state.history)
    st.dataframe(df_history, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# 5. หน้าตั้งค่า (Settings)
# ---------------------------------------------------------
def settings_page():
    st.markdown("### ⚙️ ตั้งค่าระบบ")
    st.write("เวลาตรวจสอบอัตโนมัติหลังเลิกเรียน: **17:00 น.**")
    st.write("ผู้ใช้งานปัจจุบัน: **admin**")
    st.divider()
    if st.button("ออกจากระบบ", type="primary", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.current_page = "home"
        st.rerun()

# ---------------------------------------------------------
# ตัวจัดการการเปลี่ยนหน้า (Main App Router & Bottom Nav)
# ---------------------------------------------------------
if not st.session_state.logged_in:
    login_page()
else:
    if st.session_state.current_page == "home":
        home_page()
    elif st.session_state.current_page == "detail":
        detail_page()
    elif st.session_state.current_page == "notifications":
        notifications_page()
    elif st.session_state.current_page == "settings":
        settings_page()

    # แถบเมนูด้านล่าง (Bottom Navigation Bar)
    st.markdown("<br>", unsafe_allow_html=True)
    st.divider()
    nav1, nav2, nav3 = st.columns(3)
    with nav1:
        if st.button("🏠 หน้าหลัก", use_container_width=True):
            st.session_state.current_page = "home"
            st.rerun()
    with nav2:
        if st.button("🔔 แจ้งเตือน", use_container_width=True):
            st.session_state.current_page = "notifications"
            st.rerun()
    with nav3:
        if st.button("⚙️ ตั้งค่า", use_container_width=True):
            st.session_state.current_page = "settings"
            st.rerun()
