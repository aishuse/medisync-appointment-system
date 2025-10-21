# agents.py
from mcp import Agent, Graph
from db import SessionLocal, Patient
from utils.calendar_google import GoogleCalendarClient
from utils.emailer import send_email
from groq_client import GroqLLM
import datetime

class DoctorRecommendationAgent(Agent):
    def __init__(self, name="DoctorRecommendationAgent", llm=None, doctor_list=None):
        super().__init__(name)
        self.llm = llm or GroqLLM()
        # doctor_list: mapping specialty -> doctor name
        self.doctor_list = doctor_list or {
            "General Physician": "Dr. John Smith",
            "Dermatologist": "Dr. Emily Carter",
            "ENT Specialist": "Dr. Raj Patel",
            "Cardiologist": "Dr. Lisa Wong",
            "Pediatrician": "Dr. Sarah Kim"
        }

    def run(self, payload):
        symptoms = payload.get("symptoms", "")
        suggested_specialty = self.llm.predict(symptoms) if hasattr(self.llm, "predict") else "General Physician"
        doctor = self.doctor_list.get(suggested_specialty, "Dr. John Smith")
        return {"doctor_name": doctor, "specialty": suggested_specialty}

class CalendarAgent(Agent):
    def __init__(self, name="CalendarAgent"):
        super().__init__(name)
        self.gc = GoogleCalendarClient()

    def run(self, payload):
        start_dt = payload["start_dt"]  # datetime
        duration_minutes = payload.get("duration_minutes", 30)
        end_dt = start_dt + datetime.timedelta(minutes=duration_minutes)
        free, events = self.gc.is_free(start_dt, end_dt, calendar_id=payload.get("calendar_id","primary"))
        return {"is_free": free, "start_dt": start_dt, "end_dt": end_dt, "events": events}

class BookingAgent(Agent):
    def __init__(self, name="BookingAgent"):
        super().__init__(name)
        self.gc = GoogleCalendarClient()

    def run(self, payload):
        # payload must include: first_name, last_name, email, doctor_name, start_dt, end_dt
        summary = f"{payload['doctor_name']} - Appointment: {payload['first_name']} {payload['last_name']}"
        event_link = self.gc.insert_event(summary, payload["start_dt"], payload["end_dt"])
        # Save to DB
        db = SessionLocal()
        patient = Patient(
            first_name=payload["first_name"],
            last_name=payload["last_name"],
            address=payload.get("address"),
            phone_number=payload.get("phone_number"),
            email=payload.get("email"),
            symptoms=payload.get("symptoms"),
            diagnosis=payload.get("diagnosis"),
            prescription=payload.get("prescription"),
            doctor_name=payload["doctor_name"],
            appointment_date=payload["start_dt"],
            status="Booked"
        )
        db.add(patient)
        db.commit()
        db.refresh(patient)
        db.close()
        return {"status": "booked", "event_link": event_link, "patient_id": patient.id}

class EmailAgent(Agent):
    def __init__(self, name="EmailAgent"):
        super().__init__(name)

    def run(self, payload):
        to_email = payload["email"]
        subject = payload.get("subject", "Appointment Confirmation")
        body = payload["body"]
        send_email(to_email, subject, body)
        return {"sent": True}
