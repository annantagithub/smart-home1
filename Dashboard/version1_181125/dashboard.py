import json
import os
import streamlit as st
import pandas as pd
import plotly.express as px

DATA_FILE = "data/network.json"

ALERTS_FILE = "data/alerts.json"

def load_alerts():
    with open(ALERTS_FILE, "r") as f:
        return json.load(f)["alerts"]

def save_alerts(alerts):
    with open(ALERTS_FILE, "w") as f:
        json.dump({"alerts": alerts}, f, indent=4)

# ---- LOAD & SAVE ----
def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


# ---- STREAMLIT CONFIG ----
st.set_page_config(
    page_title="Smart Home Security Dashboard",
    page_icon="🔐",
    layout="wide",
)

# ---- SIDEBAR ----
st.sidebar.title("🔐 Navigation")
page = st.sidebar.radio("Go to:", [
    "Dashboard",
    "Alerts",
    "Devices",
    "Quarantine Center",
    "Network Overview"
])

# ============================
#        PAGE: DASHBOARD
# ============================
if page == "Dashboard":
    data = load_data()
    devices = data["devices"]

    st.title("🏠 Smart Home Network Security Dashboard")
    st.caption("Monitor IoT devices, VLANs, intrusions & alerts")

    quarantined_count = sum(1 for d in devices if d["status"] == "Quarantined")

    col1, col2, col3 = st.columns(3)
    col1.metric("Active Devices", str(len(devices)))
    col2.metric("Blocked Attacks", "12")
    col3.metric("Quarantined Devices", str(quarantined_count))

    st.markdown("---")
    st.subheader("📡 Connected Devices")
    st.table(devices)

# ============================
#        PAGE: ALERTS
# ============================
elif page == "Alerts":
    st.title("🚨 Security Alerts")

    alerts = load_alerts()

    # Show alerts table
    st.table(alerts)

    st.subheader("Simulate Attack")
    if st.button("🔴 Generate Attack Event"):
        new_attack = {
            "time": "10:20",
            "source": "Guest Phone",
            "destination": "Admin PC",
            "type": "Unauthorized Access",
            "status": "Blocked"
        }
        alerts.append(new_attack)
        save_alerts(alerts)
        st.toast("Attack simulated! Check alerts list.", icon="🔥")
        st.rerun()



# ============================
#        PAGE: DEVICES
# ============================
elif page == "Devices":
    data = load_data()
    devices = data["devices"]

    st.title("🖥️ Device Explorer")
    st.write("View device details and take actions.")

    for device in devices:
        with st.expander(f"{device['name']} — {device['ip']} (VLAN {device['vlan']})"):

            st.write(f"**Status:** {device['status']}")
            st.write(f"**VLAN:** {device['vlan']}")
            st.write("---")

            col1, col2, col3 = st.columns(3)

            if col1.button(f"Mark Safe ({device['name']})"):
                device["status"] = "Safe"
                save_data(data)
                st.success(f"{device['name']} marked Safe")

            if col2.button(f"Block ({device['name']})"):
                device["status"] = "Suspicious"
                save_data(data)
                st.warning(f"{device['name']} marked Suspicious")

            if col3.button(f"Isolate ({device['name']})"):
                device["status"] = "Quarantined"
                device["vlan"] = 99
                save_data(data)
                st.error(f"{device['name']} moved to VLAN 99 (Quarantine)")


# ============================
#   PAGE: QUARANTINE CENTER
# ============================
elif page == "Quarantine Center":
    data = load_data()
    devices = data["devices"]

    st.title("⛔ Quarantine Center")

    quarantined = [d for d in devices if d["status"] == "Quarantined"]

    if quarantined:
        st.table(quarantined)
    else:
        st.success("No devices in quarantine!")


# ============================
#     PAGE: NETWORK OVERVIEW
# ============================
elif page == "Network Overview":
    data = load_data()
    devices = data["devices"]

    st.title("🌐 Network Overview")
    st.write("""
    - VLAN 10 → Admin  
    - VLAN 20 → Users  
    - VLAN 30 → Guest  
    - VLAN 40 → IoT  
    - VLAN 99 → Quarantine  
    """)

    df = pd.DataFrame(devices)

    st.subheader("🔍 Device Distribution by VLAN")
    vlan_chart = px.bar(
        df,
        x="vlan",
        title="Devices Per VLAN",
    )
    st.plotly_chart(vlan_chart, use_container_width=True)

    st.subheader("🛡️ Device Security Status")
    status_chart = px.pie(
        df,
        names="status",
        title="Security Status of Devices",
    )
    st.plotly_chart(status_chart, use_container_width=True)

    st.subheader("📈 Alerts Over Time (Simulated)")
    alerts_data = pd.DataFrame({
        "time": ["10:00", "10:05", "10:10", "10:15", "10:20"],
        "alerts": [1, 3, 4, 6, 7]
    })

    line_chart = px.line(
        alerts_data,
        x="time",
        y="alerts",
        title="Alert Activity Over Time",
    )
    st.plotly_chart(line_chart, use_container_width=True)
