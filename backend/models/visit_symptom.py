from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class Visit_symptom(Base):
    __tablename__ = 'VisitSymptoms'
    id = Column(Integer, primary_key=True, index=True)
    visit_id = Column(Integer, ForeignKey("visits.visit_id"), nullable=False)
    symptom_id = Column(Integer, ForeignKey(
        "symptoms.symptom_id"), nullable=False)
    severity = Column(Integer, nullable=False)

    visit = relationship('Visit', back_populates="VisitSymptoms")
    symptom = relationship("Symptom", back_populates="VisitSymptoms")
