# app.py
import streamlit as st
import time
from backend import (
    calculate_priority,
    priority_label,
    SLA_TIME,
    save_ticket,
    fetch_all_tickets
)

st.set_page_config(page_title="AeroTicket AI", layout="wide")
st.title("✈️ AeroTicket AI – Flight Support System")

# ===================== FORM =====================
name = st.text_input("Full Name")
aadhaar = st.text_input("Aadhaar (12 digits)")
age = st.number_input("Age", 1, 120, 30)

profession = st.selectbox(
    "Profession",
    ["General","VIP","Politician","Doctor","Business","Student"]
)

medical_level = st.selectbox(
    "Medical Condition",
    ["None","Mild","Serious","Pregnant / Infant Critical","Life-threatening"]
)

complaint = st.text_area("Describe your issue")

def valid_aadhaar(a):
    return a.isdigit() and len(a) == 12

# ===================== SUBMIT =====================
if st.button("🧠 ANALYZE & PRIORITIZE"):
    if not name:
        st.error("Name required")
    elif not valid_aadhaar(aadhaar):
        st.error("Invalid Aadhaar")
    elif not complaint.strip():
        st.error("Complaint required")
    else:
        with st.spinner("Analyzing ticket..."):
            time.sleep(0.4)

        score, problem, reasons = calculate_priority(
            profession, age, complaint, medical_level
        )
        priority = priority_label(score)
        sla = SLA_TIME[priority]

        save_ticket((
            name, aadhaar, age, profession,
            medical_level, complaint,
            problem, score, priority
        ))

        st.success("Ticket Submitted Successfully")
        st.markdown(f"## 🚦 Priority: {priority}")
        st.info(f"⏳ Expected Resolution: **{sla}**")

# ===================== ADMIN DASHBOARD =====================
st.markdown("---")
st.markdown("## 🛠️ Admin Queue (Live)")

tickets = fetch_all_tickets()
st.table(tickets)