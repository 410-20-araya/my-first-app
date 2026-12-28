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
        {"วันที่": "18/12/69", "ห้องเรียน": "ห้อง 103", "สถานะ": "ดำเนินการแล้ว"},
    ]

def go_to(page, room_idx=None):
    st.session_state.current_page = page
    if room_idx is not None:
        st.session_state.selected_room = room_idx

# ---------------------------------------------------------
# 1. หน้าเข้าสู่ระบบ
# ---------------------------------------------------------
def login_page():
    st.markdown("<h2 style='text-align: center;'>ระบบแจ้งเตือนเครื่องปรับอากาศ</h2>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center;'>❄️</h1>", unsafe_allow_html=True)
    
    st.subheader("เข้าสู่ระบบ")
    username = st.text_input("ชื่อผู้ใช้งาน", value="admin")
    password = st.text_input("รหัสผ่าน", type="password", value="1234")
    
    if st.button("เข้าสู่ระบบ"):
        if username.strip() != "" and password.strip() != "":
            st.session_state.logged_in = True
            st.session_state.current_page = "home"
            st.rerun()
        else:
            st.error("กรุณากรอกชื่อผู้ใช้งานและรหัสผ่าน")
            
    st.caption("ระบบตรวจสอบและแจ้งเตือนการเปิดเครื่องปรับอากาศ (กดเข้าสู่ระบบได้เลย)")

# ---------------------------------------------------------
# 2. หน้าหลัก
# ---------------------------------------------------------
def home_page():
    st.markdown("### หน้าหลัก")
    st.markdown("## สวัสดีผู้ใช้งาน")
    st.caption("ภาพรวมสถานะเครื่องปรับอากาศ")

    off_count = sum(1 for r in st.session_state.rooms if r["status"] == "ปิด")
    on_count = sum(1 for r in st.session_state.rooms if r["status"] == "เปิด")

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

    st.write("---")
    st.subheader("สถานะห้องเรียน")

    for idx, room in enumerate(st.session_state.rooms):
        c1, c2, c3 = st.columns([4, 3, 2])
        with c1:
            st.write(f"**{room['name']}**")
        with c2:
            if room["status"] == "ปิด":
                st.markdown('<span class="status-off">ปิดเครื่องแล้ว</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="status-on">กำลังเปิดใช้งาน</span>', unsafe_allow_html=True)
        with c3:
            if st.button("ดูข้อมูล", key=f"btn_{idx}"):
                go_to("detail", idx)
                st.rerun()

# ---------------------------------------------------------
# 3. หน้ารายละเอียดห้องเรียน (ดูได้อย่างเดียว)
# ---------------------------------------------------------
def detail_page():
    idx = st.session_state.selected_room
    room = st.session_state.rooms[idx]

    if st.button("← กลับหน้าหลัก"):
        go_to("home")
        st.rerun()

    st.markdown("### รายละเอียดห้องเรียน")
    st.markdown(f"## {room['name']}")

    if room["status"] == "เปิด":
        st.markdown("<h2 style='text-align: center; color: #0288d1;'>❄️ เปิดใช้งาน</h2>", unsafe_allow_html=True)
    else:
        st.markdown("<h2 style='text-align: center; color: #137333;'>✅ ปิดเครื่องแล้ว</h2>", unsafe_allow_html=True)

    st.write("---")
    st.write(f"**สถานะเครื่องปรับอากาศ:** {room['status']}")
    st.write(f"**อุณหภูมิ:** {room['temp']}°C")
    st.write(f"**เวลาเริ่มใช้งาน:** {room['start_time']}")
    st.write(f"**เวลาตรวจสอบล่าสุด:** {room['last_check']}")
    st.write("---")

    if room["status"] == "เปิด":
        st.warning("⚠️ กรุณาตรวจสอบก่อนออกจากห้อง (แอปนี้ไม่สามารถสั่งปิดแอร์ได้ กรุณาเดินไปปิดเครื่องด้วยตนเอง)")

# ---------------------------------------------------------
# 4. หน้าการแจ้งเตือน และประวัติ
# ---------------------------------------------------------
def notifications_page():
    st.markdown("### 🔔 การแจ้งเตือน")

    st.session_state.is_after_class = st.checkbox(
        "จำลองสถานะ: หมดเวลาเรียนแล้ว (17:00 น.)",
        value=st.session_state.is_after_class
    )

    open_rooms = [r for r in st.session_state.rooms if r["status"] == "เปิด"]

    if not st.session_state.is_after_class:
        st.info("ยังไม่หมดเวลาเรียน ระบบกำลังตรวจสอบสถานะเครื่องปรับอากาศต่อไป...")
    elif len(open_rooms) == 0:
        st.success("✅ หมดเวลาเรียนแล้ว เครื่องปรับอากาศทุกห้องปิดเรียบร้อยแล้ว")
    else:
        for r in open_rooms:
            room_name = r["name"]
            is_ack = room_name in st.session_state.acknowledged_rooms

            st.markdown(f"""
                <div class="alert-box">
                    <span class="status-on">แจ้งเตือนสำคัญ</span>
                    <h4 style="margin-top:8px; margin-bottom:4px;">พบเครื่องปรับอากาศยังเปิดใช้งาน</h4>
                    <p style="font-weight:bold; font-size:18px; margin:0;">{room_name}</p>
                    <p style="margin:4px 0;">เครื่องปรับอากาศยังเปิดอยู่หลังเลิกใช้งาน กรุณาตรวจสอบและดำเนินการปิดเครื่อง</p>
                    <small style="color:gray;">เวลาแจ้งเตือน 17:00 น.</small>
                </div>
            """, unsafe_allow_html=True)

            if is_ack:
                st.success(f"รับทราบการแจ้งเตือนแล้ว (รอผู้รับผิดชอบไปปิดเครื่องที่ {room_name})")
            else:
                if st.button(f"รับทราบการแจ้งเตือน ({room_name})", key=f"ack_{room_name}"):
                    st.session_state.acknowledged_rooms.add(room_name)
                    now = datetime.now()
                    today_th = f"{now.day:02d}/{now.month:02d}/{(now.year + 543) % 100}"
                    st.session_state.history.insert(0, {
                        "วันที่": today_th,
                        "ห้องเรียน": room_name,
                        "สถานะ": "รับทราบแจ้งเตือนแล้ว"
                    })
                    st.rerun()

    st.write("---")
    st.subheader("ประวัติการแจ้งเตือน")
    df_history = pd.DataFrame(st.session_state.history)
    st.table(df_history)

# ---------------------------------------------------------
# 5. หน้าตั้งค่า
# ---------------------------------------------------------
def settings_page():
    st.markdown("### ⚙️ ตั้งค่าระบบ")
    st.write("เวลาตรวจสอบอัตโนมัติหลังเลิกเรียน: **17:00 น.**")
    st.write("ผู้ใช้งานปัจจุบัน: **admin**")
    st.write("---")
    if st.button("ออกจากระบบ"):
        st.session_state.logged_in = False
        st.session_state.current_page = "home"
        st.rerun()

# ---------------------------------------------------------
# แสดงผลหน้าจอหลัก และเมนูด้านล่าง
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

    st.write("---")
    nav1, nav2, nav3 = st.columns(3)
    with nav1:
        if st.button("🏠 หน้าหลัก"):
            go_to("home")
            st.rerun()
    with nav2:
        if st.button("🔔 แจ้งเตือน"):
            go_to("notifications")
            st.rerun()
    with nav3:
        if st.button("⚙️ ตั้งค่า"):
            go_to("settings")
            st.rerun()
