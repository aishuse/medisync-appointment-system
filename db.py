# db.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./clinic.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

Base = declarative_base()

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    address = Column(Text)
    phone_number = Column(String)
    email = Column(String)
    symptoms = Column(Text)
    diagnosis = Column(Text)
    prescription = Column(Text)
    doctor_name = Column(String)
    appointment_date = Column(DateTime)
    duration_minutes = Column(Integer, default=30)
    status = Column(String, default="Booked")

def init_db():
    Base.metadata.create_all(bind=engine)

from sqlalchemy.orm import Session
from datetime import datetime

def get_patient_by_email(db: Session, email: str):
    """Return patient record by email, or None if not found"""
    return db.query(Patient).filter(Patient.email == email).first()

def is_already_booked(db: Session, patient_id: int, appointment_dt: datetime, duration_minutes: int):
    end_dt = appointment_dt + timedelta(minutes=duration_minutes)
    appointments = db.query(Patient).filter(Patient.id == patient_id).all()
    for appt in appointments:
        if appt.appointment_date and appt.duration_minutes:
            appt_end = appt.appointment_date + timedelta(minutes=appt.duration_minutes)
            # overlap check
            if (appt.appointment_date < end_dt) and (appt_end > appointment_dt):
                return True
    return False



def create_patient(db: Session, first_name, last_name, address=None, phone_number=None, email=None, symptoms=None):
    """Insert a new patient"""
    patient = Patient(
        first_name=first_name,
        last_name=last_name,
        address=address,
        phone_number=phone_number,
        email=email,
        symptoms=symptoms,
        appointment_date=None
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient

def save_appointment(db: Session, patient_id: int, doctor_name: str, appointment_dt: datetime, duration_minutes: int, diagnosis=None, prescription=None):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if patient:
        patient.doctor_name = doctor_name
        patient.appointment_date = appointment_dt
        patient.duration_minutes = duration_minutes  
        patient.diagnosis = diagnosis
        patient.prescription = prescription
        db.commit()
        db.refresh(patient)
    return patient
