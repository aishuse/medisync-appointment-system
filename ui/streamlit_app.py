# ui/streamlit_app.py
import streamlit as st
import requests
from datetime import datetime, timedelta

API_URL = "http://localhost:8000"

st.title("Agentic Clinic — Appointment Booker")

with st.form("book_form"):
    first = st.text_input("First name")
    last = st.text_input("Last name")
    address = st.text_input("Address")
    phone = st.text_input("Phone number")
    email = st.text_input("Email")
    symptoms = st.text_area("Symptoms")
    dt = st.date_input("Preferred date", datetime.now().date())
    t = st.time_input("Preferred time", datetime.now().time().replace(second=0, microsecond=0))
    duration = st.selectbox("Duration (minutes)", [15, 30, 45, 60], index=1)
    doctor = st.text_input("Doctor (optional) — leave blank to auto-select")
    submit = st.form_submit_button("Book Appointment")

    if submit:
        preferred_dt = datetime.combine(dt, t)
        payload = {
            "first_name": first,
            "last_name": last,
            "address": address,
            "phone_number": phone,
            "email": email,
            "symptoms": symptoms,
            "preferred_datetime": preferred_dt.isoformat(),
            "duration_minutes": duration,
            "doctor_name": doctor or None
        }
        resp = requests.post(f"{API_URL}/book", json=payload)
        st.write(resp.status_code)
        st.write(resp.text)  
        if resp.status_code == 200:
            st.success("Booked! Check email for confirmation.")
            st.json(resp.json())
        else:
            st.error("Error booking appointment.")
            st.json(resp.json())
