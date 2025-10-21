# api/main_fastapi.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from mcp import Graph
from agents import DoctorRecommendationAgent, CalendarAgent, BookingAgent, EmailAgent
from db import init_db
from typing import Optional


app = FastAPI(title="Agentic Clinic API")


init_db()

graph = Graph()
doctor_agent = DoctorRecommendationAgent()
calendar_agent = CalendarAgent()
booking_agent = BookingAgent()
email_agent = EmailAgent()

graph.add_agent(doctor_agent)
graph.add_agent(calendar_agent)
graph.add_agent(booking_agent)
graph.add_agent(email_agent)

class AppointmentRequest(BaseModel):
    first_name: str
    last_name: str
    address: str = None
    phone_number: str = None
    email: EmailStr
    symptoms: str = None
    preferred_datetime: datetime
    duration_minutes: int = 30
    doctor_name: Optional[str] = None  
    choose_from_list: bool = False

from db import get_patient_by_email, is_already_booked  
from db import SessionLocal, get_patient_by_email, is_already_booked, create_patient, save_appointment

db = SessionLocal()


@app.post("/book")
def book_appointment(req: AppointmentRequest):
    db = SessionLocal()  # start session

    # Get patient or create if new
    patient = get_patient_by_email(db, req.email)
    if not patient:
        patient = create_patient(
            db,
            first_name=req.first_name,
            last_name=req.last_name,
            address=req.address,
            phone_number=req.phone_number,
            email=req.email,
            symptoms=req.symptoms
        )

    # Check for duplicate booking

    if is_already_booked(db, patient.id, req.preferred_datetime, req.duration_minutes):
        raise HTTPException(status_code=400, detail="You already have an appointment at this date/time.")


    # Choose doctor if not specified
    doctor_name = req.doctor_name
    if not doctor_name:
        dr_result = graph.run_agent("DoctorRecommendationAgent", {"symptoms": req.symptoms})
        doctor_name = dr_result["doctor_name"]

    # Check calendar availability
    cal_payload = {"start_dt": req.preferred_datetime, "duration_minutes": req.duration_minutes, "calendar_id": "primary"}
    cal_result = graph.run_agent("CalendarAgent", cal_payload)
    if not cal_result["is_free"]:
        alt_start = req.preferred_datetime + timedelta(minutes=30)
        return {"status": "unavailable", "suggestion": alt_start.isoformat(), "events": cal_result["events"]}

    #  Save booking in DB
    save_appointment(db, patient.id, doctor_name, req.preferred_datetime, req.duration_minutes)

    #  Run BookingAgent (e.g., create Google Calendar event)
    booking_payload = {
        "patient_id": patient.id,
        "first_name": req.first_name,
        "last_name": req.last_name,
        "email": req.email,
        "symptoms": req.symptoms,
        "doctor_name": doctor_name,
        "start_dt": req.preferred_datetime,
        "end_dt": req.preferred_datetime + timedelta(minutes=req.duration_minutes)
    }
    booking_result = graph.run_agent("BookingAgent", booking_payload)

    # Send confirmation email
    body = f"""Dear {req.first_name} {req.last_name},

Your appointment has been booked.

Doctor: {doctor_name}
Date & Time: {req.preferred_datetime.isoformat()}
Location: Clinic

If you need to reschedule or cancel, reply to this email.

Regards,
Agentic Clinic
"""
    email_payload = {"email": req.email, "subject": "Appointment Confirmation", "body": body}
    graph.run_agent("EmailAgent", email_payload)

    return {"status": "booked", "booking": booking_result}