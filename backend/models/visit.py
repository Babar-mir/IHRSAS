from sqlalchemy import Column, Integer, String, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from db import Base


class Visit(Base):
    __tablename__ = 'visits'
    visit_id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey(
        "patients.patient_id"), nullable=False)
    visit_date = Column(Date, nullable=False)
    clinician = Column(String(128), nullable=False)
    diagnosis = Column(String(200), nullable=False)

    patient = relationship("Patient", back_populates="visits")

    VisitSymptoms = relationship(
        'Visit_symptom', back_populates='visit')
